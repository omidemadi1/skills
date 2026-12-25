import datetime as dt
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL / "scripts"))
import vault as v  # noqa: E402


class VaultTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cfg = {"vault": {"path": self.tmp.name, "projects_folder": "Projects",
                              "ideas_file": "Ideas/Inbox.md"}}
        self.today = dt.date(2026, 12, 20)

    def tearDown(self):
        self.tmp.cleanup()

    def test_new_project_uses_template_and_refuses_overwrite(self):
        path = v.new_project(self.cfg, "Landing Page")
        self.assertIn("## Next step", path.read_text(encoding="utf-8"))
        with self.assertRaises(ValueError):
            v.new_project(self.cfg, "Landing Page")

    def test_project_name_cannot_escape_the_folder(self):
        with self.assertRaises(ValueError):
            v.new_project(self.cfg, "../secrets")

    def test_log_appends_under_log_and_keeps_other_sections(self):
        v.new_project(self.cfg, "MVP")
        v.log(self.cfg, "MVP", "wrote the setup guide", self.today)
        v.log(self.cfg, "MVP", "fixed the login bug", self.today)
        body = (Path(self.tmp.name) / "Projects" / "MVP.md").read_text(encoding="utf-8")
        log_part = body.split("## Log")[1].split("## Next step")[0]
        self.assertIn("- 2026-12-20: wrote the setup guide", log_part)
        self.assertIn("- 2026-12-20: fixed the login bug", log_part)
        self.assertIn("## Open questions", body)

    def test_next_step_replaces_only_that_section(self):
        v.new_project(self.cfg, "MVP")
        v.log(self.cfg, "MVP", "kept this", self.today)
        v.set_next(self.cfg, "MVP", "Deploy to the VPS")
        v.set_next(self.cfg, "MVP", "Write the DNS records")
        body = (Path(self.tmp.name) / "Projects" / "MVP.md").read_text(encoding="utf-8")
        self.assertIn("Write the DNS records", body)
        self.assertNotIn("Deploy to the VPS", body)
        self.assertIn("kept this", body)

    def test_ideas_resurface_once_they_are_old_enough(self):
        v.add_idea(self.cfg, "tiny habit tracker", ["app"], dt.date(2026, 11, 1))
        v.add_idea(self.cfg, "newer idea", [], self.today)
        text = v.resurface(self.cfg, self.today, 30)
        self.assertIn("tiny habit tracker", text)
        self.assertNotIn("newer idea", text)

    def test_search_finds_lines_across_notes(self):
        v.new_project(self.cfg, "MVP")
        v.log(self.cfg, "MVP", "VPN certificate problem", self.today)
        self.assertIn("VPN certificate", v.search(self.cfg, "vpn certificate"))
        self.assertIn("Nothing found", v.search(self.cfg, "unicorn"))


if __name__ == "__main__":
    unittest.main()
