"""NSE (National Stock Exchange of India) data vendor interface.

This module provides a wrapper around nsepython for fetching NSE data,
mirroring the function signatures used by yfinance for consistency.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
import pandas as pd


def _strip_nse_suffix(symbol: str) -> str:
    """Remove .NS suffix from symbol if present.

    Args:
        symbol: Symbol with or without .NS suffix

    Returns:
        Symbol without .NS suffix

    Examples:
        >>> _strip_nse_suffix("RELIANCE.NS")
        'RELIANCE'
        >>> _strip_nse_suffix("TCS")
        'TCS'
    """
    return symbol.upper().replace(".NS", "").strip()


def get_stock_data_nse(
    symbol: str,
    start_date: str | None = None,
    end_date: str | None = None,
) -> pd.DataFrame:
    """Fetch historical stock data from NSE.

    Args:
        symbol: Stock symbol (with or without .NS suffix)
        start_date: Start date (YYYY-MM-DD format)
        end_date: End date (YYYY-MM-DD format)

    Returns:
        DataFrame with OHLCV data indexed by date

    Note:
        This function requires nsepython to be installed.
        Falls back to yfinance if nsepython is not available.
    """
    try:
        from nsepython import equity_history
    except ImportError:
        # Fallback to yfinance if nsepython not installed
        from .y_finance import get_YFin_data_online
        return get_YFin_data_online(symbol, start_date, end_date)

    clean_symbol = _strip_nse_suffix(symbol)

    # Default to last 1 year if no dates provided
    if end_date is None:
        end_date = datetime.now().strftime("%Y-%m-%d")
    if start_date is None:
        start_date = (datetime.now() - timedelta(days=365)).strftime("%Y-%m-%d")

    try:
        data = equity_history(clean_symbol, start_date, end_date)
        if not data.empty:
            # Standardize column names to match yfinance format
            data.columns = [col.replace(" ", "_").lower() for col in data.columns]
            return data
    except Exception as e:
        # If nsepython fails, fall back to yfinance
        from .y_finance import get_YFin_data_online
        return get_YFin_data_online(symbol, start_date, end_date)


def get_quote_nse(symbol: str) -> Dict[str, Any]:
    """Fetch current quote data for an NSE stock.

    Args:
        symbol: Stock symbol (with or without .NS suffix)

    Returns:
        Dictionary with current price data

    Note:
        Falls back to yfinance if nsepython is not available.
    """
    try:
        from nsepython import live_equity_quote
    except ImportError:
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

    clean_symbol = _strip_nse_suffix(symbol)

    try:
        quote = live_equity_quote(clean_symbol)
        return {
            "symbol": symbol,
            "last_price": quote.get("lastPrice", 0),
            "volume": quote.get("totalTradedVolume", 0),
            "high": quote.get("intraDayHighLow", {}).get("high", 0),
            "low": quote.get("intraDayHighLow", {}).get("low", 0),
        }
    except Exception as e:
        # Fallback to yfinance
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


def get_corporate_actions_nse(symbol: str, lookback_days: int = 90) -> List[Dict[str, Any]]:
    """Fetch corporate actions for an NSE stock.

    Args:
        symbol: Stock symbol (with or without .NS suffix)
        lookback_days: Number of days to look back

    Returns:
        List of corporate action dictionaries

    Note:
        This is a placeholder implementation. nsepython has limited
        corporate actions support, so this returns empty data.
    """
    # nsepython doesn't have a robust corporate actions API
    # Return empty list for now
    return []


def get_index_constituents_nse(index_symbol: str = "^NSEI") -> List[str]:
    """Fetch constituents of an NSE index.

    Args:
        index_symbol: Index symbol (default: ^NSEI for Nifty 50)

    Returns:
        List of constituent stock symbols

    Note:
        This returns a STATIC list that may go stale. The Nifty 50
        index is rebalanced quarterly by NSE. Update this list when
        nsepython adds dynamic index constituent support, or refresh
        manually after each quarterly rebalance.
    """
    # Nifty 50 stocks (static list — update quarterly after NSE rebalance)
    nifty_50 = [
        "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "ICICIBANK.NS",
        "SBIN.NS", "BHARTIARTL.NS", "KOTAKBANK.NS", "LICI.NS", "ITC.NS",
        "HINDUNILVR.NS", "AXISBANK.NS", "BAJFINANCE.NS", "LT.NS", "HCLTECH.NS",
        "ASIANPAINT.NS", "MARUTI.NS", "SUNPHARMA.NS", "TITAN.NS", "BAJAJFINSV.NS",
        "DMART.NS", "WIPRO.NS", "ULTRACEMCO.NS", "NTPC.NS", "POWERGRID.NS",
        "HINDALCO.NS", "JSWSTEEL.NS", "TATASTEEL.NS", "ONGC.NS", "COALINDIA.NS",
        "SBILIFE.NS", "GRASIM.NS", "IOC.NS", "BPCL.NS", "SHRIRAMFIN.NS",
        "EICHERMOT.NS", "M&M.NS", "ADANIPORTS.NS", "TATAMOTORS.NS", "CIPLA.NS",
    ]

    if index_symbol == "^NSEI" or index_symbol == "NIFTY50":
        return nifty_50
    return []


def get_fno_lot_size(symbol: str) -> Optional[int]:
    """Fetch futures and options lot size for an NSE stock.

    Args:
        symbol: Stock symbol (with or without .NS suffix)

    Returns:
        Lot size for F&O trading, or None if not available

    Note:
        This is a placeholder implementation.
    """
    # This would require nsepython's F&O data or a static list
    # Return None for now
    return None
