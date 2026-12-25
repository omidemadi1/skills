import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL / "scripts"))
import portfolio as p  # noqa: E402

CFG = {"currency": "GBP", "asset_classes": {"VWRL": "equities", "IGLT": "bonds", "CASH": "cash"},
       "targets": {"equities": 0.7, "bonds": 0.2, "cash": 0.1}, "drift_threshold": 0.05}


class PortfolioTests(unittest.TestCase):
    def test_values_are_quantity_times_price(self):
        rows = p.read_holdings("symbol,quantity,price\nVWRL,10,100\nIGLT,5,40\n")
        self.assertEqual([r["value"] for r in rows], [1000.0, 200.0])

    def test_missing_columns_are_reported(self):
        with self.assertRaisesRegex(ValueError, "needs columns"):
            p.read_holdings("ticker,shares\nVWRL,10\n")

    def test_drift_and_amount_to_rebalance(self):
        rows = p.read_holdings("symbol,quantity,price\nVWRL,10,100\nIGLT,5,40\nCASH,0,1\n")
        text = p.report(CFG, rows)
        self.assertIn("equities: 83.3%", text)   # 1000 of 1200
        self.assertIn("outside the drift threshold", text)
        self.assertIn("reduce by about", text)

    def test_unknown_symbols_are_named_not_guessed(self):
        rows = p.read_holdings("symbol,quantity,price\nXYZ,1,50\nVWRL,1,50\n")
        self.assertIn("Not in asset_classes", p.report(CFG, rows))

    def test_every_report_says_it_is_not_advice(self):
        rows = p.read_holdings("symbol,quantity,price\nVWRL,1,50\n")
        self.assertIn("not advice", p.report(CFG, rows))


if __name__ == "__main__":
    unittest.main()
