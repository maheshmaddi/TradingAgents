"""India market news data vendor.

This module provides news fetching functionality for Indian markets,
scraping from Moneycontrol, Economic Times, and LiveMint RSS feeds.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import List, Dict, Any
import re


def get_india_market_news(
    ticker: str | None = None,
    lookback_days: int = 7,
) -> List[Dict[str, Any]]:
    """Fetch India market news from various sources.

    Args:
        ticker: Optional ticker symbol for company-specific news
        lookback_days: Number of days to look back for news

    Returns:
        List of news article dictionaries with title, url, publication_date, source

    Note:
        This function requires requests and parsel to be installed.
        Returns empty list if dependencies are not available.
    """
    try:
        import requests
        from parsel import Selector
    except ImportError:
        return []

    all_news = []
    cutoff_date = datetime.now() - timedelta(days=lookback_days)

    # Moneycontrol RSS feed
    moneycontrol_url = "https://www.moneycontrol.com/rss/MCtopnews.xml"
    all_news.extend(_fetch_rss_news(moneycontrol_url, "Moneycontrol", cutoff_date, ticker))

    # Economic Times RSS feed
    et_url = "https://economictimes.indiatimes.com/rssfeeds/13358259.cms"
    all_news.extend(_fetch_rss_news(et_url, "Economic Times", cutoff_date, ticker))

    # LiveMint RSS feed
    livemint_url = "https://www.livemint.com/rss/news"
    all_news.extend(_fetch_rss_news(livemint_url, "LiveMint", cutoff_date, ticker))

    # Sort by date (newest first) and filter by cutoff
    all_news.sort(key=lambda x: x.get("publication_date", ""), reverse=True)
    filtered_news = [
        n for n in all_news
        if n.get("publication_date") and datetime.fromisoformat(n["publication_date"]) > cutoff_date
    ]

    return filtered_news[:20]  # Limit to 20 articles


def _fetch_rss_news(
    rss_url: str,
    source_name: str,
    cutoff_date: datetime,
    ticker: str | None = None,
) -> List[Dict[str, Any]]:
    """Fetch and parse news from an RSS feed.

    Args:
        rss_url: URL of the RSS feed
        source_name: Name of the news source
        cutoff_date: Only return articles newer than this date
        ticker: Optional ticker to filter for

    Returns:
        List of news article dictionaries
    """
    try:
        import requests
        from parsel import Selector
    except ImportError:
        return []

    articles = []

    try:
        response = requests.get(rss_url, timeout=10)
        response.raise_for_status()

        selector = Selector(text=response.text)

        # Parse RSS items
        for item in selector.xpath("//item"):
            title = "".join(item.xpath(".//title/text()").getall()).strip()
            link = item.xpath(".//link/text()").get()
            pub_date_str = item.xpath(".//pubDate/text()").get()
            description = "".join(item.xpath(".//description/text()").getall()).strip()

            if not title or not link:
                continue

            # Parse publication date
            pub_date = None
            if pub_date_str:
                try:
                    # Try various date formats
                    for fmt in [
                        "%a, %d %b %Y %H:%M:%S %z",
                        "%a, %d %b %Y %H:%M:%S %Z",
                        "%Y-%m-%dT%H:%M:%S%z",
                        "%Y-%m-%dT%H:%M:%SZ",
                    ]:
                        try:
                            pub_date = datetime.strptime(pub_date_str.strip(), fmt)
                            break
                        except ValueError:
                            continue
                except Exception:
                    pass

            # Convert to ISO format string
            pub_date_iso = pub_date.isoformat() if pub_date else None

            # Filter by ticker if specified
            if ticker:
                clean_ticker = ticker.replace(".NS", "").replace(".BO", "").upper()
                if clean_ticker not in title.upper() and clean_ticker not in (description or "").upper():
                    continue

            articles.append({
                "title": title,
                "url": link.strip(),
                "publication_date": pub_date_iso,
                "source": source_name,
                "description": description,
            })

    except Exception as e:
        # Fail silently on network errors
        pass

    return articles


def get_company_news_india(ticker: str, lookback_days: int = 7) -> List[Dict[str, Any]]:
    """Fetch company-specific news for Indian tickers.

    Args:
        ticker: Ticker symbol (e.g., "RELIANCE.NS")
        lookback_days: Number of days to look back

    Returns:
        List of news article dictionaries
    """
    clean_ticker = ticker.replace(".NS", "").replace(".BO", "").upper()
    news = get_india_market_news(ticker=ticker, lookback_days=lookback_days)

    # Add ticker-specific search URLs
    company_news_urls = [
        f"https://www.moneycontrol.com/company/{clean_ticker}/news",
        f"https://economictimes.indiatimes.com/company/{clean_ticker}",
    ]

    # Try to fetch from company-specific pages (this would need more sophisticated scraping)
    # For now, just return the RSS-filtered results
    return news
