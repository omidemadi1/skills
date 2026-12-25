#!/usr/bin/env python3
"""Transcribe a voice note and file the transcript into the Obsidian inbox.

Usage:
  transcribe.py --telegram-file-id FILE_ID
  transcribe.py --file /path/to/audio.ogg

Prints the transcript on stdout so the agent can reply with it.
Exit code 0 on success, 1 on failure.
"""
import argparse
import datetime as dt
import os
import shutil
import sys
import time
from pathlib import Path

import requests
import yaml

from cleanup_audio import run_cleanup

SKILL_DIR = Path(__file__).resolve().parent.parent
TELEGRAM_API = "https://api.telegram.org"


def load_env(path: Path) -> dict:
    env = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                env[key.strip()] = value.strip().strip("\"'")
    return env


def load_config(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def download_telegram_voice(token: str, file_id: str, dest_dir: Path, stamp: str) -> Path:
    meta = requests.get(f"{TELEGRAM_API}/bot{token}/getFile",
                        params={"file_id": file_id}, timeout=30)
    meta.raise_for_status()
    remote_path = meta.json()["result"]["file_path"]
    ext = Path(remote_path).suffix or ".ogg"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"{stamp}{ext}"
    url = f"{TELEGRAM_API}/file/bot{token}/{remote_path}"
    with requests.get(url, stream=True, timeout=60) as r:
        r.raise_for_status()
        with dest.open("wb") as f:
            for chunk in r.iter_content(65536):
                f.write(chunk)
    return dest


def transcribe(audio_path: Path, cfg: dict, api_key: str) -> str:
    t = cfg["transcription"]
    url = t["api_base"].rstrip("/") + "/audio/transcriptions"
    data = {"model": t["model"], "response_format": "json"}
    if t.get("language"):
        data["language"] = t["language"]
    if t.get("vocabulary_hint"):
        data["prompt"] = t["vocabulary_hint"]
    headers = {"Authorization": f"Bearer {api_key}"}

    last_error = "unknown error"
    for attempt in range(int(t.get("max_retries", 3))):
        try:
            with audio_path.open("rb") as f:
                r = requests.post(url, headers=headers, data=data,
                                  files={"file": (audio_path.name, f)}, timeout=180)
        except requests.RequestException as e:
            last_error = str(e)
        else:
            if r.status_code == 429 or r.status_code >= 500:
                last_error = f"HTTP {r.status_code}"
            elif r.status_code >= 400:
                # Bad key or unsupported file: retrying will not help.
                raise RuntimeError(f"Transcription rejected: HTTP {r.status_code} {r.text[:300]}")
            else:
                return r.json()["text"].strip()
        time.sleep(2 ** attempt)
    raise RuntimeError(f"Transcription failed after retries: {last_error}")


def write_note(text: str, audio_name: str, stamp: str, now: dt.datetime,
               cfg: dict, vault: Path, source_name: str) -> Path:
    inbox = vault / cfg["obsidian"]["inbox_folder"]
    inbox.mkdir(parents=True, exist_ok=True)
    keep_audio = int(cfg["audio"].get("retention_days", 0)) > 0
    lines = [
        "---",
        "type: voice-note",
        f"created: {now.isoformat(timespec='seconds')}",
        f"source: {source_name}",
        "tags: [inbox, voice]",
        f"audio: {audio_name}",
        f"audio_status: {'kept' if keep_audio else 'deleted'}",
        "---",
        "",
        text,
        "",
    ]
    if keep_audio:
        lines += [f"![[{audio_name}]]", ""]
    note = inbox / f"{stamp} voice.md"
    note.write_text("\n".join(lines), encoding="utf-8")
    return note


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", default=str(SKILL_DIR / "config.yaml"))
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--telegram-file-id")
    source.add_argument("--file")
    args = parser.parse_args()

    cfg = load_config(Path(args.config))
    env = {**load_env(SKILL_DIR / ".env"), **os.environ}
    api_key = env.get("OPENAI_API_KEY")
    if not api_key:
        print("Missing OPENAI_API_KEY in .env", file=sys.stderr)
        return 1

    vault = Path(cfg["obsidian"]["vault_path"]).expanduser()
    audio_dir = vault / cfg["obsidian"]["audio_folder"]
    now = dt.datetime.now().astimezone()
    stamp = now.strftime("%Y-%m-%d_%H%M%S")

    try:
        if args.telegram_file_id:
            token = env.get("TELEGRAM_BOT_TOKEN")
            if not token:
                print("Missing TELEGRAM_BOT_TOKEN in .env", file=sys.stderr)
                return 1
            audio = download_telegram_voice(token, args.telegram_file_id, audio_dir, stamp)
            source_name = "telegram"
        else:
            src = Path(args.file).expanduser()
            audio_dir.mkdir(parents=True, exist_ok=True)
            audio = audio_dir / f"{stamp}{src.suffix or '.ogg'}"
            shutil.copy2(src, audio)
            source_name = "file"
        text = transcribe(audio, cfg, api_key)
    except (RuntimeError, requests.RequestException, OSError, KeyError, ValueError) as e:
        print(f"Voice note not transcribed: {e}", file=sys.stderr)
        return 1

    note = write_note(text, audio.name, stamp, now, cfg, vault, source_name)
    if int(cfg["audio"].get("retention_days", 0)) <= 0:
        audio.unlink(missing_ok=True)

    try:
        run_cleanup(Path(args.config), now)
    except Exception as e:  # cleanup must never block a saved transcript
        print(f"Cleanup skipped: {e}", file=sys.stderr)

    print(text)
    print(f"[saved to {note}]", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
