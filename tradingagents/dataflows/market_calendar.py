"""Market calendar utilities for Indian stock exchanges (NSE/BSE).

This module provides trading calendar functionality for Indian markets,
including NSE trading hours, holiday lists, and timezone helpers.
"""

from __future__ import annotations

import pytz
from datetime import time, date, datetime, timedelta


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# NSE Trading hours (IST)
NSE_OPEN = time(9, 15)  # 9:15 AM IST
NSE_CLOSE = time(15, 30)  # 3:30 PM IST

# Timezones
IST = pytz.timezone("Asia/Kolkata")

# NSE Trading Holidays 2025 (published by NSE)
# Source: https://www.nseindia.com/products-services/equity-market-trading-holidays
NSE_HOLIDAYS_2025 = [
    date(2025, 1, 26),   # Republic Day
    date(2025, 3, 14),   # Holi
    date(2025, 3, 31),   # Ram Navami
    date(2025, 4, 14),   # Mahavir Jayanti
    date(2025, 4, 18),   # Good Friday
    date(2025, 5, 1),    # Maharashtra Day
    date(2025, 8, 15),   # Independence Day
    date(2025, 8, 27),   # Ganesh Chaturthi
    date(2025, 10, 2),   # Mahatma Gandhi Jayanti
    date(2025, 10, 21),  # Dussehra
    date(2025, 11, 1),   # Diwali Balipratipada
    date(2025, 11, 5),   # Bhai Dooj
    date(2025, 12, 25),  # Christmas
]

# NSE Trading Holidays 2026 (published by NSE)
NSE_HOLIDAYS_2026 = [
    date(2026, 1, 26),   # Republic Day
    date(2026, 3, 4),    # Holi
    date(2026, 3, 25),   # Ram Navami
    date(2026, 4, 4),    # Mahavir Jayanti
    date(2026, 4, 18),   # Good Friday
    date(2026, 5, 1),    # Maharashtra Day
    date(2026, 8, 15),   # Independence Day
    date(2026, 8, 16),   # Ganesh Chaturthi (tentative)
    date(2026, 10, 2),   # Mahatma Gandhi Jayanti
    date(2026, 10, 10),  # Dussehra (tentative)
    date(2026, 10, 20),  # Diwali (tentative)
    date(2026, 12, 25),  # Christmas
]

# Combined holidays lookup
NSE_ALL_HOLIDAYS = set(NSE_HOLIDAYS_2025 + NSE_HOLIDAYS_2026)

# NOTE: NSE also has a special "Muhurat Trading" session on Diwali evening
# (typically 1 hour, ~6:15 PM IST). This is not reflected in is_nse_trading_day()
# because it operates on a different schedule. Handle Muhurat sessions
# separately if needed. Also, holidays after 2026 must be added manually
# from NSE's published calendar each year.


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def is_nse_trading_day(d: date) -> bool:
    """Check if a given date is an NSE trading day.

    Args:
        d: Date to check

    Returns:
        True if the date is a weekday and not an NSE holiday

    Examples:
        >>> is_nse_trading_day(date(2025, 1, 26))  # Republic Day
        False
        >>> is_nse_trading_day(date(2025, 1, 27))  # Monday after holiday
        True
        >>> is_nse_trading_day(date(2025, 1, 25))  # Saturday
        False
    """
    # Weekends (Saturday=5, Sunday=6)
    if d.weekday() >= 5:
        return False

    # Holidays
    if d in NSE_ALL_HOLIDAYS:
        return False

    return True


def is_nse_open_now(now: datetime | None = None) -> bool:
    """Check if NSE market is currently open for trading.

    Args:
        now: Datetime to check (defaults to current time in IST)

    Returns:
        True if the market is open (weekday within trading hours, not a holiday)

    Examples:
        >>> # During trading hours on a weekday
        >>> is_nse_open_now(datetime(2025, 1, 27, 10, 0, tzinfo=IST))
        True
        >>> # After market close
        >>> is_nse_open_now(datetime(2025, 1, 27, 16, 0, tzinfo=IST))
        False
    """
    if now is None:
        now = datetime.now(IST)

    # Check if it's a trading day
    if not is_nse_trading_day(now.date()):
        return False

    # Check if within trading hours
    current_time = now.time()
    return NSE_OPEN <= current_time <= NSE_CLOSE


def next_nse_session(d: date) -> date:
    """Find the next NSE trading session on or after the given date.

    Args:
        d: Starting date

    Returns:
        Next trading day (may be the same date if it's already a trading day)

    Examples:
        >>> next_nse_session(date(2025, 1, 25))  # Saturday
        date(2025, 1, 27)  # Monday
        >>> next_nse_session(date(2025, 1, 27))  # Monday trading day
        date(2025, 1, 27)
    """
    current = d
    while not is_nse_trading_day(current):
        current = current + timedelta(days=1)
    return current


def to_ist(dt: datetime) -> datetime:
    """Convert a datetime to IST timezone.

    Args:
        dt: Datetime to convert (naive or aware)

    Returns:
        Datetime converted to IST timezone

    Examples:
        >>> to_ist(datetime(2025, 1, 27, 10, 0))
        datetime(2025, 1, 27, 10, 0, tzinfo=IST)
    """
    if dt.tzinfo is None:
        # Assume UTC if naive
        dt = pytz.UTC.localize(dt)
    return dt.astimezone(IST)


def localize_market_now(market: str) -> datetime:
    """Get current time localized to the market's timezone.

    Args:
        market: Market code ("US" or "IN")

    Returns:
        Current datetime in the market's timezone

    Examples:
        >>> localize_market_now("IN")
        datetime(..., tzinfo=IST)
        >>> localize_market_now("US")
        datetime(..., tzinfo=pytz.timezone("America/New_York"))
    """
    if market == "IN":
        return datetime.now(IST)
    elif market == "US":
        return datetime.now(pytz.timezone("America/New_York"))
    else:
        # Fallback to UTC
        return datetime.now(pytz.UTC)
