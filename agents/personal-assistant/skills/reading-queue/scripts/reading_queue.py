#!/usr/bin/env python3
"""Reading queue. Saves links and PDFs, hands them to the second-brain pipeline when configured.

  reading_queue.py add --url URL [--title TEXT]
  reading_queue.py add --file PATH [--title TEXT]
  reading_queue.py list
  reading_queue.py next
  reading_queue.py done --id N

If pipeline.command is set, each item is passed to it as: <command> --url URL  or  <command> --file PATH.
If it fails or is not set, the item stays queued, so nothing is lost.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

SKILL = Path(__file__).resolve().parent.parent


def load_cfg(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def data_file(cfg: dict) -> Path:
    d = Path(cfg.get("data_dir") or SKILL / "data").expanduser()
    d.mkdir(parents=True, exist_ok=True)
    return d / "reading.json"


def load(path: Path) -> list:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def save(path: Path, items: list) -> None:
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".reading-", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def send_to_pipeline(cfg: dict, source: str, is_url: bool) -> tuple:
    """Return (status, note). status is 'sent' or 'queued'."""
    command = (cfg.get("pipeline") or {}).get("command")
    if not command:
        return "queued", "no pipeline configured"
    flag = "--url" if is_url else "--file"
    timeout = int((cfg.get("pipeline") or {}).get("timeout_seconds", 120))
    try:
        result = subprocess.run(list(command) + [flag, source], capture_output=True,
                                text=True, timeout=timeout)
    except (subprocess.TimeoutExpired, OSError) as e:
        return "queued", f"pipeline did not run: {e}"
    if result.returncode == 0:
        return "sent", (result.stdout.strip()[-200:] or "sent")
    return "queued", f"pipeline failed (exit {result.returncode}): {result.stderr.strip()[-200:]}"


def add(cfg: dict, items: list, source: str, is_url: bool, title: str | None, today: dt.date) -> dict:
    if is_url and not source.startswith(("http://", "https://")):
        raise ValueError("a link must start with http:// or https://")
    if not is_url and not Path(source).expanduser().exists():
        raise ValueError(f"file not found: {source}")
    status, note = send_to_pipeline(cfg, source, is_url)
    rec = {"id": max((i["id"] for i in items), default=0) + 1,
           "title": (title or source).strip(), "source": source,
           "kind": "link" if is_url else "file", "status": status, "note": note,
           "added": today.isoformat(), "done": False}
    items.append(rec)
    return rec


def next_item(items: list) -> dict | None:
    open_items = [i for i in items if not i["done"]]
    open_items.sort(key=lambda i: (i["status"] != "sent", i["added"]))  # summarised first, oldest first
    return open_items[0] if open_items else None


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(SKILL / "config.yaml"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    grp = a.add_mutually_exclusive_group(required=True)
    grp.add_argument("--url")
    grp.add_argument("--file")
    a.add_argument("--title")
    sub.add_parser("list")
    sub.add_parser("next")
    d = sub.add_parser("done")
    d.add_argument("--id", type=int, required=True)
    args = ap.parse_args()

    try:
        cfg = load_cfg(Path(args.config))
        path = data_file(cfg)
        items = load(path)
        if args.cmd == "add":
            is_url = args.url is not None
            rec = add(cfg, items, args.url or args.file, is_url, args.title, dt.date.today())
            save(path, items)
            if rec["status"] == "sent":
                print(f"Sent #{rec['id']} to the pipeline: {rec['title']}")
            else:
                print(f"Queued #{rec['id']}: {rec['title']} ({rec['note']})")
        elif args.cmd == "list":
            open_items = [i for i in items if not i["done"]]
            print("\n".join(f"#{i['id']} [{i['status']}] {i['title']}" for i in open_items)
                  or "Reading queue is empty.")
        elif args.cmd == "next":
            item = next_item(items)
            print(f"Next to read: #{item['id']} {item['title']} ({item['source']})" if item
                  else "Nothing left to read.")
        else:
            rec = next((i for i in items if i["id"] == args.id), None)
            if rec is None:
                raise ValueError(f"no item with id {args.id}")
            rec["done"] = True
            save(path, items)
            print(f"Marked #{args.id} as read.")
    except (ValueError, OSError, KeyError, yaml.YAMLError) as e:
        print(f"Reading queue error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
