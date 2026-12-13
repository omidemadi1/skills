#!/usr/bin/env python3
"""Tests for every script and for the project's structure.

Run: python3 tests/test_scripts.py
"""
import importlib.util
import json
import pathlib
import sqlite3
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "shared" / "scripts"))

import store  # noqa: E402
import validate_config  # noqa: E402


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


dedup = load_module("dedup", ROOT / "agents/trend-scout/skills/dedup-check/scripts/dedup.py")
baseline = load_module("baseline", ROOT / "agents/analyst/skills/baseline-building/scripts/baseline.py")
tracking = load_module("tracking", ROOT / "agents/distribution/skills/tracking-links/scripts/tracking.py")
subtitles = load_module("subtitle_check", ROOT / "agents/reviewer/skills/final-render-review/scripts/subtitle_check.py")

AGENTS = ["trend-scout", "scriptwriter", "reviewer", "video-producer", "distribution", "analyst"]


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = pathlib.Path(self.tmp.name) / "store.db"
        self.conn = store.init_db(self.db)

    def tearDown(self):
        self.conn.close()
        self.tmp.cleanup()

    def test_init_creates_all_tables(self):
        names = {r[0] for r in sqlite3.connect(self.db).execute("SELECT name FROM sqlite_master WHERE type='table'")}
        for table in ("ideas", "posts", "tracking_links", "metrics", "baselines", "techniques", "hooks", "lessons", "tasks"):
            self.assertIn(table, names)

    def test_add_and_list_task(self):
        task_id = store.add_task(self.conn, "reviewer", "Send the founder's voice sample",
                                 "Voice needed for the narrated demo", "A 20-second clip, MP3", "2026-12-20",
                                 "projects/x/render")
        tasks = store.list_tasks(self.conn)
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["id"], task_id)
        self.assertIn("Return path: projects/x/render", tasks[0]["materials"])

    def test_task_requires_action_reason_and_materials(self):
        with self.assertRaises(store.StoreError):
            store.add_task(self.conn, "analyst", "", "reason", "materials")
        with self.assertRaises(store.StoreError):
            store.add_task(self.conn, "analyst", "action", "  ", "materials")
        with self.assertRaises(store.StoreError):
            store.add_task(self.conn, "analyst", "action", "reason", "")

    def test_unknown_agent_is_rejected(self):
        with self.assertRaises(store.StoreError):
            store.add_task(self.conn, "sales-bot", "action", "reason", "materials")

    def test_complete_task_closes_it(self):
        task_id = store.add_task(self.conn, "distribution", "Fix link", "Link returns 404", "New URL")
        store.complete_task(self.conn, task_id)
        self.assertEqual(store.list_tasks(self.conn), [])
        self.assertEqual(len(store.list_tasks(self.conn, "done")), 1)
        with self.assertRaises(store.StoreError):
            store.complete_task(self.conn, task_id)

    def test_status_check_constraint(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("INSERT INTO ideas (thesis, status) VALUES ('x', 'approved_by_human')")


class DedupTests(unittest.TestCase):
    def test_english_paraphrase_is_duplicate(self):
        score = dedup.similarity("Shorten your morning routine with one app",
                                 "Cut your morning routine down with one app")
        self.assertGreaterEqual(score, 0.5)

    def test_unrelated_topics_are_not_duplicates(self):
        score = dedup.similarity("Shorten your morning routine with one app",
                                 "Five hidden features in spreadsheets")
        self.assertLess(score, 0.3)

    def test_persian_text_normalizes_zwnj(self):
        a = "روش ساده‌تر برای مدیریت صبح"
        b = "روش ساده تر برای مدیریت صبح"
        self.assertEqual(dedup.similarity(a, b), 1.0)

    def test_cjk_text_without_spaces_is_compared(self):
        score = dedup.similarity("如何快速学习编程", "如何快速学习编程的方法")
        self.assertGreaterEqual(score, 0.5)
        self.assertLess(dedup.similarity("如何快速学习编程", "今天天气很好"), 0.2)

    def test_find_duplicates_respects_threshold(self):
        existing = [(1, "one app for morning routine"), (2, "spreadsheet tricks for finance")]
        matches = dedup.find_duplicates("one app for your morning routine", existing, 0.5)
        self.assertEqual([m[0] for m in matches], [1])

    def test_check_reads_store(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = pathlib.Path(tmp) / "s.db"
            conn = store.init_db(db)
            conn.execute("INSERT INTO ideas (thesis, hook) VALUES (?, ?)",
                         ("export pdf in one click", "stop exporting pdf the slow way"))
            conn.commit()
            conn.close()
            rows = dedup.load_existing(str(db))
            self.assertEqual(len(rows), 1)
            self.assertTrue(dedup.find_duplicates("export pdf in one click", rows, 0.5))


class BaselineTests(unittest.TestCase):
    def test_median_and_reliability(self):
        rows = [{"account": "a", "views": v} for v in (100, 200, 300, 400, 500)]
        result = baseline.compute_baselines(rows, min_samples=5)
        self.assertEqual(result["a"]["median"], 300)
        self.assertTrue(result["a"]["reliable"])

    def test_short_history_is_unreliable(self):
        result = baseline.compute_baselines([{"account": "a", "views": 100}], min_samples=5)
        self.assertFalse(result["a"]["reliable"])

    def test_seed_fills_unreliable_account(self):
        result = baseline.compute_baselines([{"account": "a", "views": 100}], min_samples=5, seed={"a": 250})
        self.assertTrue(result["a"]["reliable"])
        self.assertEqual(result["a"]["source"], "seed")

    def test_outlier_flagging_uses_ratio(self):
        baselines = {"a": {"median": 1000, "samples": 10, "reliable": True}}
        rows = [{"post_id": 1, "account": "a", "views": 10000}, {"post_id": 2, "account": "a", "views": 9999}]
        flagged = baseline.flag_outliers(rows, baselines, outlier_ratio=10)
        self.assertEqual([f["post_id"] for f in flagged], [1])

    def test_unreliable_baseline_never_flags(self):
        baselines = {"a": {"median": 10, "samples": 2, "reliable": False}}
        self.assertEqual(baseline.flag_outliers([{"post_id": 1, "account": "a", "views": 1000}], baselines), [])

    def test_missing_views_are_ignored_not_zero(self):
        result = baseline.compute_baselines([{"account": "a", "views": None}, {"account": "a", "views": 10}], min_samples=1)
        self.assertEqual(result["a"]["samples"], 1)


class ValidateConfigTests(unittest.TestCase):
    VALID_MARKET = {
        "language": "fa", "direction": "rtl", "currency": "IRR", "timezone": "Asia/Tehran",
        "platforms": ["instagram"], "trend_sources": ["approved-source"], "dedup_threshold": 0.5,
    }
    VALID_PRODUCT = {
        "product": {"name": "App", "type": "digital", "outcome": "Export in one click",
                    "current_version": "2.1", "features": ["one-click export"], "platforms": ["web"]},
        "price": {"model": "one_time", "amount": 10, "currency": "USD"},
        "trial": {"available": True, "description": "7 days"},
        "demo": {"available": True, "test_account": ""},
        "purchase_url": "https://example.com/buy",
        "refund_policy": "14 days", "data_policy_url": "https://example.com/privacy",
    }
    VALID_CADENCE = {"slots": [{"network": "instagram", "weekday": 1, "time": "19:00", "format": "demo"}]}

    def test_valid_config_has_no_errors(self):
        self.assertEqual(validate_config.validate_market(self.VALID_MARKET), [])
        self.assertEqual(validate_config.validate_product(self.VALID_PRODUCT), [])
        self.assertEqual(validate_config.validate_cadence(self.VALID_CADENCE, ["instagram"]), [])

    def test_rtl_direction_must_match_language(self):
        market = dict(self.VALID_MARKET, direction="ltr")
        errors = validate_config.validate_market(market)
        self.assertTrue(any("does not match" in e for e in errors))

    def test_physical_product_is_rejected_in_version_one(self):
        product = json.loads(json.dumps(self.VALID_PRODUCT))
        product["product"]["type"] = "physical"
        self.assertTrue(any("digital products only" in e for e in validate_config.validate_product(product)))

    def test_http_purchase_url_is_rejected(self):
        product = json.loads(json.dumps(self.VALID_PRODUCT))
        product["purchase_url"] = "http://example.com"
        self.assertTrue(any("https" in e for e in validate_config.validate_product(product)))

    def test_cadence_network_must_be_listed(self):
        errors = validate_config.validate_cadence(self.VALID_CADENCE, ["tiktok"])
        self.assertTrue(any("market.platforms" in e for e in errors))

    def test_cadence_time_and_format_are_checked(self):
        cadence = {"slots": [{"network": "instagram", "weekday": 9, "time": "25:00", "format": "video"}]}
        errors = validate_config.validate_cadence(cadence, ["instagram"])
        self.assertEqual(len(errors), 3)

    def test_placeholders_are_found(self):
        self.assertEqual(validate_config.find_placeholders({"a": "TODO", "b": ["ok", "TODO later"]}), ["a", "b[1]"])

    def test_workspace_template_reports_placeholders_and_does_not_crash(self):
        errors = validate_config.validate_dir(ROOT / "workspace-template" / "config")
        self.assertTrue(any("still contains TODO" in e for e in errors))


class TrackingTests(unittest.TestCase):
    def test_builds_tracked_url(self):
        url = tracking.build_url("https://example.com/buy?ref=x", "instagram", 42, "demo-project", "SAVE10")
        self.assertIn("ref=x", url)
        self.assertIn("utm_source=instagram", url)
        self.assertIn("utm_content=post_42", url)
        self.assertIn("promo=SAVE10", url)

    def test_rejects_http(self):
        with self.assertRaises(ValueError):
            tracking.build_url("http://example.com", "instagram", 1, "p")

    def test_rejects_existing_utm(self):
        with self.assertRaises(ValueError):
            tracking.build_url("https://example.com/?utm_source=x", "instagram", 1, "p")

    def test_rejects_bad_promo_and_slugs(self):
        with self.assertRaises(ValueError):
            tracking.build_url("https://example.com", "instagram", 1, "p", "bad code!")
        with self.assertRaises(ValueError):
            tracking.build_url("https://example.com", "Insta Gram", 1, "p")


class SubtitleTests(unittest.TestCase):
    def test_overlap_detected(self):
        text = "1\n00:00:00,000 --> 00:00:02,000\nHello\n\n2\n00:00:01,500 --> 00:00:03,000\nWorld\n"
        cues = subtitles.parse_srt(text)
        problems = subtitles.check(cues)
        self.assertTrue(any("overlaps" in msg for _, msg in problems))

    def test_fast_reading_detected(self):
        text = "1\n00:00:00,000 --> 00:00:01,000\n" + "x" * 40 + "\n"
        problems = subtitles.check(subtitles.parse_srt(text))
        self.assertTrue(any("reading speed" in msg for _, msg in problems))

    def test_clean_file_passes(self):
        text = "1\n00:00:00,000 --> 00:00:02,000\nHello there\n\n2\n00:00:02,000 --> 00:00:04,000\nGood morning\n"
        self.assertEqual(subtitles.check(subtitles.parse_srt(text)), [])

    def test_malformed_block_raises(self):
        with self.assertRaises(ValueError):
            subtitles.parse_srt("1\nno timing here\nText\n")


class ProjectStructureTests(unittest.TestCase):
    def test_every_agent_has_agent_md_and_listed_skills_exist(self):
        for agent in AGENTS:
            folder = ROOT / "agents" / agent
            self.assertTrue((folder / "AGENT.md").exists(), agent)
            text = (folder / "AGENT.md").read_text(encoding="utf-8")
            skills = sorted(p.name for p in (folder / "skills").iterdir() if p.is_dir())
            self.assertTrue(skills, f"{agent} has no skills")
            for skill in skills:
                self.assertIn(f"`{skill}`", text, f"{agent} AGENT.md does not list skill {skill}")

    def test_every_skill_has_valid_frontmatter(self):
        for skill_md in (ROOT / "agents").glob("*/skills/*/SKILL.md"):
            text = skill_md.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"), skill_md)
            header = text.split("---\n", 2)[1]
            fields = dict(line.split(": ", 1) for line in header.strip().splitlines() if ": " in line)
            self.assertEqual(fields.get("name"), skill_md.parent.name, skill_md)
            self.assertIn("description", fields, skill_md)
            self.assertGreater(len(fields["description"].split()), 20, skill_md)

    def test_production_package_schema_has_required_fields(self):
        schema = json.loads((ROOT / "shared" / "schemas" / "production-package.schema.json").read_text(encoding="utf-8"))
        for key in ("idea_id", "meta", "route", "shots", "cta", "claims", "compliance"):
            self.assertIn(key, schema["required"])

    def test_all_files_are_english(self):
        # Scan for Arabic-script and CJK characters in project files. Output in the market language
        # is produced at runtime and is not stored in project files.
        forbidden = set()
        allowed_suffixes = {".md", ".yaml", ".yml", ".py", ".json", ".sql", ".example", ".srt"}
        for path in ROOT.rglob("*"):
            if not path.is_file() or path.suffix not in allowed_suffixes and path.name != ".env.example":
                continue
            if "tests" in path.parts and path.name == "test_scripts.py":
                continue
            text = path.read_text(encoding="utf-8")
            for ch in text:
                code = ord(ch)
                if 0x0600 <= code <= 0x06FF or 0x4E00 <= code <= 0x9FFF or 0x3040 <= code <= 0x30FF:
                    forbidden.add(str(path.relative_to(ROOT)))
                    break
        self.assertEqual(sorted(forbidden), [], "non-English characters found in project files")


if __name__ == "__main__":
    unittest.main(verbosity=2)
