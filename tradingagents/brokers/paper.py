"""Paper trading broker implementation.

A simulated broker that maintains an in-memory ledger of positions,
orders, and funds without executing real trades. Used for testing
and strategy development.
"""

from __future__ import annotations

import json
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

from .base import (
    BrokerClient,
    OrderIntent,
    OrderResult,
    ProductType,
)

logger = logging.getLogger(__name__)


class PaperBroker(BrokerClient):
    """Paper trading broker that simulates order execution.

    Maintains positions and funds in memory (optionally persisted to disk)
    and simulates order fills with realistic pricing logic.
    """

    def __init__(
        self,
        config: Dict[str, Any],
        ledger_path: str | None = None,
    ):
        """Initialize the paper broker.

        Args:
            config: Broker configuration
            ledger_path: Optional path to persist ledger. If None, uses in-memory only.
        """
        super().__init__(config)
        self.ledger_path = ledger_path or os.path.join(
            config.get("project_dir", "."), "paper_ledger.json"
        )

        # Initialize ledger state
        self._cash: float = config.get("initial_cash", 100000.0)
        self._positions: Dict[str, Dict[str, Any]] = {}
        self._orders: List[Dict[str, Any]] = []
        self._order_id_counter = 1000

        # Load existing ledger if available
        self._load_ledger()

    def authenticate(self) -> bool:
        """Paper broker requires no authentication.

        Returns:
            Always True
        """
        self._authenticated = True
        logger.info("Paper broker initialized (no authentication required)")
        return True

    def get_positions(self) -> List[Dict[str, Any]]:
        """Get current open positions.

        Returns:
            List of position dictionaries
        """
        positions = []
        for symbol, pos in self._positions.items():
            if pos["quantity"] != 0:
                positions.append({
                    "symbol": symbol,
                    "exchange": pos.get("exchange", "UNKNOWN"),
                    "quantity": pos["quantity"],
                    "average_price": pos["average_price"],
                    "last_price": pos.get("last_price", pos["average_price"]),
                    "pnl": self._calculate_pnl(symbol, pos),
                })
        return positions

    def get_holdings(self) -> List[Dict[str, Any]]:
        """Get current portfolio holdings.

        Returns:
            List of holding dictionaries
        """
        holdings = []
        for symbol, pos in self._positions.items():
            if pos["quantity"] > 0:  # Only long positions
                current_price = pos.get("last_price", pos["average_price"])
                holdings.append({
                    "symbol": symbol,
                    "exchange": pos.get("exchange", "UNKNOWN"),
                    "quantity": pos["quantity"],
                    "average_price": pos["average_price"],
                    "current_value": pos["quantity"] * current_price,
                })
        return holdings

    def get_funds(self) -> Dict[str, float]:
        """Get available funds and margin.

        Returns:
            Dictionary with fund details
        """
        margin_used = sum(
            abs(pos["quantity"]) * pos.get("last_price", pos["average_price"])
            for pos in self._positions.values()
        )

        total_value = self._cash + margin_used

        return {
            "available_cash": self._cash,
            "margin_used": margin_used,
            "margin_available": self._cash - margin_used * 0.5,  # Assume 50% margin requirement
            "total_value": total_value,
        }

    def get_quote(self, symbol: str, exchange: str) -> Dict[str, Any]:
        """Get current market quote (simulated).

        Args:
            symbol: Trading symbol
            exchange: Exchange identifier

        Returns:
            Dictionary with simulated quote data

        Note:
            Paper broker returns the last known price from positions,
            or a default price if no position exists.
        """
        pos = self._positions.get(symbol)
        last_price = pos.get("last_price", pos["average_price"]) if pos else 100.0

        return {
            "symbol": symbol,
            "last_price": last_price,
            "bid_price": last_price * 0.999,  # Simulated bid (slightly lower)
            "ask_price": last_price * 1.001,  # Simulated ask (slightly higher)
            "volume": 1000000,
            "timestamp": datetime.now().isoformat(),
        }

    def place_order(self, intent: OrderIntent) -> OrderResult:
        """Place an order (simulated execution).

        Args:
            intent: OrderIntent with all order details

        Returns:
            OrderResult with simulated execution details

        Note:
            - Market orders execute immediately at current price
            - Limit orders execute if price is better than limit
            - Orders are rejected if insufficient funds (for buys) or shares (for sells)
        """
        if not self._authenticated:
            return OrderResult(
                success=False,
                message="Broker not authenticated",
            )

        # Log order intent
        logger.info(f"[PAPER] Placing order: {intent.to_dict()}")

        # Generate order ID
        order_id = f"PAPER_{self._order_id_counter}"
        self._order_id_counter += 1

        # Validate order
        validation_error = self._validate_order(intent)
        if validation_error:
            logger.warning(f"[PAPER] Order rejected: {validation_error}")
            return OrderResult(
                success=False,
                order_id=order_id,
                message=validation_error,
            )

        # Simulate execution
        execution_price = self._get_execution_price(intent)

        # Update positions
        self._update_position(intent, execution_price)

        # Update cash
        cash_change = execution_price * intent.quantity
        if intent.side.value == "BUY":
            self._cash -= cash_change
        else:
            self._cash += cash_change

        # Record order
        order_record = {
            "order_id": order_id,
            "timestamp": datetime.now().isoformat(),
            "symbol": intent.symbol,
            "exchange": intent.exchange,
            "side": intent.side.value,
            "quantity": intent.quantity,
            "order_type": intent.order_type.value,
            "price": intent.price,
            "execution_price": execution_price,
            "status": "FILLED",
        }
        self._orders.append(order_record)

        # Persist ledger
        self._save_ledger()

        logger.info(f"[PAPER] Order filled: {order_id} @ {execution_price}")

        return OrderResult(
            success=True,
            order_id=order_id,
            message=f"Order filled at {execution_price}",
            execution_price=execution_price,
            timestamp=datetime.now().isoformat(),
        )

    def cancel_order(self, order_id: str) -> bool:
        """Cancel an open order.

        Args:
            order_id: Order ID to cancel

        Returns:
            False (paper orders fill immediately, cannot be cancelled)

        Note:
            Paper broker orders execute immediately, so cancellation
            always fails.
        """
        logger.warning(f"[PAPER] Cannot cancel order {order_id}: already filled")
        return False

    def order_history(self, symbol: str | None = None) -> List[Dict[str, Any]]:
        """Get order history.

        Args:
            symbol: Optional symbol filter

        Returns:
            List of order dictionaries
        """
        if symbol:
            return [o for o in self._orders if o["symbol"] == symbol]
        return self._orders.copy()

    def _validate_order(self, intent: OrderIntent) -> str | None:
        """Validate order intent.

        Returns:
            Error message if invalid, None if valid
        """
        # Check funds for buy orders
        if intent.side.value == "BUY":
            required_cash = intent.quantity * (intent.price or 1000)  # Conservative estimate
            if required_cash > self._cash:
                return f"Insufficient funds: need {required_cash:.2f}, have {self._cash:.2f}"

        # Check shares for sell orders
        if intent.side.value == "SELL":
            pos = self._positions.get(intent.symbol)
            available_qty = abs(pos["quantity"]) if pos else 0
            if intent.quantity > available_qty:
                return f"Insufficient shares: need {intent.quantity}, have {available_qty}"

        return None

    def _get_execution_price(self, intent: OrderIntent) -> float:
        """Calculate execution price for an order.

        Returns:
            Execution price (simulated)
        """
        # Get current quote
        quote = self.get_quote(intent.symbol, intent.exchange)

        if intent.order_type.value == "MARKET":
            # Market orders execute at ask (buy) or bid (sell)
            if intent.side.value == "BUY":
                return quote["ask_price"]
            else:
                return quote["bid_price"]
        elif intent.order_type.value == "LIMIT":
            # Limit orders execute if limit price is better than current price
            if intent.price is None:
                return quote["last_price"]

            if intent.side.value == "BUY":
                # Buy limit: execute if limit >= ask
                return min(intent.price, quote["ask_price"])
            else:
                # Sell limit: execute if limit <= bid
                return max(intent.price, quote["bid_price"])
        else:
            # Default to last price
            return quote["last_price"]

    def _update_position(self, intent: OrderIntent, execution_price: float):
        """Update positions after order execution.

        Args:
            intent: Order intent
            execution_price: Filled price
        """
        symbol = intent.symbol

        if symbol not in self._positions:
            self._positions[symbol] = {
                "quantity": 0,
                "average_price": 0,
                "exchange": intent.exchange,
                "last_price": execution_price,
            }

        pos = self._positions[symbol]

        if intent.side.value == "BUY":
            # Update average price for long positions
            total_cost = pos["quantity"] * pos["average_price"] + intent.quantity * execution_price
            total_qty = pos["quantity"] + intent.quantity
            pos["quantity"] = total_qty
            pos["average_price"] = total_cost / total_qty if total_qty > 0 else 0
        else:
            # Reduce quantity for sell orders
            pos["quantity"] -= intent.quantity

        pos["last_price"] = execution_price

    def _calculate_pnl(self, symbol: str, pos: Dict[str, Any]) -> float:
        """Calculate unrealized P&L for a position.

        Args:
            symbol: Trading symbol
            pos: Position dictionary

        Returns:
            Unrealized P&L
        """
        current_price = pos.get("last_price", pos["average_price"])
        return (current_price - pos["average_price"]) * pos["quantity"]

    def _load_ledger(self):
        """Load ledger from disk if available."""
        if not os.path.exists(self.ledger_path):
            return

        try:
            with open(self.ledger_path, "r") as f:
                data = json.load(f)
                self._cash = data.get("cash", self._cash)
                self._positions = data.get("positions", {})
                self._orders = data.get("orders", [])
                self._order_id_counter = data.get("order_id_counter", self._order_id_counter)
                logger.info(f"[PAPER] Loaded ledger from {self.ledger_path}")
        except Exception as e:
            logger.warning(f"[PAPER] Failed to load ledger: {e}")

    def _save_ledger(self):
        """Persist ledger to disk."""
        if not self.ledger_path:
            return

        try:
            Path(self.ledger_path).parent.mkdir(parents=True, exist_ok=True)
            with open(self.ledger_path, "w") as f:
                json.dump({
                    "cash": self._cash,
                    "positions": self._positions,
                    "orders": self._orders,
                    "order_id_counter": self._order_id_counter,
                    "last_updated": datetime.now().isoformat(),
                }, f, indent=2)
        except Exception as e:
            logger.warning(f"[PAPER] Failed to save ledger: {e}")
