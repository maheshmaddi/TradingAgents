"""Safety mechanisms for live trading.

Provides guardrails to prevent accidental live trading executions
and ensures proper confirmation before placing real orders.
"""

from __future__ import annotations

import logging
import os
from typing import Optional

from .base import BrokerClient, OrderIntent, OrderResult

logger = logging.getLogger(__name__)


class LiveTradingGuard:
    """Safety wrapper for live trading brokers.

    Enforces safety checks before allowing live order execution:
    - Requires TRADINGAGENTS_ALLOW_LIVE_TRADING=True
    - Requires TRADINGAGENTS_CONFIRM_LIVE=YES for each live session
    - Logs all OrderIntent details before submission
    - Returns simulated OrderResult if safety checks fail
    """

    # Environment variables
    ENV_ALLOW_LIVE = "TRADINGAGENTS_ALLOW_LIVE_TRADING"
    ENV_CONFIRM_LIVE = "TRADINGAGENTS_CONFIRM_LIVE"

    def __init__(self, broker: BrokerClient, config: dict):
        """Initialize the live trading guard.

        Args:
            broker: Underlying broker implementation (Zerodha, Upstox, etc.)
            config: Configuration dictionary

        Raises:
            ValueError: If broker is not a PaperBroker and safety checks fail
        """
        self.broker = broker
        self.config = config
        self.is_paper = isinstance(broker, type(self)._get_paper_broker_class())

        # Non-paper brokers must pass safety checks
        if not self.is_paper:
            self._verify_live_trading_allowed()

    def place_order(self, intent) -> OrderResult:
        """Place an order with safety logging.

        Args:
            intent: OrderIntent with all order details

        Returns:
            OrderResult from broker, or simulated result if safety checks fail

        Note:
            Always logs the full OrderIntent before submission.
        """
        # Log order intent at INFO level
        logger.info(f"[LIVE TRADING] Order Intent: {intent.to_dict()}")

        # Paper trading passes through directly
        if self.is_paper:
            return self.broker.place_order(intent)

        # Live trading: double-check safety on each order
        if not self._is_confirmed_for_live():
            logger.error("[LIVE TRADING] Safety check failed: TRADINGAGENTS_CONFIRM_LIVE not set")
            return OrderResult(
                success=False,
                message="Live trading not confirmed: set TRADINGAGENTS_CONFIRM_LIVE=YES",
            )

        # Proceed with live order
        logger.warning(f"[LIVE TRADING] Executing live order: {intent.side.value} {intent.quantity} {intent.symbol}")
        return self.broker.place_order(intent)

    # Delegate all other methods to the underlying broker
    def authenticate(self) -> bool:
        return self.broker.authenticate()

    def get_positions(self):
        return self.broker.get_positions()

    def get_holdings(self):
        return self.broker.get_holdings()

    def get_funds(self):
        return self.broker.get_funds()

    def get_quote(self, symbol: str, exchange: str):
        return self.broker.get_quote(symbol, exchange)

    def cancel_order(self, order_id: str) -> bool:
        return self.broker.cancel_order(order_id)

    def order_history(self, symbol: str | None = None):
        return self.broker.order_history(symbol)

    # Private safety check methods
    def _verify_live_trading_allowed(self):
        """Verify that live trading is allowed in the environment.

        Raises:
            ValueError: If TRADINGAGENTS_ALLOW_LIVE_TRADING is not True
        """
        allow_live = os.environ.get(self.ENV_ALLOW_LIVE, "").lower() in ("true", "1", "yes")

        if not allow_live:
            raise ValueError(
                f"Live trading requires {self.ENV_ALLOW_LIVE}=True. "
                "For safety, live trading is disabled by default. "
                "Enable it explicitly by setting the environment variable."
            )

        logger.warning(
            f"[LIVE TRADING] Live trading is ENABLED ({self.ENV_ALLOW_LIVE}=True). "
            "Real orders will be placed!"
        )

    def _is_confirmed_for_live(self) -> bool:
        """Check if this session has been confirmed for live trading.

        Returns:
            True if TRADINGAGENTS_CONFIRM_LIVE=YES, False otherwise
        """
        confirmed = os.environ.get(self.ENV_CONFIRM_LIVE, "").lower() in ("yes", "true", "1")

        if confirmed:
            logger.info(f"[LIVE TRADING] Session confirmed ({self.ENV_CONFIRM_LIVE}=YES)")

        return confirmed

    @staticmethod
    def _get_paper_broker_class():
        """Get the PaperBroker class (imported lazily).

        Returns:
            PaperBroker class
        """
        from .paper import PaperBroker
        return PaperBroker
