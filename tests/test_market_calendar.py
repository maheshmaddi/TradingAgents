"""Tests for NSE market calendar and IST timezone utilities."""

import pytest
from datetime import date, datetime, time

from tradingagents.dataflows.market_calendar import (
    NSE_OPEN,
    NSE_CLOSE,
    IST,
    NSE_HOLIDAYS_2025,
    NSE_ALL_HOLIDAYS,
    is_nse_trading_day,
    is_nse_open_now,
    next_nse_session,
    to_ist,
    localize_market_now,
)


class TestNSEConstants:
    """Test NSE trading constants."""

    def test_nse_trading_hours(self):
        """Test NSE opening and closing times."""
        assert NSE_OPEN == time(9, 15)
        assert NSE_CLOSE == time(15, 30)

    def test_ist_timezone(self):
        """Test IST timezone is configured."""
        assert IST is not None
        assert str(IST) == "Asia/Kolkata"

    def test_nse_holidays_populated(self):
        """Test NSE holiday lists are populated."""
        assert len(NSE_HOLIDAYS_2025) > 0
        assert len(NSE_ALL_HOLIDAYS) > 0


class TestTradingDayDetection:
    """Test NSE trading day detection."""

    def test_weekends_not_trading_days(self):
        """Test weekends are not trading days."""
        # Saturday (2025-01-25)
        assert not is_nse_trading_day(date(2025, 1, 25))
        # Sunday (2025-01-26)
        assert not is_nse_trading_day(date(2025, 1, 26))

    def test_holidays_not_trading_days(self):
        """Test NSE holidays are not trading days."""
        # Republic Day 2025 (Sunday, Jan 26)
        # Actually Republic Day 2025 is on Sunday, but still a holiday
        assert not is_nse_trading_day(date(2025, 1, 26))

        # Holi 2025 (March 14)
        assert not is_nse_trading_day(date(2025, 3, 14))

    def test_weekdays_are_trading_days(self):
        """Test regular weekdays are trading days (unless holiday)."""
        # Monday 2025-01-27 (not a holiday)
        assert is_nse_trading_day(date(2025, 1, 27))

        # Wednesday 2025-01-29 (not a holiday)
        assert is_nse_trading_day(date(2025, 1, 29))


class TestTradingHours:
    """Test NSE trading hours checks."""

    def test_is_nse_open_now_during_hours(self):
        """Test that market is considered open during trading hours."""
        # During trading hours on a weekday (10:00 AM)
        dt = datetime(2025, 1, 27, 10, 0, tzinfo=IST)
        assert is_nse_open_now(dt) is True

    def test_is_nse_open_now_before_hours(self):
        """Test that market is closed before trading hours."""
        # Before market (8:00 AM)
        dt = datetime(2025, 1, 27, 8, 0, tzinfo=IST)
        assert is_nse_open_now(dt) is False

    def test_is_nse_open_now_after_hours(self):
        """Test that market is closed after trading hours."""
        # After market (16:00)
        dt = datetime(2025, 1, 27, 16, 0, tzinfo=IST)
        assert is_nse_open_now(dt) is False

    def test_is_nse_open_now_on_holiday(self):
        """Test that market is closed on holidays even during hours."""
        # Holi 2025 (March 14) at 10:00 AM
        dt = datetime(2025, 3, 14, 10, 0, tzinfo=IST)
        assert is_nse_open_now(dt) is False

    def test_is_nse_open_now_on_weekend(self):
        """Test that market is closed on weekends even during hours."""
        # Saturday at 10:00 AM
        dt = datetime(2025, 1, 25, 10, 0, tzinfo=IST)
        assert is_nse_open_now(dt) is False


class TestNextSession:
    """Test next trading session calculation."""

    def test_next_nse_session_on_trading_day(self):
        """Test next session on a trading day returns same day."""
        # Monday 2025-01-27
        assert next_nse_session(date(2025, 1, 27)) == date(2025, 1, 27)

    def test_next_nse_session_on_weekend(self):
        """Test next session on weekend returns Monday."""
        # Saturday 2025-01-25
        assert next_nse_session(date(2025, 1, 25)) == date(2025, 1, 27)

    def test_next_nse_session_on_holiday(self):
        """Test next session on holiday returns next trading day."""
        # Holi 2025 (March 14, Friday)
        # Next trading day should be Monday March 17
        assert next_nse_session(date(2025, 3, 14)) == date(2025, 3, 17)


class TestTimezoneConversion:
    """Test IST timezone conversion utilities."""

    def test_to_ist_converts_naive_datetime(self):
        """Test converting naive datetime to IST."""
        # Naive datetime assumed UTC
        dt = datetime(2025, 1, 27, 10, 0)
        ist_dt = to_ist(dt)

        assert ist_dt.tzinfo is not None
        assert str(ist_dt.tzinfo) == "Asia/Kolkata"

    def test_to_ist_converts_aware_datetime(self):
        """Test converting aware datetime to IST."""
        # UTC datetime
        dt = datetime(2025, 1, 27, 10, 0, tzinfo=IST.tzinfo.utcoffset(datetime.now()))
        ist_dt = to_ist(dt)

        assert ist_dt.tzinfo is not None
        assert str(ist_dt.tzinfo) == "Asia/Kolkata"

    def test_localize_market_now_india(self):
        """Test localizing current time for India market."""
        now = localize_market_now("IN")
        assert now.tzinfo is not None
        assert str(now.tzinfo) == "Asia/Kolkata"

    def test_localize_market_now_us(self):
        """Test localizing current time for US market."""
        now = localize_market_now("US")
        assert now.tzinfo is not None
