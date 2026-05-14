"""BSE (Bombay Stock Exchange) data vendor interface.

This module provides a wrapper around bsedata for fetching BSE data,
mirroring the function signatures used by yfinance for consistency.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
import pandas as pd


def _strip_bse_suffix(symbol: str) -> str:
    """Remove .BO suffix from symbol if present.

    Args:
        symbol: Symbol with or without .BO suffix

    Returns:
        Symbol without .BO suffix

    Examples:
        >>> _strip_bse_suffix("TCS.BO")
        'TCS'
        >>> _strip_bse_suffix("500870")
        '500870'
    """
    return symbol.upper().replace(".BO", "").strip()


def get_quote_bse(symbol: str) -> Dict[str, Any]:
    """Fetch current quote data for a BSE stock.

    Args:
        symbol: Stock symbol (with or without .BO suffix)

    Returns:
        Dictionary with current price data

    Note:
        This function requires bsedata to be installed.
        Falls back to yfinance if bsedata is not available.
    """
    try:
        from bsedata.bse import BSE
    except ImportError:
        # Fallback to yfinance if bsedata not installed
        from .y_finance import get_YFin_data_online
        df = get_YFin_data_online(symbol)
        if not df.empty:
            latest = df.iloc[-1]
            return {
                "symbol": symbol,
                "last_price": latest.get("close", 0),
                "volume": latest.get("volume", 0),
            }
        return {}

    clean_symbol = _strip_bse_suffix(symbol)

    try:
        bse = BSE(update_codes=True)
        quote = bse.getQuote(clean_symbol)

        if quote and "currentStatus" in quote and quote["currentStatus"] == "Active":
            return {
                "symbol": symbol,
                "last_price": quote.get("currentValue", 0),
                "volume": quote.get("totalTradedVolume", 0),
                "high": quote.get("high", 0),
                "low": quote.get("low", 0),
                "open": quote.get("open", 0),
                "prev_close": quote.get("prevValue", 0),
            }
    except Exception as e:
        # Fallback to yfinance on error
        pass

    from .y_finance import get_YFin_data_online
    df = get_YFin_data_online(symbol)
    if not df.empty:
        latest = df.iloc[-1]
        return {
            "symbol": symbol,
            "last_price": latest.get("close", 0),
            "volume": latest.get("volume", 0),
        }
    return {}


def get_top_gainers_bse(limit: int = 10) -> List[Dict[str, Any]]:
    """Fetch top gainers on BSE.

    Args:
        limit: Number of top gainers to return

    Returns:
        List of dictionaries with stock data

    Note:
        Falls back to empty list if bsedata is not available.
    """
    try:
        from bsedata.bse import BSE
    except ImportError:
        return []

    try:
        bse = BSE()
        gainers = bse.topGainers()

        if gainers and "data" in gainers:
            return gainers["data"][:limit]
    except Exception as e:
        pass

    return []


def get_top_losers_bse(limit: int = 10) -> List[Dict[str, Any]]:
    """Fetch top losers on BSE.

    Args:
        limit: Number of top losers to return

    Returns:
        List of dictionaries with stock data

    Note:
        Falls back to empty list if bsedata is not available.
    """
    try:
        from bsedata.bse import BSE
    except ImportError:
        return []

    try:
        bse = BSE()
        losers = bse.topLosers()

        if losers and "data" in losers:
            return losers["data"][:limit]
    except Exception as e:
        pass

    return []


def get_stock_data_bse(
    symbol: str,
    start_date: str | None = None,
    end_date: str | None = None,
) -> pd.DataFrame:
    """Fetch historical stock data from BSE.

    Args:
        symbol: Stock symbol (with or without .BO suffix)
        start_date: Start date (YYYY-MM-DD format)
        end_date: End date (YYYY-MM-DD format)

    Returns:
        DataFrame with OHLCV data indexed by date

    Note:
        bsedata has limited historical data support.
        Falls back to yfinance for historical data.
    """
    # bsedata doesn't have robust historical data API
    # Fallback to yfinance
    from .y_finance import get_YFin_data_online
    return get_YFin_data_online(symbol, start_date, end_date)


def get_index_constituents_bse(index_symbol: str = "^BSESN") -> List[str]:
    """Fetch constituents of a BSE index.

    Args:
        index_symbol: Index symbol (default: ^BSESN for Sensex)

    Returns:
        List of constituent stock symbols

    Note:
        This is a placeholder implementation.
    """
    # Sensex 30 stocks (static list as of 2025)
    sensex_30 = [
        "RELIANCE.BO", "TCS.BO", "HDFCBANK.BO", "INFY.BO", "ICICIBANK.BO",
        "SBIN.BO", "BHARTIARTL.BO", "KOTAKBANK.BO", "ITC.BO", "HINDUNILVR.BO",
        "AXISBANK.BO", "LT.BO", "BAJFINANCE.BO", "HCLTECH.BO", "ASIANPAINT.BO",
        "MARUTI.BO", "SUNPHARMA.BO", "TITAN.BO", "BAJAJFINSV.BO", "DMART.BO",
        "WIPRO.BO", "ULTRACEMCO.BO", "NTPC.BO", "POWERGRID.BO", "JSWSTEEL.BO",
        "TATASTEEL.BO", "ONGC.BO", "COALINDIA.BO", "SBILIFE.BO", "BAJAJ_AUTO.BO",
    ]

    if index_symbol == "^BSESN" or index_symbol == "SENSEX":
        return sensex_30
    return []
