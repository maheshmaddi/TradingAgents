"""Base broker interface and data models.

Defines the abstract BrokerClient interface and common data models
for order execution across different broker implementations.
"""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)


class OrderSide(str, Enum):
    """Order side (buy/sell)."""
    BUY = "BUY"
    SELL = "SELL"


class OrderType(str, Enum):
    """Order type."""
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP_LOSS = "STOP_LOSS"
    STOP_LOSS_LIMIT = "STOP_LOSS_LIMIT"


class OrderValidity(str, Enum):
    """Order validity (duration)."""
    DAY = "DAY"  # Valid for the trading day only
    IOC = "IOC"  # Immediate or Cancel
    FOK = "FOK"  # Fill or Kill


class ProductType(str, Enum):
    """Product type (margin/position)."""
    INTRADAY = "INTRADAY"
    DELIVERY = "DELIVERY"
    MARGIN = "MARGIN"


@dataclass
class OrderIntent:
    """Intent to place an order.

    Represents a complete trading decision before it's sent to a broker.
    """

    symbol: str  # Trading symbol (e.g., "RELIANCE.NS", "AAPL")
    exchange: str  # Exchange identifier (e.g., "NSE", "NYSE")
    side: OrderSide  # BUY or SELL
    quantity: int  # Number of shares/contracts
    order_type: OrderType  # MARKET, LIMIT, etc.
    price: Optional[float] = None  # Required for LIMIT orders
    trigger_price: Optional[float] = None  # Required for STOP_LOSS orders
    product: ProductType = ProductType.DELIVERY  # Product type
    validity: OrderValidity = OrderValidity.DAY  # Order validity

    def __post_init__(self):
        """Validate order intent after initialization."""
        if self.quantity <= 0:
            raise ValueError(f"Quantity must be positive, got {self.quantity}")

        if self.order_type == OrderType.LIMIT and self.price is None:
            raise ValueError("LIMIT orders require a price")

        if self.order_type in (OrderType.STOP_LOSS, OrderType.STOP_LOSS_LIMIT) and self.trigger_price is None:
            raise ValueError(f"{self.order_type} orders require a trigger_price")

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for logging/serialization."""
        return {
            "symbol": self.symbol,
            "exchange": self.exchange,
            "side": self.side.value,
            "quantity": self.quantity,
            "order_type": self.order_type.value,
            "price": self.price,
            "trigger_price": self.trigger_price,
            "product": self.product.value,
            "validity": self.validity.value,
        }


@dataclass
class OrderResult:
    """Result of an order placement attempt."""

    success: bool  # True if order was placed successfully
    order_id: Optional[str] = None  # Broker's order ID if successful
    message: str = ""  # Human-readable result message
    execution_price: Optional[float] = None  # Price for MARKET orders
    timestamp: Optional[str] = None  # When the order was executed

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for logging/serialization."""
        return {
            "success": self.success,
            "order_id": self.order_id,
            "message": self.message,
            "execution_price": self.execution_price,
            "timestamp": self.timestamp,
        }


class BrokerClient(ABC):
    """Abstract base class for broker implementations.

    All broker integrations must implement this interface to ensure
    consistent behavior across different brokers.
    """

    def __init__(self, config: Dict[str, Any]):
        """Initialize the broker client.

        Args:
            config: Broker-specific configuration (API keys, credentials, etc.)
        """
        self.config = config
        self._authenticated = False

    @abstractmethod
    def authenticate(self) -> bool:
        """Authenticate with the broker API.

        Returns:
            True if authentication successful, False otherwise

        Raises:
            ValueError: If credentials are missing or invalid
            Exception: For broker-specific authentication errors
        """
        pass

    @abstractmethod
    def get_positions(self) -> List[Dict[str, Any]]:
        """Get current open positions.

        Returns:
            List of position dictionaries with keys:
            - symbol: Trading symbol
            - exchange: Exchange identifier
            - quantity: Quantity held (positive for long, negative for short)
            - average_price: Average entry price
            - last_price: Current market price
            - pnl: Unrealized profit/loss
        """
        pass

    @abstractmethod
    def get_holdings(self) -> List[Dict[str, Any]]:
        """Get current portfolio holdings.

        Returns:
            List of holding dictionaries with keys:
            - symbol: Trading symbol
            - exchange: Exchange identifier
            - quantity: Quantity held
            - average_price: Average entry price
            - current_value: Current market value
        """
        pass

    @abstractmethod
    def get_funds(self) -> Dict[str, float]:
        """Get available funds and margin.

        Returns:
            Dictionary with keys:
            - available_cash: Cash available for trading
            - margin_used: Margin currently in use
            - margin_available: Margin remaining
            - total_value: Total portfolio value
        """
        pass

    @abstractmethod
    def get_quote(self, symbol: str, exchange: str) -> Dict[str, Any]:
        """Get current market quote for a symbol.

        Args:
            symbol: Trading symbol
            exchange: Exchange identifier

        Returns:
            Dictionary with keys:
            - symbol: Trading symbol
            - last_price: Last traded price
            - bid_price: Best bid price
            - ask_price: Best ask price
            - volume: Trading volume
            - timestamp: Quote timestamp
        """
        pass

    @abstractmethod
    def place_order(self, intent: OrderIntent) -> OrderResult:
        """Place an order.

        Args:
            intent: OrderIntent with all order details

        Returns:
            OrderResult with execution details

        Raises:
            ValueError: If order parameters are invalid
            Exception: For broker-specific errors
        """
        pass

    @abstractmethod
    def cancel_order(self, order_id: str) -> bool:
        """Cancel an open order.

        Args:
            order_id: Broker's order ID

        Returns:
            True if cancellation successful, False otherwise

        Raises:
            ValueError: If order_id is not found or order already executed
        """
        pass

    @abstractmethod
    def order_history(self, symbol: str | None = None) -> List[Dict[str, Any]]:
        """Get order history.

        Args:
            symbol: Optional symbol filter. If None, returns all orders.

        Returns:
            List of order dictionaries with keys:
            - order_id: Unique order identifier
            - symbol: Trading symbol
            - exchange: Exchange identifier
            - side: BUY or SELL
            - quantity: Order quantity
            - price: Order price (None for market orders)
            - filled_quantity: Quantity actually filled
            - status: Order status (PENDING, FILLED, CANCELLED, REJECTED)
            - timestamp: Order placement timestamp
        """
        pass
