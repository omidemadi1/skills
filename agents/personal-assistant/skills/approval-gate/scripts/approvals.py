#!/usr/bin/env python3
"""Approval queue. Nothing that moves money or sends a message happens until the user approves it here.

  approvals.py propose --kind payment|transfer|message|other --summary TEXT [--payload JSON]
  approvals.py list [--status pending|approved|denied|done]
  approvals.py approve --id ID
  approvals.py deny --id ID
  approvals.py done --id ID        record that the user made the payment or the message was sent

Approving never moves money by itself. It only records the user's decision.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import tempfile
import os
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
KINDS = {"payment", "transfer", "message", "other"}
TRANSITIONS = {"pending": {"approved", "denied"}, "approved": {"done"}}
NEXT_STEP = {
    "payment": "I have not moved any money. Make the payment in your bank app, then run `done`.",
    "transfer": "I have not moved any money. Make the transfer in your bank app, then run `done`.",
    "message": "Send it now through Hermes, then run `done`.",
    "other": "Carry it out, then run `done`.",
}


def load(path: Path) -> list:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def save(path: Path, items: list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".approvals-", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def propose(items: list, kind: str, summary: str, payload: dict | None, now: dt.datetime) -> dict:
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {sorted(KINDS)}")
    if not summary.strip():
        raise ValueError("summary is required")
    rec = {"id": max((i["id"] for i in items), default=0) + 1, "kind": kind,
           "summary": summary.strip(), "payload": payload or {}, "status": "pending",
           "created": now.isoformat(timespec="seconds"), "decided": None}
    items.append(rec)
    return rec


def decide(items: list, item_id: int, new_status: str, now: dt.datetime) -> dict:
    rec = next((i for i in items if i["id"] == item_id), None)
    if rec is None:
        raise ValueError(f"no item with id {item_id}")
    if new_status not in TRANSITIONS.get(rec["status"], set()):
        raise ValueError(f"cannot change '{rec['status']}' to '{new_status}'")
    rec["status"] = new_status
    rec["decided"] = now.isoformat(timespec="seconds")
    return rec


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", default=str(SKILL / "data" / "approvals.json"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("propose")
    p.add_argument("--kind", required=True)
    p.add_argument("--summary", required=True)
    p.add_argument("--payload", default="{}")
    ls = sub.add_parser("list")
    ls.add_argument("--status")
    for name in ("approve", "deny", "done"):
        sub.add_parser(name).add_argument("--id", type=int, required=True)
    args = ap.parse_args()

    path = Path(args.file).expanduser()
    items = load(path)
    now = dt.datetime.now().astimezone()
    try:
        if args.cmd == "propose":
            rec = propose(items, args.kind, args.summary, json.loads(args.payload), now)
            save(path, items)
            print(f"Proposed #{rec['id']} ({rec['kind']}): {rec['summary']}. Waiting for your approval.")
        elif args.cmd == "list":
            shown = [i for i in items if not args.status or i["status"] == args.status]
            if not shown:
                print("Nothing in the queue.")
            for i in shown:
                print(f"#{i['id']} [{i['status']}] {i['kind']}: {i['summary']}")
        else:
            status = {"approve": "approved", "deny": "denied", "done": "done"}[args.cmd]
            rec = decide(items, args.id, status, now)
            save(path, items)
            if status == "approved":
                print(f"Approved #{rec['id']}. {NEXT_STEP[rec['kind']]}")
            elif status == "denied":
                print(f"Denied #{rec['id']}. Nothing will happen.")
            else:
                print(f"Recorded #{rec['id']} as done.")
    except (ValueError, json.JSONDecodeError) as e:
        print(f"Approval queue error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
