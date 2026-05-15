<p align="center">
  <img src="assets/TauricResearch.png" style="width: 60%; height: auto;">
</p>

<div align="center" style="line-height: 1;">
  <a href="https://arxiv.org/abs/2412.20138" target="_blank"><img alt="arXiv" src="https://img.shields.io/badge/arXiv-2412.20138-B31B1B?logo=arxiv"/></a>
  <a href="https://discord.com/invite/hk9PGKShPK" target="_blank"><img alt="Discord" src="https://img.shields.io/badge/Discord-TradingResearch-7289da?logo=discord&logoColor=white&color=7289da"/></a>
  <a href="./assets/wechat.png" target="_blank"><img alt="WeChat" src="https://img.shields.io/badge/WeChat-TauricResearch-brightgreen?logo=wechat&logoColor=white"/></a>
  <a href="https://x.com/TauricResearch" target="_blank"><img alt="X Follow" src="https://img.shields.io/badge/X-TauricResearch-white?logo=x&logoColor=white"/></a>
  <br>
  <a href="https://github.com/TauricResearch/" target="_blank"><img alt="Community" src="https://img.shields.io/badge/Join_GitHub_Community-TauricResearch-14C290?logo=discourse"/></a>
</div>

<div align="center">
  <!-- Keep these links. Translations will automatically update with the README. -->
  <a href="https://www.readme-i18n.com/TauricResearch/TradingAgents?lang=de">Deutsch</a> | 
  <a href="https://www.readme-i18n.com/TauricResearch/TradingAgents?lang=es">Español</a> | 
  <a href="https://www.readme-i18n.com/TauricResearch/TradingAgents?lang=fr">français</a> | 
  <a href="https://www.readme-i18n.com/TauricResearch/TradingAgents?lang=ja">日本語</a> | 
  <a href="https://www.readme-i18n.com/TauricResearch/TradingAgents?lang=ko">한국어</a> | 
  <a href="https://www.readme-i18n.com/TauricResearch/TradingAgents?lang=pt">Português</a> | 
  <a href="https://www.readme-i18n.com/TauricResearch/TradingAgents?lang=ru">Русский</a> | 
  <a href="https://www.readme-i18n.com/TauricResearch/TradingAgents?lang=zh">中文</a>
</div>

---

# TradingAgents: Multi-Agents LLM Financial Trading Framework

## News

