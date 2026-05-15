"""Upstox broker implementation.

Integration with Upstox API for Indian stock trading.
Requires upstox-python-sdk library and API credentials.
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


class UpstoxBroker(BrokerClient):
    """Upstox broker implementation.

    Environment variables:
        UPSTOX_API_KEY: API key from Upstox developer portal
        UPSTOX_API_SECRET: API secret from Upstox developer portal
        UPSTOX_ACCESS_TOKEN: Access token (obtained via OAuth flow)
    """

    def __init__(self, config: Dict[str, Any]):
        """Initialize Upstox broker.

        Args:
            config: Broker configuration (may contain credentials)

        Raises:
            ImportError: If upstox-python-sdk is not installed
            ValueError: If required credentials are missing
        """
        try:
            from upstox_sdk import UpstoxClient
        except ImportError:
            try:
                # Package name is upstox-python-sdk but import may differ
                import upstox_sdk
                UpstoxClient = upstox_sdk.UpstoxClient
            except ImportError:
                raise ImportError(
                    "upstox-python-sdk library is required for Upstox integration. "
                    "Install it with: pip install upstox-python-sdk"
                )

        super().__init__(config)

        # Get credentials from config or environment
        self.api_key = config.get("api_key") or os.environ.get("UPSTOX_API_KEY")
        self.api_secret = config.get("api_secret") or os.environ.get("UPSTOX_API_SECRET")
        self.access_token = config.get("access_token") or os.environ.get("UPSTOX_ACCESS_TOKEN")

        if not self.api_key or not self.api_secret:
            raise ValueError("UPSTOX_API_KEY and UPSTOX_API_SECRET are required")

        # Initialize Upstox client
        self.client = None
        self._authenticated = False

    def authenticate(self) -> bool:
        """Authenticate with Upstox API.

        Returns:
            True if authentication successful

        Raises:
            ValueError: If access token is missing or invalid
        """
        if not self.access_token:
            raise ValueError(
                "UPSTOX_ACCESS_TOKEN is required. "
                "Generate it using the Upstox OAuth flow."
            )

        try:
            from upstox_sdk import UpstoxClient

            self.client = UpstoxClient(self.access_token)
            self._authenticated = True

            # Verify authentication by fetching profile
            profile = self.client.get_profile()
            logger.info(f"Authenticated as {profile.get('user_name', 'unknown')}")
            return True

        except Exception as e:
            logger.error(f"Upstox authentication failed: {e}")
            raise ValueError(f"Upstox authentication failed: {e}")

    def get_positions(self) -> List[Dict[str, Any]]:
        """Get current open positions.

        Returns:
            List of position dictionaries
        """
        if not self._authenticated:
            self.authenticate()

        try:
            positions = self.client.get_positions()
            open_positions = []

            for pos in positions:
                if pos.get("net_quantity", 0) != 0:  # Only open positions
                    open_positions.append({
                        "symbol": pos.get("trading_symbol"),
                        "exchange": pos.get("exchange"),
                        "quantity": pos.get("net_quantity", 0),
                        "average_price": pos.get("average_price"),
                        "last_price": pos.get("last_price"),
                        "pnl": pos.get("pnl"),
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
            holdings = self.client.get_holdings()

            return [{
                "symbol": h.get("trading_symbol"),
                "exchange": h.get("exchange"),
                "quantity": h.get("quantity", 0),
                "average_price": h.get("average_price"),
                "current_value": h.get("last_price", 0) * h.get("quantity", 0),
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
            margins = self.client.get_margins()

            return {
                "available_cash": margins.get("net_balance", 0.0),
                "margin_used": margins.get("utilised_margin", 0.0),
                "margin_available": margins.get("available_margin", 0.0),
                "total_value": margins.get("net_balance", 0.0),
            }

        except Exception as e:
            logger.error(f"Failed to fetch funds: {e}")
            raise

    def get_quote(self, symbol: str, exchange: str) -> Dict[str, Any]:
        """Get current market quote for a symbol.

        Args:
            symbol: Trading symbol
            exchange: Exchange identifier (NSE_EQ, BSE_EQ, etc.)

        Returns:
            Dictionary with quote data
        """
        if not self._authenticated:
            self.authenticate()

        try:
            # Upstox uses specific exchange codes
            exchange_map = {
                "NSE": "NSE_EQ",
                "BSE": "BSE_EQ",
            }
            upstox_exchange = exchange_map.get(exchange.upper(), "NSE_EQ")

            quote = self.client.get_quote(upstox_exchange, symbol)

            return {
                "symbol": symbol,
                "last_price": quote.get("last_price"),
                "bid_price": quote.get("best_bid_price"),
                "ask_price": quote.get("best_ask_price"),
                "volume": quote.get("total_volume", 0),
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
            # Map OrderType to Upstox constants
            order_type_map = {
                "MARKET": "MKT",
                "LIMIT": "L",
                "STOP_LOSS": "SL",
                "STOP_LOSS_LIMIT": "SL-M",
            }

            # Map ProductType to Upstox constants
            product_map = {
                "INTRADAY": "I",
                "DELIVERY": "D",
                "MARGIN": "M",
            }

            # Map exchange
            exchange_map = {
                "NSE": "NSE_EQ",
                "BSE": "BSE_EQ",
            }
            upstox_exchange = exchange_map.get(intent.exchange.upper(), "NSE_EQ")

            # Place order
            order_id = self.client.place_order(
                instrument_token=f"{upstox_exchange}:{intent.symbol}",
                transaction_type=intent.side.value,
                quantity=intent.quantity,
                order_type=order_type_map[intent.order_type.value],
                price=intent.price or 0,
                trigger_price=intent.trigger_price or 0,
                product=product_map[intent.product.value],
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
            self.client.cancel_order(order_id)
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
            orders = self.client.get_order_history()

            if symbol:
                orders = [o for o in orders if o.get("trading_symbol") == symbol]

            return [{
                "order_id": o.get("order_id"),
                "symbol": o.get("trading_symbol"),
                "exchange": o.get("exchange"),
                "side": o.get("transaction_type"),
                "quantity": o.get("quantity", 0),
                "price": o.get("price"),
                "filled_quantity": o.get("filled_quantity", 0),
                "status": o.get("status"),
                "timestamp": o.get("order_time"),
            } for o in orders]

        except Exception as e:
            logger.error(f"Failed to fetch order history: {e}")
            raise
