"""Tests for market detection and configuration resolution."""

import pytest

from tradingagents.markets import detect_market_from_ticker, resolve_market_config
from tradingagents.default_config import DEFAULT_CONFIG


class TestMarketDetection:
    """Test market detection from ticker symbols."""

    def test_detect_market_from_ticker_us(self):
        """Test US market detection."""
        assert detect_market_from_ticker("AAPL") == "US"
        assert detect_market_from_ticker("MSFT") == "US"
        assert detect_market_from_ticker("GOOGL") == "US"
        assert detect_market_from_ticker("TSLA") == "US"

    def test_detect_market_from_ticker_indian_nse(self):
        """Test Indian market detection (NSE)."""
        assert detect_market_from_ticker("RELIANCE.NS") == "IN"
        assert detect_market_from_ticker("TCS.NS") == "IN"
        assert detect_market_from_ticker("INFY.NS") == "IN"

    def test_detect_market_from_ticker_indian_bse(self):
        """Test Indian market detection (BSE)."""
        assert detect_market_from_ticker("TCS.BO") == "IN"
        assert detect_market_from_ticker("500870.BO") == "IN"

    def test_detect_market_from_ticker_case_insensitive(self):
        """Test that detection is case-insensitive."""
        assert detect_market_from_ticker("reliance.ns") == "IN"
        assert detect_market_from_ticker("AAPL") == "US"
        assert detect_market_from_ticker("Tcs.Bo") == "IN"


class TestMarketConfigResolution:
    """Test market configuration resolution with precedence."""

    def test_resolve_market_cli_flag_precedence(self):
        """Test CLI flag has highest precedence."""
        config = DEFAULT_CONFIG.copy()

        # CLI flag overrides ticker auto-detection
        resolved = resolve_market_config("us", "RELIANCE.NS", config)
        assert resolved["market"] == "US"
        assert resolved["currency"] == "USD"

        # CLI flag india overrides ticker auto-detection
        resolved = resolve_market_config("india", "AAPL", config)
        assert resolved["market"] == "IN"
        assert resolved["currency"] == "INR"

    def test_resolve_market_explicit_config(self):
        """Test explicit config has second precedence."""
        config = DEFAULT_CONFIG.copy()
        config["market"] = "IN"

        # Explicit config overrides ticker auto-detection
        resolved = resolve_market_config(None, "AAPL", config)
        assert resolved["market"] == "IN"
        assert resolved["currency"] == "INR"

    def test_resolve_market_ticker_auto_detect(self):
        """Test ticker auto-detection as fallback."""
        config = DEFAULT_CONFIG.copy()

        # Indian ticker detected
        resolved = resolve_market_config(None, "RELIANCE.NS", config)
        assert resolved["market"] == "IN"
        assert resolved["currency"] == "INR"
        assert resolved["currency_symbol"] == "₹"

        # US ticker detected
        resolved = resolve_market_config(None, "AAPL", config)
        assert resolved["market"] == "US"
        assert resolved["currency"] == "USD"
        assert resolved["currency_symbol"] == "$"

    def test_resolve_market_auto_flag(self):
        """Test --market auto flag uses ticker detection."""
        config = DEFAULT_CONFIG.copy()

        # auto flag triggers ticker detection
        resolved = resolve_market_config("auto", "RELIANCE.NS", config)
        assert resolved["market"] == "IN"
        assert resolved["currency"] == "INR"


class TestMarketProfiles:
    """Test market profile configuration."""

    def test_us_market_profile(self):
        """Test US market profile values."""
        config = DEFAULT_CONFIG.copy()
        us_profile = config["market_profiles"]["US"]

        assert us_profile["currency"] == "USD"
        assert us_profile["currency_symbol"] == "$"
        assert us_profile["timezone"] == "America/New_York"
        assert "NYSE" in us_profile["exchanges"]
        assert "NASDAQ" in us_profile["exchanges"]
        assert us_profile["benchmark"] == "SPY"
        assert us_profile["regulators"] == "SEC"
        assert us_profile["fiscal_year"] == "Jan–Dec"

    def test_india_market_profile(self):
        """Test India market profile values."""
        config = DEFAULT_CONFIG.copy()
        india_profile = config["market_profiles"]["IN"]

        assert india_profile["currency"] == "INR"
        assert india_profile["currency_symbol"] == "₹"
        assert india_profile["timezone"] == "Asia/Kolkata"
        assert "NSE" in india_profile["exchanges"]
        assert "BSE" in india_profile["exchanges"]
        assert india_profile["benchmark"] == "^NSEI"
        assert india_profile["regulators"] == "SEBI, RBI"
        assert india_profile["fiscal_year"] == "Apr–Mar"
