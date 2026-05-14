# Plan: Complete Indian Trading Market Support for TradingAgents

## Context

TradingAgents is currently US-centric by default. While .NS/.BO tickers technically flow through yfinance and a benchmark map already maps them to ^NSEI/^BSESN, there is no first-class Indian market support:

- No IST timezone or NSE/BSE trading-calendar awareness
- No INR currency context in agent prompts or schemas
- No NSE/BSE-native data vendor — only yfinance pass-through
- No India-focused news, social, or global-macro queries
- No CLI flag, no broker integration, no live/paper execution layer

The user wants the maximum scope: NSE/BSE data + IST/calendar + INR-aware agents + an explicit --market india CLI flag + live broker integration (Zerodha Kite, Upstox) with paper-trading default for safety. This plan lays out an incremental, shippable path to get there.

---

## Phase 1 — Config, Market Detection, Currency, Timezone

Files
- tradingagents/default_config.py — add market: "US", currency: "USD", timezone: "America/New_York", plus market_profiles dict pre-populated for IN → {currency: "INR", currency_symbol: "₹", timezone: "Asia/Kolkata", exchanges: ["NSE","BSE"], benchmark: "^NSEI", regulators: "SEBI, RBI", fiscal_year: "Apr–Mar"}. Extend _ENV_OVERRIDES with TRADINGAGENTS_MARKET, TRADINGAGENTS_CURRENCY, TRADINGAGENTS_TIMEZONE, TRADINGAGENTS_ALLOW_LIVE_TRADING.
- New tradingagents/markets.py:
 - detect_market_from_ticker(symbol: str) -> Literal["US","IN"] — .NS/.BO → IN
 - resolve_market_config(cli_flag, ticker, base_config) -> dict — precedence: CLI flag > explicit config > ticker auto-detect > default US
 - MARKET_PROFILES constant
- tradingagents/dataflows/config.py — propagate the resolved market into the dataflow config layer.

## Phase 2 — IST + NSE Trading Calendar

New tradingagents/dataflows/market_calendar.py:
- Constants: NSE_OPEN=time(9,15), NSE_CLOSE=time(15,30), IST=pytz.timezone("Asia/Kolkata") (pytz is already in pyproject.toml).
- NSE_HOLIDAYS_2025, NSE_HOLIDAYS_2026 (hardcoded from NSE published list).
- Helpers: is_nse_trading_day(d), is_nse_open_now(now=None), next_nse_session(d), to_ist(dt), localize_market_now(market).

## Phase 3 — Indian Data Vendors

New files
- tradingagents/dataflows/nse.py — wraps nsepython; mirrors yfinance function signatures (get_stock_data_nse, get_quote_nse, get_corporate_actions_nse, get_index_constituents_nse, get_fno_lot_size). Strips .NS suffix internally.
- tradingagents/dataflows/bse.py — wraps bsedata.bse.BSE for .BO symbols (get_quote_bse, get_top_gainers_bse, get_top_losers_bse).
- tradingagents/dataflows/india_news.py — Moneycontrol / Economic Times / LiveMint RSS via requests+parsel: get_india_market_news(ticker, lookback_days).

Modify tradingagents/dataflows/interface.py:
- Extend VENDOR_METHODS (lines ~69–110) to register "nse" and "bse" for market_data, quote, fundamentals, news.
- Make get_vendor(category, method) market-aware (prefers NSE/BSE when config["market"] == "IN").
- route_to_vendor(...) dispatches via detect_market_from_ticker on the ticker arg, with yfinance fallback when nsepython fails.

## Phase 4 — yfinance Enhancements for .NS/.BO

- tradingagents/dataflows/y_finance.py lines 31–32: convert to IST instead of stripping when ticker is Indian. Add _is_indian_ticker(symbol) helper.
- tradingagents/dataflows/yfinance_news.py: append India-specific query terms (root symbol + "NSE"/"BSE"/"Nifty") for Indian tickers.

## Phase 5 — Alpha Vantage India

- New helper _to_alpha_vantage_symbol(ticker) in tradingagents/dataflows/alpha_vantage_common.py: map .NS → :NSE, .BO → :BSE (AV premium symbol convention).
- Update alpha_vantage_stock.py and alpha_vantage_fundamentals.py to call it. AV news skipped for IN tickers (falls back to india_news.py).

