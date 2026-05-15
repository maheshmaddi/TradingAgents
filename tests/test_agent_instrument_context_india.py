"""Tests for build_instrument_context with Indian market support.

Verifies that INR/IST/NSE tokens are correctly injected when the ticker is
an Indian stock, and that the config["market"] override takes precedence.
"""

from __future__ import annotations

import pytest


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def base_config():
    from tradingagents.default_config import DEFAULT_CONFIG
    import copy
    return copy.deepcopy(DEFAULT_CONFIG)


# ---------------------------------------------------------------------------
# Indian ticker auto-detection
# ---------------------------------------------------------------------------

class TestBuildInstrumentContextIndia:
    def test_ns_ticker_gets_inr_currency(self, base_config):
        from tradingagents.agents.utils.agent_utils import build_instrument_context

        ctx = build_instrument_context("RELIANCE.NS", base_config)

        assert ctx["currency"] == "INR"
        assert ctx["currency_symbol"] == "₹"

    def test_bo_ticker_gets_inr_currency(self, base_config):
        from tradingagents.agents.utils.agent_utils import build_instrument_context

        ctx = build_instrument_context("TCS.BO", base_config)

        assert ctx["currency"] == "INR"
        assert ctx["currency_symbol"] == "₹"

    def test_ns_ticker_gets_ist_timezone(self, base_config):
        from tradingagents.agents.utils.agent_utils import build_instrument_context

        ctx = build_instrument_context("INFY.NS", base_config)

        assert ctx["timezone"] == "Asia/Kolkata"

    def test_ns_ticker_gets_nse_trading_hours(self, base_config):
        from tradingagents.agents.utils.agent_utils import build_instrument_context

        ctx = build_instrument_context("HDFCBANK.NS", base_config)

        assert "9:15" in ctx["trading_hours"]
        assert "3:30" in ctx["trading_hours"]

    def test_ns_ticker_gets_sebi_regulators(self, base_config):
        from tradingagents.agents.utils.agent_utils import build_instrument_context

        ctx = build_instrument_context("RELIANCE.NS", base_config)

        assert "SEBI" in ctx["regulators"]
        assert "RBI" in ctx["regulators"]

    def test_ns_ticker_gets_nifty_benchmark(self, base_config):
        from tradingagents.agents.utils.agent_utils import build_instrument_context

        ctx = build_instrument_context("TCS.NS", base_config)

        assert ctx["benchmark"] == "^NSEI"

    def test_ns_ticker_gets_apr_mar_fiscal_year(self, base_config):
        from tradingagents.agents.utils.agent_utils import build_instrument_context

        ctx = build_instrument_context("WIPRO.NS", base_config)

        assert "Apr" in ctx["fiscal_year"]
        assert "Mar" in ctx["fiscal_year"]

    def test_ns_ticker_market_is_in(self, base_config):
        from tradingagents.agents.utils.agent_utils import build_instrument_context

        ctx = build_instrument_context("RELIANCE.NS", base_config)

        assert ctx["market"] == "IN"

    def test_ns_ticker_exchanges_include_nse(self, base_config):
        from tradingagents.agents.utils.agent_utils import build_instrument_context

        ctx = build_instrument_context("RELIANCE.NS", base_config)

        assert "NSE" in ctx["exchanges"]

    def test_ticker_field_preserved_exactly(self, base_config):
        from tradingagents.agents.utils.agent_utils import build_instrument_context

        ctx = build_instrument_context("RELIANCE.NS", base_config)

        assert ctx["ticker"] == "RELIANCE.NS"


# ---------------------------------------------------------------------------
# US ticker — defaults unchanged
# ---------------------------------------------------------------------------

class TestBuildInstrumentContextUS:
    def test_us_ticker_gets_usd(self, base_config):
        from tradingagents.agents.utils.agent_utils import build_instrument_context

        ctx = build_instrument_context("AAPL", base_config)

        assert ctx["currency"] == "USD"
        assert ctx["currency_symbol"] == "$"

    def test_us_ticker_gets_et_timezone(self, base_config):
        from tradingagents.agents.utils.agent_utils import build_instrument_context

        ctx = build_instrument_context("SPY", base_config)

        assert ctx["timezone"] == "America/New_York"

    def test_us_ticker_gets_nyse_hours(self, base_config):
        from tradingagents.agents.utils.agent_utils import build_instrument_context

        ctx = build_instrument_context("MSFT", base_config)

        assert "9:30" in ctx["trading_hours"]

    def test_us_ticker_market_is_us(self, base_config):
        from tradingagents.agents.utils.agent_utils import build_instrument_context

        ctx = build_instrument_context("AAPL", base_config)

        assert ctx["market"] == "US"


# ---------------------------------------------------------------------------
# config["market"] override takes precedence over ticker suffix
# ---------------------------------------------------------------------------

class TestBuildInstrumentContextMarketOverride:
    def test_market_us_override_with_indian_ticker(self, base_config):
        """Explicit config['market']='US' must beat .NS suffix detection."""
        from tradingagents.agents.utils.agent_utils import build_instrument_context

        base_config["market"] = "US"
        ctx = build_instrument_context("RELIANCE.NS", base_config)

        assert ctx["market"] == "US"
        assert ctx["currency"] == "USD"

    def test_market_in_override_with_us_ticker(self, base_config):
        """Explicit config['market']='IN' must beat AAPL (no suffix)."""
        from tradingagents.agents.utils.agent_utils import build_instrument_context

        base_config["market"] = "IN"
        ctx = build_instrument_context("AAPL", base_config)

        assert ctx["market"] == "IN"
        assert ctx["currency"] == "INR"

    def test_unknown_market_falls_back_to_ticker_detection(self, base_config):
        """An unrecognised config['market'] value should fall back to ticker detection."""
        from tradingagents.agents.utils.agent_utils import build_instrument_context

        base_config["market"] = "XX"  # not in market_profiles
        ctx = build_instrument_context("RELIANCE.NS", base_config)

        assert ctx["market"] == "IN"


# ---------------------------------------------------------------------------
# format_instrument_context_str
# ---------------------------------------------------------------------------

class TestFormatInstrumentContextStr:
    def test_contains_ticker(self, base_config):
        from tradingagents.agents.utils.agent_utils import (
            build_instrument_context,
            format_instrument_context_str,
        )

        ctx = build_instrument_context("RELIANCE.NS", base_config)
        text = format_instrument_context_str(ctx)

        assert "RELIANCE.NS" in text

    def test_contains_currency_symbol(self, base_config):
        from tradingagents.agents.utils.agent_utils import (
            build_instrument_context,
            format_instrument_context_str,
        )

        ctx = build_instrument_context("RELIANCE.NS", base_config)
        text = format_instrument_context_str(ctx)

        assert "₹" in text

    def test_contains_regulators(self, base_config):
        from tradingagents.agents.utils.agent_utils import (
            build_instrument_context,
            format_instrument_context_str,
        )

        ctx = build_instrument_context("TCS.NS", base_config)
        text = format_instrument_context_str(ctx)

        assert "SEBI" in text

    def test_returns_string(self, base_config):
        from tradingagents.agents.utils.agent_utils import (
            build_instrument_context,
            format_instrument_context_str,
        )

        ctx = build_instrument_context("INFY.NS", base_config)
        assert isinstance(format_instrument_context_str(ctx), str)
