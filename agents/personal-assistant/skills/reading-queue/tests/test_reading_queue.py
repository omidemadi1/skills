import datetime as dt
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL / "scripts"))
import reading_queue as rq  # noqa: E402

TODAY = dt.date(2026, 12, 20)


class QueueTests(unittest.TestCase):
    def test_without_a_pipeline_links_are_queued(self):
        items = []
        rec = rq.add({"pipeline": {"command": None}}, items, "https://example.com/a", True, None, TODAY)
        self.assertEqual(rec["status"], "queued")
        self.assertEqual(rec["title"], "https://example.com/a")

    def test_links_must_be_web_addresses(self):
        with self.assertRaises(ValueError):
            rq.add({}, [], "example.com/no-scheme", True, None, TODAY)

    def test_a_working_pipeline_marks_the_item_sent(self):
        cfg = {"pipeline": {"command": [sys.executable, "-c", "print('summarised')"]}}
        items = []
        rec = rq.add(cfg, items, "https://example.com/a", True, "A paper", TODAY)
        self.assertEqual(rec["status"], "sent")
        self.assertIn("summarised", rec["note"])

    def test_a_failing_pipeline_keeps_the_item_queued(self):
        cfg = {"pipeline": {"command": [sys.executable, "-c", "import sys; sys.exit(3)"]}}
        rec = rq.add(cfg, [], "https://example.com/a", True, None, TODAY)
        self.assertEqual(rec["status"], "queued")
        self.assertIn("exit 3", rec["note"])

    def test_missing_file_is_refused(self):
        with self.assertRaises(ValueError):
            rq.add({}, [], "/no/such/file.pdf", False, None, TODAY)

    def test_next_prefers_summarised_then_oldest(self):
        items = [
            {"id": 1, "title": "old queued", "source": "a", "status": "queued", "added": "2026-12-01", "done": False},
            {"id": 2, "title": "new summarised", "source": "b", "status": "sent", "added": "2026-12-19", "done": False},
            {"id": 3, "title": "finished", "source": "c", "status": "sent", "added": "2026-11-01", "done": True},
        ]
        self.assertEqual(rq.next_item(items)["id"], 2)
        items[1]["done"] = True
        self.assertEqual(rq.next_item(items)["id"], 1)
        items[0]["done"] = True
        self.assertIsNone(rq.next_item(items))


if __name__ == "__main__":
    unittest.main()
