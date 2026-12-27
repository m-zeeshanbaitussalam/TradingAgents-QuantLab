"""Deterministic quantitative indicators and risk metrics (zero external dependencies)."""
import csv
import math
from pathlib import Path
import random


def load_ohlcv_csv(path: Path) -> list:
    rows = []
    with Path(path).open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append({
                "date": r["date"],
                "open": float(r["open"]),
                "high": float(r["high"]),
                "low": float(r["low"]),
                "close": float(r["close"]),
                "volume": float(r.get("volume", 0.0)),
            })
    if len(rows) < 60:
        raise ValueError("Need at least 60 OHLCV bars for quantitative analysis.")
    return rows


def generate_sample_ohlcv(path: Path, days: int = 252, start_price: float = 100.0, seed: int = 7) -> Path:
    rng = random.Random(seed)
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    price = start_price
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "open", "high", "low", "close", "volume"])
        for d in range(days):
            drift = 0.0005 + 0.0004 * math.sin(d / 28.0)
            ret = rng.gauss(drift, 0.015)
            o = price
            c = max(1.0, o * (1.0 + ret))
            hi = max(o, c) * (1.0 + abs(rng.gauss(0, 0.006)))
            lo = min(o, c) * (1.0 - abs(rng.gauss(0, 0.006)))
            vol = int(1_000_000 * (0.8 + abs(ret) * 25.0 + rng.random() * 0.4))
            w.writerow([f"D{d+1:03d}", f"{o:.2f}", f"{hi:.2f}", f"{lo:.2f}", f"{c:.2f}", vol])
            price = c
    return p


def _sma(values: list, window: int) -> float:
    return sum(values[-window:]) / window


def _ema_series(values: list, span: int) -> list:
    k = 2.0 / (span + 1.0)
    out = [values[0]]
    for v in values[1:]:
        out.append(v * k + out[-1] * (1.0 - k))
    return out


def compute_rsi(closes: list, period: int = 14) -> float:
    gains, losses = [], []
    for i in range(-period, 0):
        diff = closes[i] - closes[i - 1]
        gains.append(max(0.0, diff))
        losses.append(max(0.0, -diff))
    avg_gain = sum(gains) / period
    avg_loss = sum(losses) / period
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return round(100.0 - 100.0 / (1.0 + rs), 2)


def compute_metrics(rows: list, risk_free_rate: float = 0.04) -> dict:
    closes = [r["close"] for r in rows]
    rets = [(closes[i] / closes[i - 1]) - 1.0 for i in range(1, len(closes))]
    n = len(rets)
    total_return = closes[-1] / closes[0] - 1.0
    years = max(n / 252.0, 1e-6)
    cagr = (closes[-1] / closes[0]) ** (1.0 / years) - 1.0

    mean_r = sum(rets) / n
    var_r = sum((r - mean_r) ** 2 for r in rets) / max(1, n - 1)
    ann_vol = math.sqrt(var_r * 252.0)

    downside = [min(0.0, r) for r in rets]
    down_var = sum(d * d for d in downside) / max(1, n - 1)
    down_vol = math.sqrt(down_var * 252.0)

    sharpe = (cagr - risk_free_rate) / ann_vol if ann_vol > 1e-8 else 0.0
    sortino = (cagr - risk_free_rate) / down_vol if down_vol > 1e-8 else 0.0

    peak = closes[0]
    max_dd = 0.0
    for c in closes:
        peak = max(peak, c)
        max_dd = min(max_dd, c / peak - 1.0)

    sorted_rets = sorted(rets)
    var_95 = sorted_rets[max(0, int(math.floor(0.05 * len(sorted_rets))))]

    sma20 = _sma(closes, 20)
    sma50 = _sma(closes, 50)
    std20 = math.sqrt(sum((c - sma20) ** 2 for c in closes[-20:]) / 20.0)
    ema12 = _ema_series(closes, 12)
    ema26 = _ema_series(closes, 26)
    macd_line = [a - b for a, b in zip(ema12, ema26)]
    macd_signal = _ema_series(macd_line, 9)[-1]

    return {
        "bars": len(rows),
        "start_price": round(closes[0], 2),
        "end_price": round(closes[-1], 2),
        "total_return_pct": round(total_return * 100.0, 2),
        "cagr_pct": round(cagr * 100.0, 2),
        "annual_volatility_pct": round(ann_vol * 100.0, 2),
        "sharpe_ratio": round(sharpe, 2),
        "sortino_ratio": round(sortino, 2),
        "max_drawdown_pct": round(max_dd * 100.0, 2),
        "var_95_daily_pct": round(var_95 * 100.0, 2),
        "rsi_14": compute_rsi(closes, 14),
        "sma_20": round(sma20, 2),
        "sma_50": round(sma50, 2),
        "bb_upper_20": round(sma20 + 2.0 * std20, 2),
        "bb_lower_20": round(sma20 - 2.0 * std20, 2),
        "macd": round(macd_line[-1], 3),
        "macd_signal": round(macd_signal, 3),
    }
