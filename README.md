# TradingAgents QuantLab

<p align="center"><img src="assets/social_preview.png" alt="TradingAgents-QuantLab banner" width="100%" /></p>

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-zero-22c55e)](pyproject.toml)

**Offline multi-agent quantitative research, risk analytics, and Markdown report generator** inspired by [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents) (`arXiv:2412.20138`) — authored by **Muhammad Zeeshan**.

> No proprietary API keys needed to run deterministic quantitative research, risk scoring, and structured Bull/Bear/Risk thesis briefs from any OHLCV CSV.

![DEMO Equity Curve](assets/equity_curve.svg)

See a generated report in [docs/SAMPLE_REPORT.md](docs/SAMPLE_REPORT.md).

## Architecture

```mermaid
flowchart LR
    CSV["OHLCV CSV"] --> M["metrics.py (CAGR, Sharpe, Sortino, VaR, RSI, MACD, BB)"]
    M --> Q["Bull / Bear / Risk Agent Panel"]
    Q --> R["Markdown & JSON Research Brief"]
```

## Quick Start

```bash
pip install -e .
quantlab sample-data --out data/DEMO.csv --days 252
quantlab analyze data/DEMO.csv --ticker DEMO --out-md reports/DEMO.md --out-json reports/DEMO.json
```

## Disclaimer & Attribution
Educational quantitative research tool only — **not financial advice**. Original code by **Muhammad Zeeshan** (MIT), inspired by the multi-agent research architecture of [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents) (Apache-2.0) — no upstream code is copied or redistributed. See [NOTICE.md](NOTICE.md).
