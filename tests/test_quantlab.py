import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from quantlab.agents import render_markdown_report, run_agent_panel
from quantlab.metrics import compute_metrics, generate_sample_ohlcv, load_ohlcv_csv


class QuantLabTests(unittest.TestCase):
    def test_end_to_end_pipeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "DEMO.csv"
            generate_sample_ohlcv(csv_path, days=252, seed=42)
            rows = load_ohlcv_csv(csv_path)
            self.assertEqual(len(rows), 252)

            m = compute_metrics(rows)
            self.assertGreaterEqual(m["rsi_14"], 0.0)
            self.assertLessEqual(m["rsi_14"], 100.0)
            self.assertLessEqual(m["max_drawdown_pct"], 0.0)

            brief = run_agent_panel("DEMO", m)
            self.assertIn(brief["stance"], ("BULLISH_BIAS", "BEARISH_BIAS", "NEUTRAL_HOLD"))
            md = render_markdown_report(brief)
            self.assertIn("QuantLab Research Brief", md)
            self.assertIn("Sharpe Ratio", md)


if __name__ == "__main__":
    unittest.main()