## Phase 6 — Agent Prompt Context Injection

- tradingagents/agents/utils/agent_utils.py — extend build_instrument_context(ticker, config) (lines 39–45) to return a structured dict including market, currency, currency_symbol, timezone, trading_hours, regulators, benchmark, fiscal_year.
- Update analyst prompt templates in tradingagents/agents/analysts/ (market_analyst.py, news_analyst.py, fundamentals_analyst.py, social_media_analyst.py) to interpolate {currency_symbol}, {market_name}, {regulators} instead of implicit USD/SEC framing.

## Phase 7 — Schemas

- tradingagents/agents/schemas.py: add currency: Literal["USD","INR",...] = "USD" to TraderProposal and PortfolioDecision; optional exchange: str | None on PortfolioDecision.

## Phase 8 — Social / Reddit

- tradingagents/dataflows/reddit.py: replace DEFAULT_SUBREDDITS with SUBREDDITS_BY_MARKET = {"US": [...existing...], "IN": ["IndianStockMarket","IndiaInvestments","DalalStreetTalks","StockMarketIndia","NSEbets"]}; select set from config["market"].

## Phase 9 — India Global News Queries

- default_config.py: add india_news_queries = ["RBI monetary policy","SEBI regulation","Nifty 50","Sensex","Union Budget","GST council","FII DII flows","INR USD exchange rate","Reliance Industries","TCS Infosys earnings"].
- interface.get_global_news picks the query set based on config["market"].

## Phase 10 — CLI

- cli/main.py: add Typer option --market [us|india|auto] (default auto) and --live-trading/--paper (default --paper); pipe through resolve_market_config.
- cli/utils.py line 15 TICKER_INPUT_EXAMPLES: add RELIANCE.NS, INFY.NS, TCS.NS, HDFCBANK.NS, TCS.BO.
- normalize_ticker_symbol (line 45): preserve .NS/.BO suffix while uppercasing the root.
- cli/models.py: show market + currency in run header.

## Phase 11 — Broker Integration Package

New package tradingagents/brokers/:
- base.py — BrokerClient(ABC): authenticate, get_positions, get_holdings, get_funds, get_quote, place_order(OrderIntent), cancel_order, order_history. Dataclasses OrderIntent(symbol, exchange, side, qty, order_type, price, product, validity) and OrderResult.
- zerodha.py — ZerodhaKiteBroker(BrokerClient) via kiteconnect.KiteConnect. Env: KITE_API_KEY, KITE_API_SECRET, KITE_ACCESS_TOKEN.
- upstox.py — UpstoxBroker(BrokerClient) via upstox-python-sdk. Env: UPSTOX_API_KEY, UPSTOX_API_SECRET, UPSTOX_ACCESS_TOKEN.
- paper.py — PaperBroker(BrokerClient) writes a JSON/SQLite ledger; never hits a real exchange.
- factory.py — get_broker(name, config) -> BrokerClient.
- safety.py — LiveTradingGuard: live brokers refuse to construct unless both config["allow_live_trading"] is True and env TRADINGAGENTS_CONFIRM_LIVE=YES. Every place_order logs the full OrderIntent (INFO) before submission. When guard fails, returns a simulated OrderResult.

## Phase 12 — Wire Brokers into the Graph

- tradingagents/graph/trading_graph.py: add an optional executor node downstream of the trader / risk manager. When config["execute_orders"] is true, translate PortfolioDecision → OrderIntent and route through get_broker(...). Replace USD-hardcoded comments in get_trading_price_range() with the resolved currency.
- New helper _build_order_intent(decision, market_config) -> OrderIntent.

## Phase 13 — Dependencies

- pyproject.toml + requirements.txt: add optional extras:
 - [india]: nsepython, bsedata, nsetools
 - [broker]: kiteconnect, upstox-python-sdk
- Document pip install tradingagents[india,broker]. Core install stays minimal.

## Phase 14 — Documentation

- README.md: new "Indian Market Support" section — install extras, --market india, broker env vars, paper vs live, NSE hours, sample command tradingagents --market india --ticker RELIANCE.NS.
- Inline safety warnings + holiday-calendar refresh procedure.

