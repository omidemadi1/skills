import datetime as dt
import json
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL / "scripts"))
import loop  # noqa: E402
from tasks_store import TaskFile  # noqa: E402

DAY = dt.date(2026, 12, 20)

FLAT_TASKS = [
    {"id": "1", "title": "Write spec", "status": "open", "priority": "high",
     "due": "2026-12-20", "project": "PA"},
    {"id": "2", "title": "Buy milk", "status": "open", "priority": "low", "project": "home"},
    {"id": "3", "title": "Review budget", "status": "open", "priority": "high",
     "project": "finance"},
    {"id": "4", "title": "Old thing", "status": "done", "priority": "high"},
]

AREA_TASKS = {
    "areas": {
        "Work": {"projects": {
            "Launch": {"tasks": [
                {"title": "Ship page", "due": "2026/12/18", "done": False},
                {"title": "Write copy", "due": "", "done": False},
                {"title": "Write copy", "due": "", "done": False},
                {"title": "Old step", "due": "2026-12-01", "done": True},
            ]},
        }},
        "Home": {"projects": {"Chores": {"tasks": [
            {"title": "Buy milk", "due": "2026-12-19", "done": False, "note": "keep me"},
        ]}}},
    }
}


def make_cfg(root: Path, fmt: str) -> dict:
    cfg = {
        "schedule": {"checkin_time": "22:00", "plan_time": "06:00"},
        "plan": {"priority_weights": {"high": 3, "medium": 2, "low": 1}},
        "planning": {"capacity_default": 4, "capacity_min": 2, "capacity_max": 12,
                     "horizon_days": 21, "effort_units": {"small": 1, "medium": 2, "large": 3}},
        "vault": {"path": str(root / "Vault"), "daily_folder": "Daily",
                  "plans_folder": "Plans", "priorities_note": "Priorities.md",
                  "context_note": "Context.md"},
        "usermd": {"path": str(root / "USER.md"), "char_limit": 1375},
        "data_dir": str(root / "data"),
    }
    if fmt == "areas":
        cfg["tasks"] = {"format": "areas", "file": str(root / "tasks.json"),
                        "open_values": ["open"], "done_value": "done"}
        (root / "tasks.json").write_text(json.dumps(AREA_TASKS, ensure_ascii=False), encoding="utf-8")
    else:
        cfg["tasks"] = {"format": "flat", "file": str(root / "tasks.json"),
                        "id_field": "id", "title_field": "title", "status_field": "status",
                        "priority_field": "priority", "due_field": "due",
                        "project_field": "project", "open_values": ["open"], "done_value": "done"}
        (root / "tasks.json").write_text(json.dumps(FLAT_TASKS), encoding="utf-8")
    return cfg


class FlatFormatTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.cfg = make_cfg(self.root, "flat")

    def tearDown(self):
        self.tmp.cleanup()

    def test_plan_puts_due_today_first(self):
        text = loop.cmd_plan(self.cfg, DAY)
        self.assertLess(text.index("Write spec"), text.index("Review budget"))

    def test_checkin_marks_done_records_postponed_and_writes_daily_note(self):
        loop.cmd_checkin(self.cfg, {"date": "2026-12-20", "done": ["1"], "not_done": ["3"],
                                    "notes": "ok", "energy": 3})
        tasks = json.loads((self.root / "tasks.json").read_text(encoding="utf-8"))
        self.assertEqual(tasks[0]["status"], "done")
        sig = loop.load_signals(self.cfg)
        self.assertEqual(sig["postponed"], {"3": 1})
        self.assertTrue((self.root / "Vault" / "Daily" / "2026-12-20.md").exists())

    def test_second_checkin_same_day_is_refused(self):
        payload = {"date": "2026-12-20", "done": ["1"], "not_done": []}
        loop.cmd_checkin(self.cfg, payload)
        self.assertIn("already logged", loop.cmd_checkin(self.cfg, payload))

    def test_stated_priority_lifts_a_low_priority_task_into_today(self):
        self.assertNotIn("Buy milk", loop.cmd_plan(self.cfg, DAY))
        sig = loop.load_signals(self.cfg)
        loop.set_stated(sig, "milk", 5)
        loop.save_signals(self.cfg, sig)
        self.assertIn("Buy milk", loop.cmd_plan(self.cfg, DAY))


class AreaFormatTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.cfg = make_cfg(self.root, "areas")

    def tearDown(self):
        self.tmp.cleanup()

    def raw(self) -> dict:
        return json.loads((self.root / "tasks.json").read_text(encoding="utf-8"))

    def test_views_flatten_areas_and_normalise_dates(self):
        views = loop.make_store(self.cfg).load()
        ship = next(v for v in views if v["title"] == "Ship page")
        self.assertEqual(ship["due"], "2026-12-18")
        self.assertEqual(ship["project"], "Launch")
        self.assertEqual(ship["area"], "Work")
        self.assertEqual(next(v for v in views if v["title"] == "Old step")["status"], "done")
        self.assertEqual(len(views), 5)

    def test_duplicate_titles_get_distinct_ids(self):
        ids = [v["id"] for v in loop.make_store(self.cfg).load() if v["title"] == "Write copy"]
        self.assertEqual(len(set(ids)), 2)

    def test_checkin_by_title_marks_done_and_keeps_other_keys(self):
        loop.cmd_checkin(self.cfg, {"done": ["Ship page"], "not_done": ["Buy milk"]})
        launch = self.raw()["areas"]["Work"]["projects"]["Launch"]["tasks"]
        self.assertTrue(launch[0]["done"])
        self.assertEqual(launch[0]["due"], "2026/12/18")  # original date text left alone
        milk = self.raw()["areas"]["Home"]["projects"]["Chores"]["tasks"][0]
        self.assertEqual(milk["note"], "keep me")
        self.assertFalse(milk["done"])

    def test_unmatched_title_is_reported_and_file_is_untouched(self):
        path = self.root / "tasks.json"
        before = path.read_bytes()
        reply = loop.cmd_checkin(self.cfg, {"done": ["Nonexistent task"]})
        self.assertIn("Could not match: Nonexistent task", reply)
        self.assertEqual(path.read_bytes(), before)

    def test_same_project_name_in_two_areas_keeps_separate_weights(self):
        raw = self.raw()
        raw["areas"]["Other"] = {"projects": {"Launch": {"tasks": [
            {"title": "Other step", "due": "", "done": False}]}}}
        (self.root / "tasks.json").write_text(json.dumps(raw), encoding="utf-8")
        loop.cmd_checkin(self.cfg, {"done": ["Ship page"]})
        self.assertEqual(loop.load_signals(self.cfg)["project_weight"], {"Work/Launch": 0.5})

    def test_overdue_task_is_brought_back_with_new_due_date_and_history(self):
        text = loop.cmd_plan(self.cfg, DAY)
        self.assertIn("Back from overdue", text)
        self.assertIn("Ship page", text)
        launch = self.raw()["areas"]["Work"]["projects"]["Launch"]["tasks"]
        self.assertEqual(launch[0]["due"], "2026-12-20")  # moved into today's slot
        sig = loop.load_signals(self.cfg)
        history = next(iter(sig["reschedules"].values()))
        self.assertEqual(history[0]["from"], "2026-12-18")
        self.assertEqual(history[0]["to"], "2026-12-20")

    def test_plan_does_not_pile_everything_on_one_day(self):
        self.cfg["planning"]["capacity_default"] = 2  # room for one medium task a day
        loop.cmd_plan(self.cfg, DAY)
        raw = self.raw()
        overdue_dates = [t["due"] for p in raw["areas"]["Work"]["projects"].values()
                         for t in p["tasks"] if t["title"] == "Ship page"]
        self.assertEqual(overdue_dates, ["2026-12-20"])
        # The other overdue task moves to a later day, not the same one
        milk_due = raw["areas"]["Home"]["projects"]["Chores"]["tasks"][0]["due"]
        self.assertEqual(milk_due, "2026-12-21")

    def test_blocked_task_is_kept_out_of_the_schedule(self):
        loop.cmd_checkin(self.cfg, {"done": [], "not_done": ["Ship page"],
                                    "reasons": {"Ship page": {"reason": "blocked",
                                                              "note": "waiting for design"}}})
        text = loop.cmd_plan(self.cfg, DAY)
        self.assertIn("Blocked, not scheduled: Ship page", text)
        self.assertNotIn("was due 18 Dec", text)  # blocked, so never moved

    def test_reasons_appear_in_context_and_needs_a_decision(self):
        loop.cmd_checkin(self.cfg, {"done": [], "not_done": ["Buy milk"],
                                    "reasons": {"Buy milk": {"reason": "too_big",
                                                             "note": "whole shopping list"}}})
        context = (self.root / "Vault" / "Context.md").read_text(encoding="utf-8")
        self.assertIn("Buy milk: too big", context)
        self.assertIn("whole shopping list", context)
        text = loop.cmd_plan(self.cfg, DAY)
        self.assertIn("Needs a decision", text)
        self.assertIn("too big", text)

    def test_context_lists_projects_with_overdue_counts(self):
        loop.cmd_show(self.cfg)
        context = (self.root / "Vault" / "Context.md").read_text(encoding="utf-8")
        self.assertIn("Work/Launch: 3 open, 1 overdue", context)
        self.assertIn("Home/Chores: 1 open, 1 overdue", context)


class CapacityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.cfg = make_cfg(self.root, "flat")

    def tearDown(self):
        self.tmp.cleanup()

    def test_default_capacity_until_enough_history(self):
        self.assertEqual(loop.capacity(self.cfg, loop.load_signals(self.cfg), DAY), 4)

    def test_capacity_learns_from_recent_done_units_and_clamps(self):
        sig = loop.load_signals(self.cfg)
        for d in ("2026-12-16", "2026-12-17", "2026-12-18"):
            sig["done_log"][d] = 0.0
        self.assertEqual(loop.capacity(self.cfg, sig, DAY), 2)  # clamped to capacity_min


class PureSchedulerTests(unittest.TestCase):
    def test_spreads_tasks_by_capacity(self):
        from scheduler import schedule
        items = [("a", None), ("b", None), ("c", None), ("d", None)]
        placed, late, unplaced = schedule(items, DAY, lambda _d: 4, lambda _t: 2, 5)
        self.assertEqual([placed[t] for t in "abcd"],
                         [DAY, DAY, DAY + dt.timedelta(1), DAY + dt.timedelta(1)])
        self.assertEqual((late, unplaced), (set(), []))

    def test_overdue_task_goes_to_the_earliest_day_and_is_not_late(self):
        from scheduler import schedule
        placed, late, _ = schedule([("x", DAY - dt.timedelta(3))], DAY, lambda _d: 4,
                                   lambda _t: 2, 5)
        self.assertEqual(placed["x"], DAY)
        self.assertEqual(late, set())

    def test_task_that_cannot_meet_its_due_date_is_marked_late(self):
        from scheduler import schedule
        items = [("a", DAY), ("b", DAY)]
        placed, late, _ = schedule(items, DAY, lambda _d: 2, lambda _t: 2, 3)
        self.assertEqual(placed["a"], DAY)
        self.assertEqual(placed["b"], DAY + dt.timedelta(1))
        self.assertEqual(late, {"b"})

    def test_task_bigger_than_a_day_is_placed_alone(self):
        from scheduler import schedule
        placed, _, _ = schedule([("big", None)], DAY, lambda _d: 4, lambda _t: 5, 3)
        self.assertEqual(placed["big"], DAY)


class UserMdAndStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.cfg = make_cfg(self.root, "flat")

    def tearDown(self):
        self.tmp.cleanup()

    def test_usermd_block_is_replaced_not_duplicated(self):
        (self.root / "USER.md").write_text("Likes short answers.\n", encoding="utf-8")
        sig = loop.load_signals(self.cfg)
        loop.sync_usermd(self.cfg, sig)
        loop.sync_usermd(self.cfg, sig)
        body = (self.root / "USER.md").read_text(encoding="utf-8")
        self.assertEqual(body.count(loop.USERMD_START), 1)
        self.assertIn("Likes short answers.", body)

    def test_usermd_refuses_to_exceed_char_limit(self):
        self.cfg["usermd"]["char_limit"] = 40
        with self.assertRaises(SystemExit):
            loop.sync_usermd(self.cfg, loop.load_signals(self.cfg))

    def test_task_store_keeps_other_keys_and_writes_backup(self):
        path = self.root / "store.json"
        path.write_text(json.dumps({"meta": 1, "tasks": [{"id": "a", "status": "open"}]}),
                        encoding="utf-8")
        store = TaskFile(path, {"id": "id", "status": "status"})

        def mark(tasks):
            for t in tasks:
                t["status"] = "done"
            return tasks

        store.update(mark)
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(raw["meta"], 1)
        self.assertEqual(raw["tasks"][0]["status"], "done")
        self.assertTrue(Path(str(path) + ".bak").exists())


if __name__ == "__main__":
    unittest.main()
