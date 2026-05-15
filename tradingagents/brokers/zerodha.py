"""Zerodha Kite broker implementation.

Integration with Zerodha Kite Connect API for Indian stock trading.
Requires kiteconnect library and API credentials.
"""

from __future__ import annotations

import logging
import os
from typing import List, Dict, Any

from .base import (
    BrokerClient,
    OrderIntent,
    OrderResult,
)

logger = logging.getLogger(__name__)


class ZerodhaKiteBroker(BrokerClient):
    """Zerodha Kite broker implementation.

    Environment variables:
        KITE_API_KEY: API key from Zerodha developer portal
        KITE_API_SECRET: API secret from Zerodha developer portal
        KITE_ACCESS_TOKEN: Access token (obtained via OAuth flow)
    """

    def __init__(self, config: Dict[str, Any]):
        """Initialize Zerodha Kite broker.

        Args:
            config: Broker configuration (may contain credentials)

        Raises:
            ImportError: If kiteconnect is not installed
            ValueError: If required credentials are missing
        """
        try:
            from kiteconnect import KiteConnect
        except ImportError:
            raise ImportError(
                "kiteconnect library is required for Zerodha integration. "
                "Install it with: pip install kiteconnect"
            )

        super().__init__(config)

        # Get credentials from config or environment
        self.api_key = config.get("api_key") or os.environ.get("KITE_API_KEY")
        self.api_secret = config.get("api_secret") or os.environ.get("KITE_API_SECRET")
        self.access_token = config.get("access_token") or os.environ.get("KITE_ACCESS_TOKEN")

        if not self.api_key or not self.api_secret:
            raise ValueError("KITE_API_KEY and KITE_API_SECRET are required")

        # Initialize KiteConnect client
        self.kite = KiteConnect(api_key=self.api_key)
        self._kite = None  # Authenticated instance

    def authenticate(self) -> bool:
        """Authenticate with Zerodha Kite API.

        Returns:
            True if authentication successful

        Raises:
            ValueError: If access token is missing or invalid
        """
        if not self.access_token:
            raise ValueError(
                "KITE_ACCESS_TOKEN is required. "
                "Generate it using the Kite Connect OAuth flow."
            )

        try:
            self.kite.set_access_token(self.access_token)
            self._kite = self.kite

            # Verify authentication by fetching profile
            profile = self.kite.profile()
            logger.info(f"Authenticated as {profile.get('user_name', 'unknown')}")
            self._authenticated = True
            return True

        except Exception as e:
            logger.error(f"Zerodha authentication failed: {e}")
            raise ValueError(f"Zerodha authentication failed: {e}")

    def get_positions(self) -> List[Dict[str, Any]]:
        """Get current open positions.

        Returns:
            List of position dictionaries
        """
        if not self._authenticated:
            self.authenticate()

        try:
            positions = self.kite.positions()
            open_positions = []

            for day_pos in positions.get("day", []):
                if day_pos["quantity"] != 0:  # Only open positions
                    open_positions.append({
                        "symbol": day_pos["tradingsymbol"],
                        "exchange": day_pos["exchange"],
                        "quantity": day_pos["quantity"],
                        "average_price": day_pos["average_price"],
                        "last_price": day_pos["last_price"],
                        "pnl": day_pos["pnl"],
                    })

            return open_positions

        except Exception as e:
            logger.error(f"Failed to fetch positions: {e}")
            raise

    def get_holdings(self) -> List[Dict[str, Any]]:
        """Get current portfolio holdings.

        Returns:
            List of holding dictionaries
        """
        if not self._authenticated:
            self.authenticate()

        try:
            holdings = self.kite.holdings()

            return [{
                "symbol": h["tradingsymbol"],
                "exchange": h["exchange"],
                "quantity": h["quantity"],
                "average_price": h["average_price"],
                "current_value": h["last_price"] * h["quantity"],
            } for h in holdings]

        except Exception as e:
            logger.error(f"Failed to fetch holdings: {e}")
            raise

    def get_funds(self) -> Dict[str, float]:
        """Get available funds and margin.

        Returns:
            Dictionary with fund details
        """
        if not self._authenticated:
            self.authenticate()

        try:
            margins = self.kite.margins()

            # Use equity segment margins
            equity = margins.get("equity", {})

            return {
                "available_cash": equity.get("net", 0.0),
                "margin_used": equity.get("utilised", 0.0),
                "margin_available": equity.get("available", 0.0),
                "total_value": equity.get("net", 0.0),
            }

        except Exception as e:
            logger.error(f"Failed to fetch funds: {e}")
            raise

    def get_quote(self, symbol: str, exchange: str) -> Dict[str, Any]:
        """Get current market quote for a symbol.

        Args:
            symbol: Trading symbol
            exchange: Exchange identifier (NSE, BSE, etc.)

        Returns:
            Dictionary with quote data
        """
        if not self._authenticated:
            self.authenticate()

        try:
            # Kite expects exchange:symbol format
            instrument = f"{exchange.upper()}:{symbol}"
            quote = self.kite.quote(instrument)

            return {
                "symbol": symbol,
                "last_price": quote["last_price"],
                "bid_price": quote.get("buy_quantity", 0) > 0 and quote["bid_price"] or None,
                "ask_price": quote.get("sell_quantity", 0) > 0 and quote["ask_price"] or None,
                "volume": quote.get("volume", 0),
                "timestamp": quote.get("last_trade_time", ""),
            }

        except Exception as e:
            logger.error(f"Failed to fetch quote for {symbol}: {e}")
            raise

    def place_order(self, intent: OrderIntent) -> OrderResult:
        """Place an order.

        Args:
            intent: OrderIntent with all order details

        Returns:
            OrderResult with execution details
        """
        if not self._authenticated:
            self.authenticate()

        try:
            # Map OrderType to kiteconnect constants
            try:
                from kiteconnect import KiteConnect as _Kite
                ORDER_TYPE_MAP = {
                    "MARKET": _Kite.ORDER_TYPE_MARKET,
                    "LIMIT": _Kite.ORDER_TYPE_LIMIT,
                    "STOP_LOSS": _Kite.ORDER_TYPE_SL,
                    "STOP_LOSS_LIMIT": _Kite.ORDER_TYPE_SLM,
                }
                PRODUCT_MAP = {
                    "INTRADAY": _Kite.PRODUCT_MIS,
                    "DELIVERY": _Kite.PRODUCT_CNC,
                    "MARGIN": _Kite.PRODUCT_NRML,
                }
            except (ImportError, AttributeError):
                # Fallback to string constants
                ORDER_TYPE_MAP = {
                    "MARKET": "MARKET",
                    "LIMIT": "LIMIT",
                    "STOP_LOSS": "SL",
                    "STOP_LOSS_LIMIT": "SL-M",
                }
                PRODUCT_MAP = {
                    "INTRADAY": "MIS",
                    "DELIVERY": "CNC",
                    "MARGIN": "NRML",
                }

            # Place order
            order_id = self.kite.place_order(
                tradingsymbol=intent.symbol,
                exchange=intent.exchange,
                transaction_type=intent.side.value,
                quantity=intent.quantity,
                order_type=ORDER_TYPE_MAP[intent.order_type.value],
                price=intent.price or 0,
                trigger_price=intent.trigger_price or 0,
                product=PRODUCT_MAP[intent.product.value],
                validity="DAY",
            )

            logger.info(f"Order placed: {order_id}")

            return OrderResult(
                success=True,
                order_id=str(order_id),
                message="Order placed successfully",
                timestamp=None,
            )

        except Exception as e:
            logger.error(f"Order placement failed: {e}")
            return OrderResult(
                success=False,
                message=f"Order failed: {e}",
            )

    def cancel_order(self, order_id: str) -> bool:
        """Cancel an open order.

        Args:
            order_id: Broker's order ID

        Returns:
            True if cancellation successful
        """
        if not self._authenticated:
            self.authenticate()

        try:
            self.kite.cancel_order(order_id=order_id)
            logger.info(f"Order cancelled: {order_id}")
            return True

        except Exception as e:
            logger.error(f"Order cancellation failed: {e}")
            return False

    def order_history(self, symbol: str | None = None) -> List[Dict[str, Any]]:
        """Get order history.

        Args:
            symbol: Optional symbol filter

        Returns:
            List of order dictionaries
        """
        if not self._authenticated:
            self.authenticate()

        try:
            orders = self.kite.orders()

            if symbol:
                orders = [o for o in orders if o["tradingsymbol"] == symbol]

            return [{
                "order_id": o["order_id"],
                "symbol": o["tradingsymbol"],
                "exchange": o["exchange"],
                "side": o["transaction_type"],
                "quantity": o["quantity"],
                "price": o.get("price"),
                "filled_quantity": o["filled_quantity"],
                "status": o["status"],
                "timestamp": o["order_timestamp"],
            } for o in orders]

        except Exception as e:
            logger.error(f"Failed to fetch order history: {e}")
            raise
