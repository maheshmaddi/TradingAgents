"""Market detection and configuration resolution for TradingAgents.

This module provides utilities to detect the market from ticker symbols and
resolve the appropriate market configuration based on CLI flags, explicit
configuration, and ticker auto-detection.
"""

from __future__ import annotations

from typing import Literal, Optional


def is_indian_ticker(symbol: str) -> bool:
    """Check if a ticker symbol is for an Indian stock.

    Args:
        symbol: Ticker symbol (e.g., "RELIANCE.NS", "TCS.BO")

    Returns:
        True if the ticker has .NS or .BO suffix

    Examples:
        >>> is_indian_ticker("RELIANCE.NS")
        True
        >>> is_indian_ticker("AAPL")
        False
    """
    return symbol.upper().endswith((".NS", ".BO"))


def detect_market_from_ticker(symbol: str) -> Literal["US", "IN"]:
    """Detect market from ticker symbol based on exchange suffix.

    Args:
        symbol: Ticker symbol (e.g., "AAPL", "RELIANCE.NS", "TCS.BO")

    Returns:
        "IN" for Indian tickers (.NS/.BO suffix), "US" otherwise

    Examples:
        >>> detect_market_from_ticker("AAPL")
        'US'
        >>> detect_market_from_ticker("RELIANCE.NS")
        'IN'
        >>> detect_market_from_ticker("TCS.BO")
        'IN'
    """
    symbol_upper = symbol.upper().strip()
    if symbol_upper.endswith(".NS") or symbol_upper.endswith(".BO"):
        return "IN"
    return "US"


def resolve_market_config(
    cli_flag: Optional[str],
    ticker: str,
    base_config: dict,
) -> dict:
    """Resolve market configuration with precedence: CLI flag > explicit config > ticker auto-detect > default US.

    Args:
        cli_flag: Market flag from CLI (--market flag: "us", "india", "auto", or None)
        ticker: Ticker symbol being analyzed
        base_config: Base configuration dictionary

    Returns:
        Updated configuration dictionary with resolved market settings

    Examples:
        >>> config = {"market": "US", "market_profiles": {...}}
        >>> resolve_market_config(None, "RELIANCE.NS", config)
        {"market": "IN", "currency": "INR", ...}
        >>> resolve_market_config("us", "RELIANCE.NS", config)
        {"market": "US", "currency": "USD", ...}
    """
    config = base_config.copy()

    # Normalize CLI flag
    if cli_flag:
        cli_flag_normalized = cli_flag.strip().lower()
        if cli_flag_normalized in ("us", "usa"):
            explicit_market = "US"
        elif cli_flag_normalized in ("india", "in", "in"):
            explicit_market = "IN"
        elif cli_flag_normalized == "auto":
            explicit_market = None
        else:
            explicit_market = None
    else:
        explicit_market = None

    # Determine market with precedence
    if explicit_market:
        # CLI flag takes highest precedence
        resolved_market = explicit_market
    elif config.get("market") and config["market"] in config.get("market_profiles", {}):
        # Explicit config takes second precedence
        resolved_market = config["market"]
    else:
        # Ticker auto-detect is fallback
        resolved_market = detect_market_from_ticker(ticker)

    # Apply market profile to config
    if resolved_market in config.get("market_profiles", {}):
        profile = config["market_profiles"][resolved_market]
        config["market"] = resolved_market
        config["currency"] = profile["currency"]
        config["currency_symbol"] = profile["currency_symbol"]
        config["timezone"] = profile["timezone"]
        # Keep other profile fields available for agents
        config["exchanges"] = profile.get("exchanges", [])
        config["benchmark"] = profile.get("benchmark")
        config["regulators"] = profile.get("regulators", "")
        config["fiscal_year"] = profile.get("fiscal_year", "")

    return config
