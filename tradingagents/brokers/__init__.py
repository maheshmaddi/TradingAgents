"""Broker integration package for TradingAgents.

This package provides abstract broker interfaces and concrete implementations
for various brokers (Zerodha, Upstox, etc.) as well as a paper trading
implementation for safe testing.
"""

from .base import BrokerClient, OrderIntent, OrderResult, OrderSide, OrderType
from .factory import get_broker
from .paper import PaperBroker

__all__ = [
    "BrokerClient",
    "OrderIntent",
    "OrderResult",
    "OrderSide",
    "OrderType",
    "get_broker",
    "PaperBroker",
]