## Phase 15 — Tests

Under tests/:
- test_market_detection.py — .NS/.BO autodetect + CLI precedence + market_profiles validation
- test_market_calendar.py — weekend/holiday/pre-open/mid-session/post-close + IST conversion
- test_nse_dataflow.py — mocked nsepython vendor, verify .NS stripping, yfinance fallback
- test_bse_dataflow.py — mocked BSE vendor, verify .BO handling
- test_india_news.py — RSS fixture for Moneycontrol/ET/LiveMint
- test_agent_instrument_context_india.py — INR/IST tokens injected into agent prompts
- test_brokers_paper.py — PaperBroker ledger round-trip
- test_brokers_zerodha_mocked.py — mocked ZerodhaKiteBroker
- test_brokers_upstox_mocked.py — mocked UpstoxBroker
- test_live_trading_guard.py — LiveTradingGuard blocks without env, factory selection
- test_cli_india_flag.py — Typer CliRunner with --market india --paper
- Extend test_ticker_symbol_handling.py with .NS/.BO cases
- test_schemas.py — currency + exchange fields on TraderProposal/PortfolioDecision

## Critical Files to Modify

- tradingagents/default_config.py
- tradingagents/dataflows/interface.py
- tradingagents/dataflows/y_finance.py
- tradingagents/dataflows/yfinance_news.py
- tradingagents/dataflows/reddit.py
- tradingagents/dataflows/alpha_vantage_*.py
- tradingagents/agents/utils/agent_utils.py
- tradingagents/agents/analysts/*.py
- tradingagents/agents/schemas.py
- tradingagents/graph/trading_graph.py
- cli/main.py, cli/utils.py, cli/models.py
- pyproject.toml, requirements.txt, README.md

## Critical Files to Create

- tradingagents/markets.py
- tradingagents/dataflows/market_calendar.py
- tradingagents/dataflows/nse.py
- tradingagents/dataflows/bse.py
- tradingagents/dataflows/india_news.py
- tradingagents/brokers/{__init__,base,zerodha,upstox,paper,factory,safety}.py

## Reused Existing Code

- default_config.py _ENV_OVERRIDES + _coerce pattern → reuse for new env vars
- default_config.py benchmark_map (.NS → ^NSEI, .BO → ^BSESN) → already correct
- dataflows/interface.py VENDOR_METHODS + get_vendor/route_to_vendor → extend, don't replace
- agents/utils/agent_utils.py build_instrument_context → extend the existing function
- cli/utils.py normalize_ticker_symbol → extend; don't fork
- pytz is already a dependency (pyproject.toml)

## Suggested Execution Order (Incremental Ship)

1. Phase 1 + 2 (config, market detect, calendar) — additive, default stays market=US.
2. Phase 3 + 4 + 5 (data vendors) — feature-flagged; yfinance remains fallback.
3. Phase 6 + 7 + 8 + 9 (agents, schemas, social, news) — prompts go India-aware.
4. Phase 10 + 13 + 14 (CLI flag, deps, docs) — ship read-only Indian analysis release.
5. Phase 11 + 12 (brokers + executor) — gated by PaperBroker default + LiveTradingGuard; ship as separate release.
6. Phase 15 — tests added alongside each phase, not batched.

## Safety Posture (Live Trading)

- Default broker = PaperBroker. Never touches an exchange.
- Live brokers (ZerodhaKiteBroker, UpstoxBroker) refuse to construct unless both config["allow_live_trading"] is True and env TRADINGAGENTS_CONFIRM_LIVE=YES are set.
- Every place_order logs the full OrderIntent at INFO before submission.
- CLI --paper is the default; switching to --live-trading is an explicit opt-in.

## Verification

After each shipped phase:
- pytest tests/ -k <phase_keyword> — phase-specific tests pass
- pytest tests/ — full suite still green
- Manual smoke: tradingagents --market india --ticker RELIANCE.NS --paper runs end-to-end
- Manual: tradingagents --market us --ticker SPY still works (no regression)
- Confirm PaperBroker ledger records the simulated order; live brokers refuse to execute without the dual opt-in
