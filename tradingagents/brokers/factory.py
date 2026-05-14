"""Broker factory for creating broker instances.

Provides a centralized way to create broker instances based on
configuration, with automatic safety wrapping for live brokers.
"""

from __future__ import annotations

import logging
from typing import Optional, Dict, Any

from .base import BrokerClient
from .paper import PaperBroker
from .safety import LiveTradingGuard

logger = logging.getLogger(__name__)


def get_broker(
    name: str,
    config: Dict[str, Any],
) -> BrokerClient:
    """Factory function to create a broker instance.

    Args:
        name: Broker name ("paper", "zerodha", "upstox")
        config: Configuration dictionary with broker credentials

    Returns:
        BrokerClient instance (wrapped in LiveTradingGuard for non-paper brokers)

    Raises:
        ValueError: If broker name is unknown

    Examples:
        >>> broker = get_broker("paper", {"initial_cash": 100000})
        >>> broker = get_broker("zerodha", {"api_key": "...", "api_secret": "..."})
    """
    name = name.lower().strip()

    if name == "paper":
        broker = PaperBroker(config)
        # Paper brokers don't need safety wrapping
        return broker

    elif name == "zerodha":
        from .zerodha import ZerodhaKiteBroker
        broker = ZerodhaKiteBroker(config)
        return LiveTradingGuard(broker, config)

    elif name == "upstox":
        from .upstox import UpstoxBroker
        broker = UpstoxBroker(config)
        return LiveTradingGuard(broker, config)

    else:
        raise ValueError(
            f"Unknown broker: {name}. "
            f"Supported brokers: 'paper', 'zerodha', 'upstox'"
        )


def auto_detect_broker(config: Dict[str, Any]) -> BrokerClient:
    """Auto-detect broker based on available credentials.

    Checks environment variables and config for broker credentials and
    returns an appropriate broker instance. Defaults to paper trading.

    Priority:
    1. Paper broker (always available)
    2. Zerodha (if KITE_API_KEY is set)
    3. Upstox (if UPSTOX_API_KEY is set)

    Args:
        config: Configuration dictionary

    Returns:
        BrokerClient instance
    """
    import os

    # Check for Zerodha credentials
    if os.environ.get("KITE_API_KEY") or config.get("api_key"):
        logger.info("Auto-detected Zerodha broker from environment/config")
        return get_broker("zerodha", config)

    # Check for Upstox credentials
    if os.environ.get("UPSTOX_API_KEY") or config.get("upstox_api_key"):
        logger.info("Auto-detected Upstox broker from environment/config")
        return get_broker("upstox", config)

    # Default to paper trading
    logger.info("No broker credentials found, using paper trading")
    return get_broker("paper", config)
