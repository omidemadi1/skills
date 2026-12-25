import datetime as dt
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import approvals as a  # noqa: E402

NOW = dt.datetime(2026, 12, 20, 9, 0)


class ApprovalTests(unittest.TestCase):
    def test_proposal_starts_pending(self):
        items = []
        rec = a.propose(items, "transfer", "Move 200 to savings", {"amount": 200}, NOW)
        self.assertEqual(rec["status"], "pending")
        self.assertEqual(rec["id"], 1)

    def test_unknown_kind_and_empty_summary_are_refused(self):
        with self.assertRaises(ValueError):
            a.propose([], "wire-money-to-friend", "x", None, NOW)
        with self.assertRaises(ValueError):
            a.propose([], "message", "   ", None, NOW)

    def test_approve_then_done(self):
        items = []
        a.propose(items, "message", "Reply to Sam", None, NOW)
        a.decide(items, 1, "approved", NOW)
        self.assertEqual(items[0]["status"], "approved")
        a.decide(items, 1, "done", NOW)
        self.assertEqual(items[0]["status"], "done")

    def test_cannot_approve_twice_or_mark_done_before_approval(self):
        items = []
        a.propose(items, "payment", "Pay rent", None, NOW)
        with self.assertRaises(ValueError):
            a.decide(items, 1, "done", NOW)
        a.decide(items, 1, "approved", NOW)
        with self.assertRaises(ValueError):
            a.decide(items, 1, "approved", NOW)

    def test_denied_items_cannot_be_approved_later(self):
        items = []
        a.propose(items, "other", "Something", None, NOW)
        a.decide(items, 1, "denied", NOW)
        with self.assertRaises(ValueError):
            a.decide(items, 1, "approved", NOW)

    def test_next_step_never_claims_money_was_moved(self):
        self.assertIn("have not moved any money", a.NEXT_STEP["payment"])
        self.assertIn("have not moved any money", a.NEXT_STEP["transfer"])


if __name__ == "__main__":
    unittest.main()
