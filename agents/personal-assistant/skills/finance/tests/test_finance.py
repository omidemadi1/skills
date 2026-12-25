import datetime as dt
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL / "scripts"))
import finance as f  # noqa: E402

CFG = {
    "currency": "GBP",
    "csv": {"delimiter": ",", "date_column": "Date", "date_format": "%Y-%m-%d",
            "description_column": "Description", "amount_column": "Amount",
            "decimal_comma": False, "sensitive_patterns": ["account", "card", "iban", "number"]},
    "categories": {"groceries": ["tesco"], "eating out": ["cafe"]},
    "budgets": {"groceries": 300, "eating out": 20},
    "bills": [{"name": "Rent", "amount": 900, "day": 1}, {"name": "Internet", "amount": 35, "day": 12}],
}

SAMPLE = """Date,Description,Amount,Account Number,Card
2026-12-02,TESCO STORES 4455,-45.20,12345678,4111111111111111
2026-12-03,CAFE NERO,-4.50,12345678,4111111111111111
2026-12-03,CAFE NERO,-4.50,12345678,4111111111111111
2026-12-05,SALARY ACME,2000.00,12345678,4111111111111111
2026-12-06,Transfer REF 98765432109,-10.00,12345678,4111111111111111
"""


class ParsingTests(unittest.TestCase):
    def test_amount_formats(self):
        self.assertEqual(f.parse_amount("-1,234.50"), -1234.5)
        self.assertEqual(f.parse_amount("(12.50)"), -12.5)
        self.assertEqual(f.parse_amount("1.234,50", decimal_comma=True), 1234.5)

    def test_categories_and_masking(self):
        self.assertEqual(f.categorise("TESCO STORES", CFG["categories"]), "groceries")
        self.assertEqual(f.categorise("Mystery shop", CFG["categories"]), "uncategorised")
        self.assertEqual(f.mask("REF 98765432109 rent"), "REF [number removed] rent")


class ImportTests(unittest.TestCase):
    def test_only_named_columns_are_stored(self):
        rows = f.read_rows(SAMPLE, CFG)
        tx = []
        f.import_rows(tx, rows, "bank", CFG["categories"])
        for t in tx:
            self.assertEqual(set(t), {"key", "date", "description", "amount", "category", "source"})
        self.assertNotIn("12345678", str(tx))
        self.assertNotIn("4111111111111111", str(tx))

    def test_reimporting_the_same_file_adds_nothing_but_identical_lines_both_count(self):
        tx = []
        new, dup = f.import_rows(tx, f.read_rows(SAMPLE, CFG), "bank", CFG["categories"])
        self.assertEqual(new, 5)  # both CAFE NERO lines are kept
        new2, dup2 = f.import_rows(tx, f.read_rows(SAMPLE, CFG), "bank", CFG["categories"])
        self.assertEqual((new2, dup2), (0, 5))
        self.assertEqual(len(tx), 5)

    def test_a_sensitive_column_cannot_be_mapped_as_the_amount(self):
        bad = dict(CFG, csv=dict(CFG["csv"], amount_column="Card"))
        with self.assertRaises(ValueError):
            f.read_rows(SAMPLE, bad)

    def test_missing_column_is_reported_with_what_was_found(self):
        bad = dict(CFG, csv=dict(CFG["csv"], date_column="Posted"))
        with self.assertRaisesRegex(ValueError, "Columns found"):
            f.read_rows(SAMPLE, bad)


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.tx = []
        f.import_rows(self.tx, f.read_rows(SAMPLE, CFG), "bank", CFG["categories"])

    def test_summary_shows_budget_status_and_money_in(self):
        text = f.cmd_summary(CFG, self.tx, "2026-12")
        self.assertIn("groceries: 45.20 of 300.00 (254.80 left)", text)
        self.assertIn("eating out: 9.00 of 20.00 (11.00 left)", text)
        self.assertIn("Money in: 2,000.00", text)

    def test_over_budget_is_flagged(self):
        cfg = dict(CFG, budgets={"eating out": 5})
        self.assertIn("over budget by 4.00", f.cmd_summary(cfg, self.tx, "2026-12"))

    def test_upcoming_bills_within_window(self):
        text = f.cmd_upcoming(CFG, dt.date(2026, 12, 10), 3)
        self.assertIn("No bills due" , f.cmd_upcoming(CFG, dt.date(2026, 12, 2), 3))
        self.assertIn("Internet 35.00", f.cmd_upcoming(CFG, dt.date(2026, 12, 10), 3))
        self.assertIn("reminders only", text)


if __name__ == "__main__":
    unittest.main()
