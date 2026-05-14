"""Tests for NSE data vendor (tradingagents/dataflows/nse.py).

All tests mock the nsepython dependency so they run without external
network calls or optional packages installed.
"""

from __future__ import annotations

import pandas as pd
import pytest
from unittest.mock import patch, MagicMock


# ---------------------------------------------------------------------------
# Helper: minimal OHLCV DataFrame nsepython would return
# ---------------------------------------------------------------------------

def _mock_equity_df():
    return pd.DataFrame(
        {
            "CH_OPENING_PRICE": [2900.0, 2920.0],
            "CH_TRADE_HIGH_PRICE": [2950.0, 2940.0],
            "CH_TRADE_LOW_PRICE": [2880.0, 2900.0],
            "CH_CLOSING_PRICE": [2930.0, 2910.0],
            "CH_TOT_TRADED_QTY": [1_000_000, 900_000],
            "CH_TIMESTAMP": ["2025-01-27", "2025-01-28"],
        }
    )


# ---------------------------------------------------------------------------
# _strip_nse_suffix
# ---------------------------------------------------------------------------

class TestStripNseSuffix:
    def test_removes_ns_suffix(self):
        from tradingagents.dataflows.nse import _strip_nse_suffix
        assert _strip_nse_suffix("RELIANCE.NS") == "RELIANCE"

    def test_uppercase_without_suffix(self):
        from tradingagents.dataflows.nse import _strip_nse_suffix
        assert _strip_nse_suffix("tcs") == "TCS"

    def test_no_suffix_passthrough(self):
        from tradingagents.dataflows.nse import _strip_nse_suffix
        assert _strip_nse_suffix("INFY") == "INFY"


# ---------------------------------------------------------------------------
# get_stock_data_nse
# ---------------------------------------------------------------------------

class TestGetStockDataNse:
    def test_returns_dataframe_on_success(self):
        from tradingagents.dataflows.nse import get_stock_data_nse

        mock_df = _mock_equity_df()
        with patch.dict("sys.modules", {"nsepython": MagicMock(equity_history=MagicMock(return_value=mock_df))}):
            result = get_stock_data_nse("RELIANCE.NS", "2025-01-01", "2025-01-31")
        assert isinstance(result, pd.DataFrame)

    def test_falls_back_to_yfinance_when_nsepython_missing(self):
        from tradingagents.dataflows.nse import get_stock_data_nse

        fallback_df = pd.DataFrame({"Close": [2930.0]})
        # get_YFin_data_online is imported locally inside the fallback, so
        # patch it at the source module where it actually lives.
        with patch.dict("sys.modules", {"nsepython": None}):
            with patch("tradingagents.dataflows.y_finance.get_YFin_data_online", return_value=fallback_df) as mock_yf:
                result = get_stock_data_nse("RELIANCE.NS", "2025-01-01", "2025-01-31")
        mock_yf.assert_called_once()
        assert result is fallback_df


# ---------------------------------------------------------------------------
# get_quote_nse
# ---------------------------------------------------------------------------

class TestGetQuoteNse:
    def test_returns_dict_with_symbol(self):
        from tradingagents.dataflows.nse import get_quote_nse

        mock_nsepy = MagicMock()
        mock_nsepy.get_quote.return_value = {
            "lastPrice": 2930.0,
            "change": 10.0,
            "pChange": 0.34,
            "totalTradedVolume": 1_000_000,
        }
        with patch.dict("sys.modules", {"nsepython": mock_nsepy, "nsepy": mock_nsepy}):
            result = get_quote_nse("RELIANCE.NS")

        assert isinstance(result, dict)
        assert "symbol" in result

    def test_returns_dict_on_import_failure(self):
        """When nsepython is unavailable the function falls back gracefully."""
        from tradingagents.dataflows.nse import get_quote_nse

        fallback_df = pd.DataFrame({"close": [2930.0], "volume": [1_000_000]})
        with patch.dict("sys.modules", {"nsepython": None, "nsepy": None}):
            with patch("tradingagents.dataflows.y_finance.get_YFin_data_online", return_value=fallback_df):
                result = get_quote_nse("RELIANCE.NS")

        assert isinstance(result, dict)


# ---------------------------------------------------------------------------
# get_fno_lot_size
# ---------------------------------------------------------------------------

class TestGetFnoLotSize:
    def test_returns_int_or_none(self):
        from tradingagents.dataflows.nse import get_fno_lot_size

        mock_nse = MagicMock()
        mock_nse.get_fno_lot_sizes.return_value = {"RELIANCE": 250}
        with patch.dict("sys.modules", {"nsepython": mock_nse}):
            result = get_fno_lot_size("RELIANCE.NS")

        assert result is None or isinstance(result, int)


# ---------------------------------------------------------------------------
# get_index_constituents_nse
# ---------------------------------------------------------------------------

class TestGetIndexConstituentsNse:
    def test_returns_list(self):
        from tradingagents.dataflows.nse import get_index_constituents_nse

        mock_nse = MagicMock()
        mock_nse.nse_eq_symbols.return_value = ["RELIANCE", "TCS", "INFY"]
        with patch.dict("sys.modules", {"nsepython": mock_nse}):
            result = get_index_constituents_nse()

        assert isinstance(result, list)
