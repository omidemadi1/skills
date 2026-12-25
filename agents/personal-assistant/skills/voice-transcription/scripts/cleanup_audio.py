#!/usr/bin/env python3
"""Delete voice-note audio older than retention_days and mark the note.

Transcripts are never deleted. Called by transcribe.py after each note,
and can run from cron as a daily sweep.
"""
from __future__ import annotations

import datetime as dt
import re
import sys
from pathlib import Path

import yaml

SKILL_DIR = Path(__file__).resolve().parent.parent
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def parse_frontmatter(text: str) -> dict:
    m = FRONTMATTER.match(text)
    if not m:
        return {}
    fields = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    return fields


def run_cleanup(cfg_path: Path = SKILL_DIR / "config.yaml",
                now: dt.datetime | None = None) -> int:
    cfg = yaml.safe_load(Path(cfg_path).read_text(encoding="utf-8"))
    days = int(cfg["audio"].get("retention_days", 0))
    if days <= 0:
        return 0

    vault = Path(cfg["obsidian"]["vault_path"]).expanduser()
    inbox = vault / cfg["obsidian"]["inbox_folder"]
    audio_dir = vault / cfg["obsidian"]["audio_folder"]
    if not inbox.exists():
        return 0

    now = now or dt.datetime.now().astimezone()
    cutoff = now - dt.timedelta(days=days)
    removed = 0
    for note in inbox.glob("*.md"):
        text = note.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        if fm.get("audio_status") != "kept" or "audio" not in fm or "created" not in fm:
            continue
        if dt.datetime.fromisoformat(fm["created"]) > cutoff:
            continue

        (audio_dir / fm["audio"]).unlink(missing_ok=True)
        text = text.replace("audio_status: kept", "audio_status: deleted", 1)
        text = text.replace(
            f"![[{fm['audio']}]]",
            f"_Audio deleted on {now.date().isoformat()} after {days} days._",
        )
        note.write_text(text, encoding="utf-8")
        removed += 1
    return removed


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Removed audio from {run_cleanup()} note(s).")
