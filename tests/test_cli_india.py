"""Tests for CLI India market support."""

import pytest

from cli.utils import normalize_ticker_symbol


class TestTickerNormalization:
    """Test ticker symbol normalization with Indian exchange suffixes."""

    def test_normalize_preserves_ns_suffix(self):
        """Test that .NS suffix is preserved and root is uppercased."""
        assert normalize_ticker_symbol("reliance.ns") == "RELIANCE.NS"
        assert normalize_ticker_symbol("TCS.NS") == "TCS.NS"
        assert normalize_ticker_symbol("infy.ns") == "INFY.NS"

    def test_normalize_preserves_bo_suffix(self):
        """Test that .BO suffix is preserved and root is uppercased."""
        assert normalize_ticker_symbol("tcs.bo") == "TCS.BO"
        assert normalize_ticker_symbol("RELIANCE.BO") == "RELIANCE.BO"
        assert normalize_ticker_symbol("500870.bo") == "500870.BO"

    def test_normalize_preserves_other_suffixes(self):
        """Test that other exchange suffixes are preserved."""
        assert normalize_ticker_symbol("aapl") == "AAPL"
        assert normalize_ticker_symbol("7203.T") == "7203.T"
        assert normalize_ticker_symbol("0700.HK") == "0700.HK"
        assert normalize_ticker_symbol("CNC.TO") == "CNC.TO"
        assert normalize_ticker_symbol("barc.L") == "BARC.L"

    def test_normalize_handles_whitespace(self):
        """Test that whitespace is trimmed."""
        assert normalize_ticker_symbol("  RELIANCE.NS  ") == "RELIANCE.NS"
        assert normalize_ticker_symbol("\tTCS.NS\n") == "TCS.NS"

    def test_normalize_handles_case_insensitive_root(self):
        """Test that root symbol is uppercased but suffix case is preserved."""
        # Suffix should match exact case in our normalization (we uppercase both)
        assert normalize_ticker_symbol("Reliance.ns") == "RELIANCE.NS"
        assert normalize_ticker_symbol("TcS.Bo") == "TCS.BO"


class TestTickerInputExamples:
    """Test that ticker examples in CLI include Indian stocks."""

    def test_ticker_examples_include_indian_stocks(self):
        """Test TICKER_INPUT_EXAMPLES includes Indian tickers."""
        from cli.utils import TICKER_INPUT_EXAMPLES

        # Check that Indian ticker examples are present
        assert "RELIANCE.NS" in TICKER_INPUT_EXAMPLES
        assert "INFY.NS" in TICKER_INPUT_EXAMPLES
        assert "TCS.NS" in TICKER_INPUT_EXAMPLES
        assert "HDFCBANK.NS" in TICKER_INPUT_EXAMPLES
        assert "TCS.BO" in TICKER_INPUT_EXAMPLES
