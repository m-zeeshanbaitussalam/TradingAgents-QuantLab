"""Deterministic multi-agent research brief synthesizer (Quant, Bull, Bear, Risk)."""


def run_agent_panel(ticker: str, metrics: dict) -> dict:
    bull_pts = []
    bear_pts = []
    risk_pts = []

    if metrics["sma_20"] > metrics["sma_50"]:
        bull_pts.append(f"Trend alignment: SMA-20 ({metrics['sma_20']}) > SMA-50 ({metrics['sma_50']}).")
    else:
        bear_pts.append(f"Weak trend: SMA-20 ({metrics['sma_20']}) <= SMA-50 ({metrics['sma_50']}).")

    if metrics["macd"] > metrics["macd_signal"]:
        bull_pts.append(f"Positive MACD momentum ({metrics['macd']} vs signal {metrics['macd_signal']}).")
    else:
        bear_pts.append(f"Cooling MACD momentum ({metrics['macd']} vs signal {metrics['macd_signal']}).")

    if metrics["rsi_14"] > 70:
        bear_pts.append(f"Overbought RSI-14 ({metrics['rsi_14']}).")
    elif metrics["rsi_14"] < 30:
        bull_pts.append(f"Oversold RSI-14 ({metrics['rsi_14']}) bounce setup.")
    else:
        bull_pts.append(f"Balanced RSI-14 ({metrics['rsi_14']}) leaves room to move.")

    if metrics["sharpe_ratio"] >= 1.0:
        bull_pts.append(f"Strong risk-adjusted return (Sharpe {metrics['sharpe_ratio']}).")
    elif metrics["sharpe_ratio"] < 0.3:
        bear_pts.append(f"Weak risk-adjusted return (Sharpe {metrics['sharpe_ratio']}).")

    if metrics["max_drawdown_pct"] <= -20.0:
        risk_pts.append(f"Elevated max drawdown ({metrics['max_drawdown_pct']}%).")
    else:
        risk_pts.append(f"Contained historical max drawdown ({metrics['max_drawdown_pct']}%).")

    if metrics["annual_volatility_pct"] >= 30.0:
        risk_pts.append(f"High annualized volatility ({metrics['annual_volatility_pct']}%).")
    else:
        risk_pts.append(f"Moderate annualized volatility ({metrics['annual_volatility_pct']}%).")

    risk_pts.append(f"Daily 95% historical VaR: {metrics['var_95_daily_pct']}%.")

    score = len(bull_pts) - len(bear_pts)
    if score >= 2:
        stance = "BULLISH_BIAS"
    elif score <= -2:
        stance = "BEARISH_BIAS"
    else:
        stance = "NEUTRAL_HOLD"

    return {
        "ticker": ticker.upper(),
        "stance": stance,
        "quant_summary": metrics,
        "bull_agent": bull_pts,
        "bear_agent": bear_pts,
        "risk_agent": risk_pts,
        "disclaimer": "Educational and quantitative research output only — not financial advice.",
    }


def render_markdown_report(brief: dict) -> str:
    m = brief["quant_summary"]
    lines = [
        f"# QuantLab Research Brief — {brief['ticker']}",
        "",
        f"**Composite Stance:** `{brief['stance']}`",
        "",
        "## Quant Agent Metrics",
        "| Metric | Value |",
        "|---|---:|",
        f"| Bars Analyzed | {m['bars']} |",
        f"| Total Return | {m['total_return_pct']:+.2f}% |",
        f"| CAGR | {m['cagr_pct']:+.2f}% |",
        f"| Annual Volatility | {m['annual_volatility_pct']:.2f}% |",
        f"| Sharpe Ratio | {m['sharpe_ratio']:.2f} |",
        f"| Sortino Ratio | {m['sortino_ratio']:.2f} |",
        f"| Max Drawdown | {m['max_drawdown_pct']:.2f}% |",
        f"| Daily VaR (95%) | {m['var_95_daily_pct']:.2f}% |",
        f"| RSI (14) | {m['rsi_14']:.2f} |",
        f"| SMA 20 / 50 | {m['sma_20']:.2f} / {m['sma_50']:.2f} |",
        f"| Bollinger (20) | {m['bb_lower_20']:.2f} – {m['bb_upper_20']:.2f} |",
        f"| MACD / Signal | {m['macd']:.3f} / {m['macd_signal']:.3f} |",
        "",
        "## Bull Agent",
        *[f"- {p}" for p in (brief["bull_agent"] or ["No strong bullish triggers."])],
        "",
        "## Bear Agent",
        *[f"- {p}" for p in (brief["bear_agent"] or ["No strong bearish triggers."])],
        "",
        "## Risk Agent",
        *[f"- {p}" for p in brief["risk_agent"]],
        "",
        f"> *{brief['disclaimer']}*",
        "",
    ]
    return "\n".join(lines)
