"""Tests for BSE data vendor (tradingagents/dataflows/bse.py).

All tests mock the bsedata dependency so they run without external
network calls or optional packages installed.
"""

from __future__ import annotations

import pandas as pd
import pytest
from unittest.mock import patch, MagicMock


# ---------------------------------------------------------------------------
# _strip_bse_suffix
# ---------------------------------------------------------------------------

class TestStripBseSuffix:
    def test_removes_bo_suffix(self):
        from tradingagents.dataflows.bse import _strip_bse_suffix
        assert _strip_bse_suffix("TCS.BO") == "TCS"

    def test_uppercase_without_suffix(self):
        from tradingagents.dataflows.bse import _strip_bse_suffix
        assert _strip_bse_suffix("reliance.bo") == "RELIANCE"

    def test_no_suffix_passthrough(self):
        from tradingagents.dataflows.bse import _strip_bse_suffix
        assert _strip_bse_suffix("INFY") == "INFY"


# ---------------------------------------------------------------------------
# get_quote_bse
# ---------------------------------------------------------------------------

class TestGetQuoteBse:
    def _make_mock_bse(self):
        mock_bse_module = MagicMock()
        mock_bse_instance = MagicMock()
        # currentStatus must be "Active" for get_quote_bse to return the quote dict
        mock_bse_instance.getQuote.return_value = {
            "companyName": "Tata Consultancy Services",
            "currentValue": 3500.0,
            "currentStatus": "Active",
            "change": 25.0,
            "pChange": 0.72,
            "totalTradedVolume": 500_000,
            "high": 3550.0,
            "low": 3480.0,
            "open": 3490.0,
            "prevValue": 3475.0,
        }
        mock_bse_module.BSE.return_value = mock_bse_instance
        return mock_bse_module

    def test_returns_dict_with_symbol(self):
        from tradingagents.dataflows.bse import get_quote_bse

        mock_bse_module = self._make_mock_bse()
        with patch.dict("sys.modules", {"bsedata": mock_bse_module, "bsedata.bse": mock_bse_module}):
            result = get_quote_bse("TCS.BO")

        assert isinstance(result, dict)
        assert "symbol" in result

    def test_returns_dict_on_import_failure(self):
        """When bsedata is unavailable the function falls back gracefully."""
        from tradingagents.dataflows.bse import get_quote_bse

        fallback_df = pd.DataFrame({"close": [3500.0], "volume": [500_000]})
        with patch.dict("sys.modules", {"bsedata": None, "bsedata.bse": None}):
            with patch("tradingagents.dataflows.y_finance.get_YFin_data_online", return_value=fallback_df):
                result = get_quote_bse("TCS.BO")

        assert isinstance(result, dict)


# ---------------------------------------------------------------------------
# get_top_gainers_bse
# ---------------------------------------------------------------------------

class TestGetTopGainersBse:
    def test_returns_list(self):
        from tradingagents.dataflows.bse import get_top_gainers_bse

        mock_bse_module = MagicMock()
        mock_instance = MagicMock()
        mock_instance.getTopGainers.return_value = [
            {"companyName": "HDFC Bank", "currentValue": 1700.0, "percentChange": 2.5},
        ]
        mock_bse_module.BSE.return_value = mock_instance
        with patch.dict("sys.modules", {"bsedata": mock_bse_module, "bsedata.bse": mock_bse_module}):
            result = get_top_gainers_bse(limit=5)

        assert isinstance(result, list)

    def test_returns_empty_list_on_import_failure(self):
        from tradingagents.dataflows.bse import get_top_gainers_bse

        with patch.dict("sys.modules", {"bsedata": None, "bsedata.bse": None}):
            result = get_top_gainers_bse()

        assert isinstance(result, list)


# ---------------------------------------------------------------------------
# get_top_losers_bse
# ---------------------------------------------------------------------------

class TestGetTopLosersBse:
    def test_returns_list(self):
        from tradingagents.dataflows.bse import get_top_losers_bse

        mock_bse_module = MagicMock()
        mock_instance = MagicMock()
        mock_instance.getTopLosers.return_value = [
            {"companyName": "Infosys", "currentValue": 1400.0, "percentChange": -1.8},
        ]
        mock_bse_module.BSE.return_value = mock_instance
        with patch.dict("sys.modules", {"bsedata": mock_bse_module, "bsedata.bse": mock_bse_module}):
            result = get_top_losers_bse(limit=5)

        assert isinstance(result, list)


# ---------------------------------------------------------------------------
# get_stock_data_bse
# ---------------------------------------------------------------------------

class TestGetStockDataBse:
    def test_falls_back_to_yfinance_when_bsedata_missing(self):
        from tradingagents.dataflows.bse import get_stock_data_bse

        fallback_df = pd.DataFrame({"Close": [3500.0]})
        # get_YFin_data_online is imported locally inside the fallback, so
        # patch it at the source module where it actually lives.
        with patch.dict("sys.modules", {"bsedata": None, "bsedata.bse": None}):
            with patch("tradingagents.dataflows.y_finance.get_YFin_data_online", return_value=fallback_df) as mock_yf:
                result = get_stock_data_bse("TCS.BO", "2025-01-01", "2025-01-31")

        mock_yf.assert_called_once()
        assert result is fallback_df
