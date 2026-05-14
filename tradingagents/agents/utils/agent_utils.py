from langchain_core.messages import HumanMessage, RemoveMessage

# Import tools from separate utility files
from tradingagents.agents.utils.core_stock_tools import (
    get_stock_data
)
from tradingagents.agents.utils.technical_indicators_tools import (
    get_indicators
)
from tradingagents.agents.utils.fundamental_data_tools import (
    get_fundamentals,
    get_balance_sheet,
    get_cashflow,
    get_income_statement
)
from tradingagents.agents.utils.news_data_tools import (
    get_news,
    get_insider_transactions,
    get_global_news
)


def get_language_instruction() -> str:
    """Return a prompt instruction for the configured output language.

    Returns empty string when English (default), so no extra tokens are used.
    Applied to every agent whose output reaches the saved report —
    analysts, researchers, debaters, research manager, trader, and
    portfolio manager — so a non-English run produces a fully localized
    report rather than a mix of languages.
    """
    from tradingagents.dataflows.config import get_config
    lang = get_config().get("output_language", "English")
    if lang.strip().lower() == "english":
        return ""
    return f" Write your entire response in {lang}."


def build_instrument_context(ticker: str, config: dict | None = None) -> dict:
    """Build structured context about the trading instrument.

    Returns a dictionary with market-specific information including currency,
    timezone, trading hours, regulators, and fiscal year. This context is
    injected into agent prompts for market-aware analysis.

    Args:
        ticker: The ticker symbol to analyze
        config: Optional configuration dict (uses global config if not provided)

    Returns:
        Dictionary with market context information

    Examples:
        >>> build_instrument_context("RELIANCE.NS")
        {
            "ticker": "RELIANCE.NS",
            "market": "IN",
            "currency": "INR",
            "currency_symbol": "₹",
            "timezone": "Asia/Kolkata",
            "exchanges": ["NSE", "BSE"],
            "trading_hours": "9:15 AM - 3:30 PM IST",
            "regulators": "SEBI, RBI",
            "benchmark": "^NSEI",
            "fiscal_year": "Apr–Mar",
        }
    """
    from tradingagents.dataflows.config import get_config
    from tradingagents.markets import detect_market_from_ticker

    if config is None:
        config = get_config()

    # Use config["market"] only when explicitly set (non-None); None means
    # auto-detect from ticker suffix. This lets --market us override
    # auto-detection while keeping the default behaviour intuitive.
    explicit_market = config.get("market")
    if explicit_market and explicit_market in config.get("market_profiles", {}):
        market = explicit_market
    else:
        market = detect_market_from_ticker(ticker)
    market_profile = config.get("market_profiles", {}).get(market, {})

    # Build trading hours string based on market
    if market == "IN":
        trading_hours = "9:15 AM - 3:30 PM IST"
    else:
        trading_hours = "9:30 AM - 4:00 PM ET"

    return {
        "ticker": ticker,
        "market": market,
        "currency": market_profile.get("currency", "USD"),
        "currency_symbol": market_profile.get("currency_symbol", "$"),
        "timezone": market_profile.get("timezone", "America/New_York"),
        "exchanges": market_profile.get("exchanges", []),
        "trading_hours": trading_hours,
        "regulators": market_profile.get("regulators", ""),
        "benchmark": market_profile.get("benchmark", ""),
        "fiscal_year": market_profile.get("fiscal_year", ""),
    }


def format_instrument_context_str(ctx: dict) -> str:
    """Format instrument context dict into a human-readable string for agent prompts.

    Args:
        ctx: Context dictionary from build_instrument_context()

    Returns:
        Formatted string suitable for injecting into LLM prompts
    """
    return (
        f"The instrument to analyze is `{ctx['ticker']}`. "
        f"Use this exact ticker in every tool call, report, and recommendation. "
        f"Market: {ctx['market']}, "
        f"Currency: {ctx['currency_symbol']}, "
        f"Trading Hours: {ctx['trading_hours']}, "
        f"Regulators: {ctx['regulators']}, "
        f"Fiscal Year: {ctx['fiscal_year']}."
    )

def create_msg_delete():
    def delete_messages(state):
        """Clear messages and add placeholder for Anthropic compatibility"""
        messages = state["messages"]

        # Remove all messages
        removal_operations = [RemoveMessage(id=m.id) for m in messages]

        # Add a minimal placeholder message
        placeholder = HumanMessage(content="Continue")

        return {"messages": removal_operations + [placeholder]}

    return delete_messages


        
