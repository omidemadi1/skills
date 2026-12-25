import datetime as dt
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import yaml

SKILL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL / "scripts"))
import cleanup_audio  # noqa: E402
import transcribe  # noqa: E402


class FakeResp:
    def __init__(self, status, body=None, text=""):
        self.status_code = status
        self._body = body or {}
        self.text = text

    def json(self):
        return self._body


class VoiceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.vault = Path(self.tmp.name) / "Vault"
        self.cfg = {
            "transcription": {"api_base": "https://api.openai.com/v1",
                              "model": "gpt-4o-transcribe", "language": None,
                              "vocabulary_hint": "test", "max_retries": 3},
            "audio": {"retention_days": 7},
            "obsidian": {"vault_path": str(self.vault), "inbox_folder": "Inbox",
                         "audio_folder": "Inbox/attachments"},
        }
        self.cfg_path = Path(self.tmp.name) / "config.yaml"
        self.cfg_path.write_text(yaml.safe_dump(self.cfg, allow_unicode=True), encoding="utf-8")
        self.audio_dir = self.vault / "Inbox" / "attachments"
        self.audio_dir.mkdir(parents=True)
        self.audio = self.audio_dir / "sample.ogg"
        self.audio.write_bytes(b"OggS fake")

    def tearDown(self):
        self.tmp.cleanup()

    def test_retries_on_429_then_succeeds(self):
        responses = [FakeResp(429), FakeResp(200, {"text": "سلام، این یک تست است"})]
        with mock.patch("transcribe.requests.post", side_effect=responses), \
             mock.patch("transcribe.time.sleep"):
            text = transcribe.transcribe(self.audio, self.cfg, "key")
        self.assertEqual(text, "سلام، این یک تست است")

    def test_client_error_is_not_retried(self):
        with mock.patch("transcribe.requests.post",
                        return_value=FakeResp(401, text="bad key")) as post, \
             mock.patch("transcribe.time.sleep"):
            with self.assertRaises(RuntimeError):
                transcribe.transcribe(self.audio, self.cfg, "key")
        self.assertEqual(post.call_count, 1)

    def test_note_has_frontmatter_persian_text_and_audio_embed(self):
        now = dt.datetime.now().astimezone()
        note = transcribe.write_note("متن آزمایشی", "sample.ogg", "2026-12-19_120000",
                                     now, self.cfg, self.vault, "telegram")
        body = note.read_text(encoding="utf-8")
        self.assertIn("audio_status: kept", body)
        self.assertIn("source: telegram", body)
        self.assertIn("متن آزمایشی", body)
        self.assertIn("![[sample.ogg]]", body)

    def test_cleanup_removes_old_audio_and_keeps_transcript(self):
        old = dt.datetime.now().astimezone() - dt.timedelta(days=10)
        note = transcribe.write_note("old note", "sample.ogg", "2026-01-01_000000",
                                     old, self.cfg, self.vault, "telegram")
        removed = cleanup_audio.run_cleanup(self.cfg_path)
        self.assertEqual(removed, 1)
        self.assertFalse(self.audio.exists())
        self.assertTrue(note.exists())
        body = note.read_text(encoding="utf-8")
        self.assertIn("audio_status: deleted", body)
        self.assertIn("old note", body)
        self.assertNotIn("![[sample.ogg]]", body)

    def test_cleanup_keeps_recent_audio(self):
        recent = dt.datetime.now().astimezone() - dt.timedelta(days=2)
        transcribe.write_note("fresh", "sample.ogg", "2026-12-17_120000",
                              recent, self.cfg, self.vault, "telegram")
        self.assertEqual(cleanup_audio.run_cleanup(self.cfg_path), 0)
        self.assertTrue(self.audio.exists())


if __name__ == "__main__":
    unittest.main()
