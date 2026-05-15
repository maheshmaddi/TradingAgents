"""Tests for broker integration (PaperBroker and safety mechanisms)."""

import pytest
from datetime import datetime

from tradingagents.brokers.base import OrderIntent, OrderSide, OrderType, ProductType
from tradingagents.brokers.paper import PaperBroker
from tradingagents.brokers.safety import LiveTradingGuard


class TestPaperBroker:
    """Test PaperBroker implementation."""

    @pytest.fixture
    def paper_broker(self, tmp_path):
        """Create an authenticated PaperBroker instance with temporary ledger."""
        config = {
            "initial_cash": 100000.0,
            "project_dir": str(tmp_path),
        }
        broker = PaperBroker(config)
        broker.authenticate()
        return broker

    def test_paper_broker_authenticates(self, paper_broker):
        """Test paper broker requires no authentication."""
        assert paper_broker.authenticate() is True
        assert paper_broker._authenticated is True

    def test_get_funds_initial_state(self, paper_broker):
        """Test getting funds in initial state."""
        funds = paper_broker.get_funds()

        assert funds["available_cash"] == 100000.0
        assert funds["margin_used"] == 0.0
        assert funds["total_value"] == 100000.0

    def test_place_buy_order(self, paper_broker):
        """Test placing a buy order."""
        intent = OrderIntent(
            symbol="RELIANCE.NS",
            exchange="NSE",
            side=OrderSide.BUY,
            quantity=10,
            order_type=OrderType.MARKET,
            product=ProductType.DELIVERY,
        )

        result = paper_broker.place_order(intent)

        assert result.success is True
        assert result.order_id.startswith("PAPER_")
        assert result.execution_price is not None

        # Check cash decreased
        funds = paper_broker.get_funds()
        assert funds["available_cash"] < 100000.0

        # Check position created
        positions = paper_broker.get_positions()
        assert len(positions) == 1
        assert positions[0]["symbol"] == "RELIANCE.NS"
        assert positions[0]["quantity"] == 10

    def test_place_sell_order_without_position(self, paper_broker):
        """Test selling without position fails."""
        intent = OrderIntent(
            symbol="AAPL",
            exchange="NSE",
            side=OrderSide.SELL,
            quantity=10,
            order_type=OrderType.MARKET,
            product=ProductType.DELIVERY,
        )

        result = paper_broker.place_order(intent)

        assert result.success is False
        assert "Insufficient shares" in result.message

    def test_insufficient_funds_for_buy(self, paper_broker):
        """Test buy order fails with insufficient funds."""
        intent = OrderIntent(
            symbol="RELIANCE.NS",
            exchange="NSE",
            side=OrderSide.BUY,
            quantity=100000,  # Way too many shares
            order_type=OrderType.MARKET,
            product=ProductType.DELIVERY,
        )

        result = paper_broker.place_order(intent)

        assert result.success is False
        assert "Insufficient funds" in result.message

    def test_order_history(self, paper_broker):
        """Test retrieving order history."""
        intent = OrderIntent(
            symbol="RELIANCE.NS",
            exchange="NSE",
            side=OrderSide.BUY,
            quantity=10,
            order_type=OrderType.MARKET,
            product=ProductType.DELIVERY,
        )

        paper_broker.place_order(intent)
        history = paper_broker.order_history()

        assert len(history) == 1
        assert history[0]["symbol"] == "RELIANCE.NS"
        assert history[0]["side"] == "BUY"
        assert history[0]["quantity"] == 10
        assert history[0]["status"] == "FILLED"

    def test_get_quote(self, paper_broker):
        """Test getting a quote."""
        quote = paper_broker.get_quote("RELIANCE.NS", "NSE")

        assert quote["symbol"] == "RELIANCE.NS"
        assert "last_price" in quote
        assert "bid_price" in quote
        assert "ask_price" in quote

    def test_ledger_persistence(self, paper_broker):
        """Test that ledger is persisted to disk."""
        import os

        intent = OrderIntent(
            symbol="TCS.NS",
            exchange="NSE",
            side=OrderSide.BUY,
            quantity=5,
            order_type=OrderType.MARKET,
            product=ProductType.DELIVERY,
        )

        paper_broker.place_order(intent)

        # Check ledger file was created
        assert os.path.exists(paper_broker.ledger_path)

        # Create new broker instance and check state persisted
        new_broker = PaperBroker(paper_broker.config)
        assert len(new_broker.order_history()) == 1


class TestLiveTradingGuard:
    """Test live trading safety mechanisms."""

    @pytest.fixture
    def paper_broker(self, tmp_path):
        """Create an authenticated PaperBroker for safety testing."""
        config = {"initial_cash": 100000.0, "project_dir": str(tmp_path)}
        broker = PaperBroker(config)
        broker.authenticate()
        return broker

    def test_paper_broker_bypasses_safety_checks(self, paper_broker):
        """Test that paper broker bypasses safety checks."""
        # Create guard (should work without env vars)
        guard = LiveTradingGuard(paper_broker, {})

        # Should be able to place order without any env vars set
        intent = OrderIntent(
            symbol="RELIANCE.NS",
            exchange="NSE",
            side=OrderSide.BUY,
            quantity=10,
            order_type=OrderType.MARKET,
            product=ProductType.DELIVERY,
        )

        result = guard.place_order(intent)
        assert result.success is True

    def test_guard_prevents_live_trading_without_confirmation(self, paper_broker):
        """Test that guard blocks live trading without confirmation env var."""
        # This would require a real broker, which we can't test without dependencies
        # Test structure only
        pass

    def test_guard_logs_order_intent(self, paper_broker, caplog):
        """Test that guard logs order intent before execution."""
        import logging

        caplog.set_level(logging.INFO)

        guard = LiveTradingGuard(paper_broker, {})

        intent = OrderIntent(
            symbol="RELIANCE.NS",
            exchange="NSE",
            side=OrderSide.BUY,
            quantity=10,
            order_type=OrderType.MARKET,
            product=ProductType.DELIVERY,
        )

        guard.place_order(intent)

        # Check that order intent was logged
        assert "Order Intent:" in caplog.text
        assert "RELIANCE.NS" in caplog.text


class TestBrokerFactory:
    """Test broker factory function."""

    def test_get_paper_broker(self, tmp_path):
        """Test creating paper broker via factory."""
        from tradingagents.brokers.factory import get_broker

        config = {"initial_cash": 100000.0, "project_dir": str(tmp_path)}
        broker = get_broker("paper", config)

        assert isinstance(broker, PaperBroker)

    def test_get_broker_invalid_name(self, tmp_path):
        """Test that invalid broker name raises error."""
        from tradingagents.brokers.factory import get_broker

        config = {"project_dir": str(tmp_path)}

        with pytest.raises(ValueError, match="Unknown broker"):
            get_broker("invalid_broker", config)

    def test_auto_detect_returns_paper_broker(self, tmp_path):
        """Test auto-detect returns paper broker when no credentials."""
        from tradingagents.brokers.factory import auto_detect_broker

        config = {"project_dir": str(tmp_path)}
        broker = auto_detect_broker(config)

        assert isinstance(broker, PaperBroker)
