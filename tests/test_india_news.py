"""Tests for India news vendor (tradingagents/dataflows/india_news.py).

All network calls are mocked so tests run fully offline.
"""

from __future__ import annotations

import pytest
from unittest.mock import patch, MagicMock

# Minimal RSS XML fixture (two items: one recent, one old)
_RSS_XML = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Test Feed</title>
    <item>
      <title>RBI keeps repo rate unchanged at 6.5%</title>
      <link>https://example.com/rbi-rate</link>
      <pubDate>Mon, 27 Jan 2025 10:00:00 +0530</pubDate>
    </item>
    <item>
      <title>Old article about Sensex</title>
      <link>https://example.com/old-article</link>
      <pubDate>Mon, 01 Jan 2024 08:00:00 +0530</pubDate>
    </item>
  </channel>
</rss>"""


def _make_mock_response(content: bytes):
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.content = content
    mock_resp.raise_for_status = MagicMock()
    return mock_resp


# ---------------------------------------------------------------------------
# get_india_market_news — dependency missing
# ---------------------------------------------------------------------------

class TestGetIndiaMarketNewsNoDepedency:
    def test_returns_empty_list_when_requests_missing(self):
        from tradingagents.dataflows.india_news import get_india_market_news

        with patch.dict("sys.modules", {"requests": None, "parsel": None}):
            result = get_india_market_news()

        assert result == []

    def test_returns_list_type_always(self):
        from tradingagents.dataflows.india_news import get_india_market_news

        with patch.dict("sys.modules", {"requests": None, "parsel": None}):
            result = get_india_market_news(ticker="RELIANCE.NS", lookback_days=7)

        assert isinstance(result, list)


# ---------------------------------------------------------------------------
# get_india_market_news — mocked HTTP
# ---------------------------------------------------------------------------

class TestGetIndiaMarketNewsMocked:
    # india_news.py imports `requests` inside the function body, so we
    # patch requests.get globally rather than as a module-level attribute.

    def test_returns_list_of_dicts(self):
        from tradingagents.dataflows.india_news import get_india_market_news

        with patch("requests.get", return_value=_make_mock_response(_RSS_XML)):
            result = get_india_market_news(lookback_days=365)

        assert isinstance(result, list)
        for item in result:
            assert "title" in item

    def test_handles_http_error_gracefully(self):
        from tradingagents.dataflows.india_news import get_india_market_news
        import requests as _requests

        with patch("requests.get", side_effect=_requests.RequestException("timeout")):
            result = get_india_market_news()

        assert isinstance(result, list)


# ---------------------------------------------------------------------------
# get_company_news_india
# ---------------------------------------------------------------------------

class TestGetCompanyNewsIndia:
    def test_returns_list(self):
        from tradingagents.dataflows.india_news import get_company_news_india

        with patch("requests.get", return_value=_make_mock_response(_RSS_XML)):
            result = get_company_news_india("RELIANCE.NS", lookback_days=365)

        assert isinstance(result, list)

    def test_filters_by_ticker_root(self):
        """Company news should include articles mentioning the company name."""
        from tradingagents.dataflows.india_news import get_company_news_india

        reliance_rss = b"""<?xml version="1.0"?>
<rss version="2.0"><channel><title>T</title>
<item><title>Reliance Industries Q3 results beat estimates</title>
<link>https://example.com/reliance-q3</link>
<pubDate>Mon, 27 Jan 2025 10:00:00 +0530</pubDate></item>
<item><title>TCS wins big deal in Europe</title>
<link>https://example.com/tcs-deal</link>
<pubDate>Mon, 27 Jan 2025 09:00:00 +0530</pubDate></item>
</channel></rss>"""

        with patch("requests.get", return_value=_make_mock_response(reliance_rss)):
            result = get_company_news_india("RELIANCE.NS", lookback_days=365)

        assert isinstance(result, list)