- [2026-05] **TradingAgents v0.2.5** released with Indian market support (NSE/BSE), Zerodha/Upstox broker integration, IST timezone & NSE trading calendar, INR-aware agents, grounded Sentiment Analyst, MiniMax provider, GPT-5.5 model coverage, and `TRADINGAGENTS_*` env-var configurability. See [CHANGELOG.md](CHANGELOG.md) for the full list.
- [2026-04] **TradingAgents v0.2.4** released with structured-output agents, LangGraph checkpoint resume, persistent decision log, DeepSeek/Qwen/GLM/Azure provider support, and Docker.
- [2026-03] **TradingAgents v0.2.3** released with multi-language support, GPT-5.4 family models, unified model catalog, and backtesting date fidelity.
- [2026-02] **TradingAgents v0.2.0** released with multi-provider LLM support (GPT-5.x, Gemini 3.x, Claude 4.x, Grok 4.x) and improved system architecture.
- [2026-01] **Trading-R1** [Technical Report](https://arxiv.org/abs/2509.11420) released.

<div align="center">
<a href="https://www.star-history.com/#TauricResearch/TradingAgents&Date">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=TauricResearch/TradingAgents&type=Date&theme=dark" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=TauricResearch/TradingAgents&type=Date" />
   <img alt="TradingAgents Star History" src="https://api.star-history.com/svg?repos=TauricResearch/TradingAgents&type=Date" style="width: 80%; height: auto;" />
 </picture>
</a>
</div>

> 🎉 **TradingAgents** is fully open-source. Looking forward to building impactful projects with you!

<div align="center">

🚀 [Framework Overview](#framework-overview) | ⚡ [Quick Start](#quick-start) | 🇮🇳 [Indian Market](#indian-market-support) | 📦 [Python API](#python-api) | ⚙️ [Configuration](#configuration-reference) | 🤝 [Contributing](#contributing) | 📄 [Citation](#citation)

</div>

---

## Framework Overview

TradingAgents mirrors the dynamics of a real-world trading firm. Specialized LLM-powered agents — fundamental analysts, sentiment experts, technical analysts, a trader, and a risk management team — collaborate to evaluate market conditions and make trading decisions through structured debate.

<p align="center">
  <img src="assets/schema.png" style="width: 100%; height: auto;">
</p>

> TradingAgents is designed for **research purposes**. Trading performance may vary based on LLM choice, market conditions, and other factors. [It is not intended as financial, investment, or trading advice.](https://tauric.ai/disclaimer/)

### Analyst Team

| Analyst | Role |
|---------|------|
| **Fundamentals Analyst** | Evaluates company financials, earnings, balance sheets, and intrinsic value |
| **Sentiment Analyst** | Aggregates Yahoo News, StockTwits, and Reddit chatter into a short-term sentiment read |
| **News Analyst** | Monitors global news and macroeconomic indicators for market impact |
| **Technical Analyst** | Detects trading patterns using MACD, RSI, Bollinger Bands, and other indicators |

### Research & Decision Pipeline

1. **Researcher Team** — Bull and Bear researchers critically assess analyst reports through structured debate
2. **Trader Agent** — Synthesizes research into a concrete transaction proposal (Buy / Hold / Sell)
3. **Risk Management** — Three risk analysts (Aggressive / Neutral / Conservative) evaluate portfolio risk
4. **Portfolio Manager** — Final approval/rejection; if approved, routes to execution

---

## Quick Start

### Step 1 — Clone the Repository

```bash
git clone https://github.com/TauricResearch/TradingAgents.git
cd TradingAgents
```

### Step 2 — Create a Virtual Environment

Using **conda** (recommended):
```bash
conda create -n tradingagents python=3.13
conda activate tradingagents
```

Using **venv**:
```bash
python -m venv .venv
source .venv/bin/activate        # Linux / macOS
.venv\Scripts\activate           # Windows
```

### Step 3 — Install Dependencies

**Standard install (US markets):**
```bash
pip install .
```

**With Indian market support (NSE/BSE data vendors):**
```bash
pip install ".[india]"
```

**With Indian market + live broker integration (Zerodha Kite, Upstox):**
```bash
pip install ".[india,broker]"
```

**Everything at once:**
```bash
pip install ".[all]"
```

### Step 4 — Set Your API Keys

TradingAgents supports multiple LLM providers. Set the key for your chosen provider:

```bash
# Pick ONE of these LLM providers:
export OPENAI_API_KEY=sk-...           # OpenAI (GPT-5.x, GPT-4o, o-series)
export GOOGLE_API_KEY=AIza...          # Google (Gemini 3.x)
export ANTHROPIC_API_KEY=sk-ant-...    # Anthropic (Claude 4.x)
export XAI_API_KEY=xai-...             # xAI (Grok 4.x)
export DEEPSEEK_API_KEY=sk-...         # DeepSeek
export DASHSCOPE_API_KEY=sk-...        # Qwen International
export DASHSCOPE_CN_API_KEY=sk-...     # Qwen China
export ZHIPU_API_KEY=...               # GLM International
export ZHIPU_CN_API_KEY=...            # GLM China
export MINIMAX_API_KEY=...             # MiniMax Global
export MINIMAX_CN_API_KEY=...          # MiniMax China
export OPENROUTER_API_KEY=sk-or-...    # OpenRouter (access 100+ models)

# Optional: market data
export ALPHA_VANTAGE_API_KEY=...       # Alpha Vantage (enhanced fundamentals)
```

**Tip:** Copy `.env.example` to `.env` and fill in your keys. The CLI reads `.env` automatically:
```bash
cp .env.example .env
# Edit .env with your keys
```

For **local models** (no API key needed), install [Ollama](https://ollama.com) and pull a model:
```bash
ollama pull llama3.2
# Then select "Ollama" as your provider in the CLI
```

For **enterprise providers** (Azure OpenAI, AWS Bedrock):
```bash
cp .env.enterprise.example .env.enterprise
# Fill in your enterprise credentials
```

### Step 5 — Run the CLI

```bash
tradingagents
```

Or run directly from source:
```bash
python -m cli.main
```

The CLI will walk you through the following steps interactively:

---

#### CLI Step 1: Enter the Ticker Symbol

Type the ticker you want to analyze. Exchange suffixes are supported:

| Market | Example Tickers |
|--------|----------------|
| US (NYSE/NASDAQ) | `AAPL`, `NVDA`, `SPY`, `MSFT` |
| India NSE | `RELIANCE.NS`, `TCS.NS`, `INFY.NS`, `HDFCBANK.NS` |
| India BSE | `TCS.BO`, `WIPRO.BO`, `SBIN.BO` |
| Canada TSX | `CNC.TO`, `SHOP.TO` |
| Japan TSE | `7203.T`, `6758.T` |
| Hong Kong | `0700.HK`, `9988.HK` |
| UK LSE | `BP.L`, `HSBA.L` |
| Australia ASX | `CBA.AX`, `BHP.AX` |

#### CLI Step 2: Analysis Date

Enter the date to analyze in `YYYY-MM-DD` format (defaults to today).

#### CLI Step 3: Output Language

Select the language for analyst reports and the final decision. Supported: English, Chinese, Japanese, Korean, Spanish, French, German, and more.

#### CLI Step 4: Select Analysts

Choose one or more analyst agents using the checkbox menu:

- `Market Analyst` — Technical indicators and price patterns
- `Sentiment Analyst` — News, StockTwits, Reddit sentiment
- `News Analyst` — Global macro and company-specific news
- `Fundamentals Analyst` — Financials, earnings, balance sheet

> Press `Space` to toggle, `a` for all, `Enter` to confirm.

#### CLI Step 5: Research Depth

| Depth | Debate Rounds | Use Case |
|-------|--------------|----------|
| **Shallow** | 1 | Quick check, low token cost |
| **Medium** | 3 | Balanced — good for most runs |
| **Deep** | 5 | Comprehensive research, highest quality |

#### CLI Step 6: LLM Provider and Model

Select your provider, then choose a specific model. For providers with reasoning modes (OpenAI o-series, Claude, Gemini), you'll be asked for effort/thinking level.

After confirming, the analysis runs and results appear live as each agent completes its report.

---

### Step 6 — View Results

Results are saved automatically to `~/.tradingagents/logs/<DATE>/<TICKER>/`:

```
~/.tradingagents/logs/2026-05-14/RELIANCE.NS/
├── report.md                 # Full combined report
├── analysts/
│   ├── market.md             # Market Analyst report
│   ├── sentiment.md          # Sentiment Analyst report
│   ├── news.md               # News Analyst report
│   └── fundamentals.md       # Fundamentals Analyst report
├── investment_plan.md        # Research Manager's plan
├── trader_plan.md            # Trader's transaction proposal
└── final_decision.md         # Portfolio Manager's decision
```

---

### Docker (Alternative)

Run without installing anything locally:

```bash
cp .env.example .env        # add your API keys to .env
docker compose run --rm tradingagents
```

For local models with Ollama:
```bash
docker compose --profile ollama run --rm tradingagents-ollama
```

---

## Indian Market Support

TradingAgents has first-class support for Indian stock markets (NSE and BSE).

### Install Indian Market Extras

```bash
pip install "tradingagents[india]"      # NSE/BSE data vendors
pip install "tradingagents[broker]"     # Live broker integration
pip install "tradingagents[india,broker]"  # Both
```

### Analyze Indian Stocks

**Auto-detect from ticker suffix (recommended):**
```bash
tradingagents
# Enter: RELIANCE.NS  or  TCS.BO
# Market is auto-detected from the suffix
```

**Explicit market flag:**
```bash
tradingagents --market india
# Then enter any Indian ticker in the CLI
```

**Non-interactive (Python API):**
```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG
from tradingagents.markets import resolve_market_config

config = resolve_market_config(
    cli_flag="india",
    ticker="RELIANCE.NS",
    base_config=DEFAULT_CONFIG.copy(),
)

ta = TradingAgentsGraph(debug=True, config=config)
_, decision = ta.propagate("RELIANCE.NS", "2026-01-27")
print(decision)
```

### What's Included

| Feature | Details |
|---------|---------|
| **Market auto-detection** | `.NS` → NSE, `.BO` → BSE, detected from ticker suffix |
| **IST timezone** | All timestamps in Asia/Kolkata (UTC+5:30) |
| **NSE trading calendar** | Hours 9:15 AM–3:30 PM IST; public holidays for 2025–2026 included |
| **INR currency** | Agent prompts use ₹ symbol and INR-denominated prices |
| **NSE data vendor** | `nsepython` for equity history, quotes, F&O lot sizes, index constituents |
| **BSE data vendor** | `bsedata` for quotes, top gainers/losers |
| **yfinance fallback** | All NSE/BSE functions fall back to yfinance if the native library is unavailable |
| **India news** | Moneycontrol, Economic Times, LiveMint RSS feeds |
| **India Reddit** | r/IndianStockMarket, r/IndiaInvestments, r/DalalStreetTalks, r/NSEbets |
| **Macro queries** | RBI policy, SEBI regulation, Nifty 50, Sensex, Union Budget, FII/DII flows, INR/USD |
| **Benchmarks** | `.NS` → ^NSEI (Nifty 50), `.BO` → ^BSESN (Sensex) for alpha calculation |
| **Broker integration** | Zerodha Kite Connect and Upstox (paper trading by default) |

### Supported Indian Tickers (Examples)

```
RELIANCE.NS    HDFCBANK.NS    TCS.NS      INFY.NS
WIPRO.NS       ICICIBANK.NS   SBIN.NS     LT.NS
BAJFINANCE.NS  TATAMOTORS.NS  ADANIENT.NS MARUTI.NS
TCS.BO         WIPRO.BO       SBIN.BO     INFY.BO
```

### NSE Trading Calendar

The `market_calendar` module provides calendar-aware utilities:

```python
from tradingagents.dataflows.market_calendar import (
    is_nse_trading_day,
    is_nse_open_now,
    next_nse_session,
    to_ist,
    localize_market_now,
)
from datetime import date

# Check if today is a trading day
print(is_nse_trading_day(date.today()))

# Check if NSE is currently open
print(is_nse_open_now())

# Find the next trading session
print(next_nse_session(date(2025, 1, 26)))  # Republic Day → Jan 27

# Get current IST time
now_ist = localize_market_now("IN")
print(now_ist)
```

### Broker Integration (Paper Trading by Default)

TradingAgents ships with three broker backends:

| Broker | Description |
|--------|-------------|
| `PaperBroker` | **Default.** Simulates orders in a local JSON ledger. Never touches a real exchange. |
| `ZerodhaKiteBroker` | Live orders via Zerodha Kite Connect API |
| `UpstoxBroker` | Live orders via Upstox API |

**Paper trading (safe, default):**
```bash
tradingagents --market india --paper-trading
```

**Live trading setup:**

> ⚠️ **DANGER: Real money.** Live trading executes real orders on exchanges. Default is always paper trading. Two separate opt-ins are required.

```bash
# 1. Set broker credentials
export KITE_API_KEY=your_api_key
export KITE_API_SECRET=your_api_secret
export KITE_ACCESS_TOKEN=your_access_token   # Refreshed daily

# OR for Upstox:
export UPSTOX_API_KEY=your_api_key
export UPSTOX_API_SECRET=your_api_secret
export UPSTOX_ACCESS_TOKEN=your_access_token

# 2. Enable live trading (BOTH flags required)
export TRADINGAGENTS_ALLOW_LIVE_TRADING=True
export TRADINGAGENTS_CONFIRM_LIVE=YES

# 3. Run with live trading flag
tradingagents --market india --live-trading
```

If either `TRADINGAGENTS_ALLOW_LIVE_TRADING` or `TRADINGAGENTS_CONFIRM_LIVE` is missing, the system falls back to `PaperBroker` automatically. Every order intent is logged at INFO level before submission.

**Using brokers in Python:**
```python
from tradingagents.brokers.factory import get_broker
from tradingagents.brokers.base import OrderIntent, OrderSide, OrderType, ProductType

# Paper broker (default, safe)
broker = get_broker("paper", config={"initial_cash": 100000.0})
broker.authenticate()

intent = OrderIntent(
    symbol="RELIANCE.NS",
    exchange="NSE",
    side=OrderSide.BUY,
    quantity=10,
    order_type=OrderType.MARKET,
    product=ProductType.DELIVERY,
)

result = broker.place_order(intent)
print(result)        # OrderResult(success=True, order_id='PAPER_1000', ...)
print(broker.get_funds())
print(broker.get_positions())
```

---

## Python API

### Basic Usage

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

ta = TradingAgentsGraph(debug=True, config=DEFAULT_CONFIG.copy())
_, decision = ta.propagate("NVDA", "2026-01-15")
print(decision)
```

### Custom Configuration

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

config = DEFAULT_CONFIG.copy()

# LLM settings
config["llm_provider"] = "openai"          # openai, google, anthropic, xai,
                                            # deepseek, qwen, qwen-cn, glm, glm-cn,
                                            # minimax, minimax-cn, openrouter, ollama, azure
config["deep_think_llm"] = "gpt-5.4"       # Complex reasoning tasks
config["quick_think_llm"] = "gpt-5.4-mini" # Fast tasks (tool calls, parsing)

# Research depth
config["max_debate_rounds"] = 2             # Bull vs Bear rounds
config["max_risk_discuss_rounds"] = 2       # Risk team discussion rounds

# Output
config["output_language"] = "English"       # Any language string

ta = TradingAgentsGraph(debug=True, config=config)
_, decision = ta.propagate("AAPL", "2026-01-15")
print(decision)
```

### Indian Market (Python API)

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG
from tradingagents.markets import resolve_market_config

config = resolve_market_config(
    cli_flag=None,                    # auto-detect from ticker
    ticker="RELIANCE.NS",
    base_config=DEFAULT_CONFIG.copy(),
)
config["llm_provider"] = "google"
config["deep_think_llm"] = "gemini-2.5-pro"
config["quick_think_llm"] = "gemini-2.5-flash"

ta = TradingAgentsGraph(debug=True, config=config)
_, decision = ta.propagate("RELIANCE.NS", "2026-01-27")
print(decision)
```

---

## Configuration Reference

All settings live in `tradingagents/default_config.py` and can be overridden via environment variables (prefixed `TRADINGAGENTS_`) or by editing the config dict in Python.

### Core Settings

| Key | Default | Env Override | Description |
|-----|---------|-------------|-------------|
| `llm_provider` | `"openai"` | `TRADINGAGENTS_LLM_PROVIDER` | LLM backend |
| `deep_think_llm` | `"gpt-5.4"` | `TRADINGAGENTS_DEEP_THINK_LLM` | Model for reasoning |
| `quick_think_llm` | `"gpt-5.4-mini"` | `TRADINGAGENTS_QUICK_THINK_LLM` | Model for fast tasks |
| `backend_url` | `None` | `TRADINGAGENTS_LLM_BACKEND_URL` | Custom API endpoint |
| `output_language` | `"English"` | `TRADINGAGENTS_OUTPUT_LANGUAGE` | Report language |
| `max_debate_rounds` | `1` | `TRADINGAGENTS_MAX_DEBATE_ROUNDS` | Bull vs Bear rounds |
| `max_risk_discuss_rounds` | `1` | `TRADINGAGENTS_MAX_RISK_ROUNDS` | Risk discussion rounds |

### Market Settings

| Key | Default | Env Override | Description |
|-----|---------|-------------|-------------|
| `market` | `None` | `TRADINGAGENTS_MARKET` | `None` = auto-detect from ticker, `"US"` or `"IN"` to force |
| `currency` | `"USD"` | `TRADINGAGENTS_CURRENCY` | Currency (auto-set by market profile) |
| `timezone` | `"America/New_York"` | `TRADINGAGENTS_TIMEZONE` | Timezone (auto-set by market profile) |

### Execution Settings

| Key | Default | Env Override | Description |
|-----|---------|-------------|-------------|
| `allow_live_trading` | `False` | `TRADINGAGENTS_ALLOW_LIVE_TRADING` | Enable live broker (requires dual opt-in) |
| `execute_orders` | `False` | — | Route decisions to broker |
| `checkpoint_enabled` | `False` | `TRADINGAGENTS_CHECKPOINT_ENABLED` | Resume from last step on crash |

### Data Settings

| Key | Default | Description |
|-----|---------|-------------|
| `news_article_limit` | `20` | Max articles per ticker |
| `global_news_article_limit` | `10` | Max macro headlines |
| `global_news_lookback_days` | `7` | Macro news lookback window |
| `benchmark_ticker` | `None` | Override alpha benchmark (e.g., `"SPY"`, `"^NSEI"`) |

### Market Profiles

TradingAgents ships with built-in profiles for US and Indian markets:

```python
config["market_profiles"] = {
    "US": {
        "currency": "USD",
        "currency_symbol": "$",
        "timezone": "America/New_York",
        "exchanges": ["NYSE", "NASDAQ"],
        "benchmark": "SPY",
        "regulators": "SEC",
        "fiscal_year": "Jan–Dec",
    },
    "IN": {
        "currency": "INR",
        "currency_symbol": "₹",
        "timezone": "Asia/Kolkata",
        "exchanges": ["NSE", "BSE"],
        "benchmark": "^NSEI",
        "regulators": "SEBI, RBI",
        "fiscal_year": "Apr–Mar",
    },
}
```

---

## Persistence and Recovery

### Decision Log (Always On)

Each completed run appends its decision to `~/.tradingagents/memory/trading_memory.md`. On subsequent runs for the same ticker, TradingAgents:

1. Fetches the realised return (raw and alpha vs benchmark)
2. Generates a one-paragraph reflection
3. Injects recent same-ticker decisions and cross-ticker lessons into the Portfolio Manager prompt

Override the path:
```bash
export TRADINGAGENTS_MEMORY_LOG_PATH=/path/to/memory.md
```

### Checkpoint Resume (Opt-In)

When `--checkpoint` is enabled, LangGraph saves state after each node. A crashed run resumes from the last successful step instead of restarting:

```bash
tradingagents --checkpoint                # enable for this run
tradingagents --clear-checkpoints         # reset all checkpoints, then run
```

```python
config = DEFAULT_CONFIG.copy()
config["checkpoint_enabled"] = True
ta = TradingAgentsGraph(config=config)
_, decision = ta.propagate("NVDA", "2026-01-15")
```

Checkpoints are stored at `~/.tradingagents/cache/checkpoints/<TICKER>.db`. Override with `TRADINGAGENTS_CACHE_DIR`.

---

## Environment Variables Summary

```bash
# LLM provider keys
OPENAI_API_KEY=...
GOOGLE_API_KEY=...
ANTHROPIC_API_KEY=...
XAI_API_KEY=...
DEEPSEEK_API_KEY=...
DASHSCOPE_API_KEY=...        # Qwen International
DASHSCOPE_CN_API_KEY=...     # Qwen China
ZHIPU_API_KEY=...            # GLM International
ZHIPU_CN_API_KEY=...         # GLM China
MINIMAX_API_KEY=...          # MiniMax Global
MINIMAX_CN_API_KEY=...       # MiniMax China
OPENROUTER_API_KEY=...
ALPHA_VANTAGE_API_KEY=...

# TradingAgents configuration
TRADINGAGENTS_LLM_PROVIDER=openai
TRADINGAGENTS_DEEP_THINK_LLM=gpt-5.4
TRADINGAGENTS_QUICK_THINK_LLM=gpt-5.4-mini
TRADINGAGENTS_LLM_BACKEND_URL=https://api.openai.com/v1
TRADINGAGENTS_OUTPUT_LANGUAGE=English
TRADINGAGENTS_MAX_DEBATE_ROUNDS=1
TRADINGAGENTS_MAX_RISK_ROUNDS=1
TRADINGAGENTS_MARKET=auto                  # auto | us | india
TRADINGAGENTS_CHECKPOINT_ENABLED=false
TRADINGAGENTS_BENCHMARK_TICKER=           # e.g. SPY or ^NSEI

# File paths
TRADINGAGENTS_RESULTS_DIR=~/.tradingagents/logs
TRADINGAGENTS_CACHE_DIR=~/.tradingagents/cache
TRADINGAGENTS_MEMORY_LOG_PATH=~/.tradingagents/memory/trading_memory.md

# Ollama (local models)
OLLAMA_BASE_URL=http://localhost:11434/v1

# Indian market live trading (both required for live orders)
KITE_API_KEY=...
KITE_API_SECRET=...
KITE_ACCESS_TOKEN=...
UPSTOX_API_KEY=...
UPSTOX_API_SECRET=...
UPSTOX_ACCESS_TOKEN=...
TRADINGAGENTS_ALLOW_LIVE_TRADING=True
TRADINGAGENTS_CONFIRM_LIVE=YES
```

---

## Contributing

We welcome contributions from the community — bug fixes, new features, documentation improvements, and new broker integrations. If you are interested in this line of research, please consider joining [Tauric Research](https://tauric.ai/).

Past contributions, including code, design feedback, and bug reports, are credited per release in [`CHANGELOG.md`](CHANGELOG.md).

---

## Citation

Please reference our work if TradingAgents has been helpful:

```bibtex
@misc{xiao2025tradingagentsmultiagentsllmfinancial,
      title={TradingAgents: Multi-Agents LLM Financial Trading Framework}, 
      author={Yijia Xiao and Edward Sun and Di Luo and Wei Wang},
      year={2025},
      eprint={2412.20138},
      archivePrefix={arXiv},
      primaryClass={q-fin.TR},
      url={https://arxiv.org/abs/2412.20138}, 
}
```
