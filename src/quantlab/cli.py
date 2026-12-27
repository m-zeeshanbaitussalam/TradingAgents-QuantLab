"""CLI for TradingAgents QuantLab."""
import argparse
import json
from pathlib import Path

from .agents import render_markdown_report, run_agent_panel
from .metrics import compute_metrics, generate_sample_ohlcv, load_ohlcv_csv


def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline multi-agent quantitative research & risk lab.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_demo = sub.add_parser("sample-data", help="Generate a deterministic synthetic OHLCV CSV.")
    p_demo.add_argument("--out", type=Path, default=Path("data/DEMO.csv"))
    p_demo.add_argument("--days", type=int, default=252)

    p_run = sub.add_parser("analyze", help="Run Quant/Bull/Bear/Risk panel on an OHLCV CSV.")
    p_run.add_argument("csv_path", type=Path)
    p_run.add_argument("--ticker", default="DEMO")
    p_run.add_argument("--rf", type=float, default=0.04, help="Annual risk-free rate (default: 0.04)")
    p_run.add_argument("--out-md", type=Path, default=None)
    p_run.add_argument("--out-json", type=Path, default=None)

    args = parser.parse_args(argv)
    if args.cmd == "sample-data":
        out = generate_sample_ohlcv(args.out, days=args.days)
        print(f"Wrote sample OHLCV data to {out}")
    elif args.cmd == "analyze":
        rows = load_ohlcv_csv(args.csv_path)
        metrics = compute_metrics(rows, risk_free_rate=args.rf)
        brief = run_agent_panel(args.ticker, metrics)
        md = render_markdown_report(brief)
        if args.out_md:
            args.out_md.parent.mkdir(parents=True, exist_ok=True)
            args.out_md.write_text(md, encoding="utf-8")
        if args.out_json:
            args.out_json.parent.mkdir(parents=True, exist_ok=True)
            args.out_json.write_text(json.dumps(brief, indent=2) + "\n", encoding="utf-8")
        print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
