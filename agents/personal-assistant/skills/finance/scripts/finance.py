#!/usr/bin/env python3
"""Personal finance: import bank or app CSV exports, categorise spending, check budgets and bills.

  finance.py import --file PATH [--source NAME]
  finance.py summary [--month YYYY-MM]
  finance.py upcoming [--days 7] [--today YYYY-MM-DD]

Only date, description, amount, category and source are stored. Columns not named in the
config are ignored, so account and card numbers in an export are never kept. Long digit runs
inside descriptions are masked. Re-importing the same file adds nothing.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import os
import re
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

import yaml

SKILL = Path(__file__).resolve().parent.parent
LONG_NUMBER = re.compile(r"\b\d{8,}\b")


def load_cfg(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def data_file(cfg: dict) -> Path:
    d = Path(cfg.get("data_dir") or SKILL / "data").expanduser()
    d.mkdir(parents=True, exist_ok=True)
    return d / "transactions.json"


def load_tx(path: Path) -> list:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def save_tx(path: Path, tx: list) -> None:
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tx-", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(tx, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def parse_amount(text, decimal_comma: bool = False) -> float:
    s = str(text).strip()
    negative = s.startswith("(") and s.endswith(")")
    s = s.strip("()").replace("£", "").replace("$", "").replace("€", "").replace(" ", "")
    if decimal_comma:
        s = s.replace(".", "").replace(",", ".")
    else:
        s = s.replace(",", "")
    if s in ("", "-"):
        raise ValueError("empty amount in CSV")
    value = float(s)
    return round(-value if negative else value, 2)


def categorise(description: str, rules: dict) -> str:
    text = description.lower()
    for category, words in rules.items():
        if any(w.lower() in text for w in words):
            return category
    return "uncategorised"


def mask(description: str) -> str:
    return LONG_NUMBER.sub("[number removed]", description)


def read_rows(text: str, cfg: dict) -> list:
    c = cfg["csv"]
    reader = csv.DictReader(io.StringIO(text), delimiter=c.get("delimiter", ","))
    headers = reader.fieldnames or []
    for col in (c["date_column"], c["description_column"], c["amount_column"]):
        if col not in headers:
            raise ValueError(f"CSV has no column '{col}'. Columns found: {headers}")
        if any(p.lower() in col.lower() for p in c.get("sensitive_patterns", [])):
            raise ValueError(f"'{col}' looks like an account or card field and cannot be imported")
    rows = []
    for r in reader:
        date = dt.datetime.strptime(r[c["date_column"]].strip(), c["date_format"]).date()
        rows.append({
            "date": date.isoformat(),
            "description": mask(r[c["description_column"]].strip()),
            "amount": parse_amount(r[c["amount_column"]], c.get("decimal_comma", False)),
        })
    return rows


def import_rows(stored: list, rows: list, source: str, rules: dict) -> tuple:
    known = {t["key"] for t in stored}
    seen = defaultdict(int)
    new = duplicate = 0
    for r in rows:
        base = f"{r['date']}|{r['description']}|{r['amount']}|{source}"
        seen[base] += 1  # two identical lines on one day are two transactions
        key = hashlib.sha1(f"{base}#{seen[base]}".encode()).hexdigest()
        if key in known:
            duplicate += 1
            continue
        stored.append({"key": key, "date": r["date"], "description": r["description"],
                       "amount": r["amount"], "category": categorise(r["description"], rules),
                       "source": source})
        known.add(key)
        new += 1
    return new, duplicate


def cmd_summary(cfg: dict, tx: list, month: str) -> str:
    spend = defaultdict(float)
    money_in = 0.0
    for t in tx:
        if not t["date"].startswith(month):
            continue
        if t["amount"] < 0:
            spend[t["category"]] += -t["amount"]
        else:
            money_in += t["amount"]
    budgets = cfg.get("budgets", {})
    cur = cfg.get("currency", "")
    lines = [f"Spending for {month} ({cur}):"]
    for cat, amount in sorted(spend.items(), key=lambda kv: -kv[1]):
        if cat in budgets:
            b = float(budgets[cat])
            left = f"over budget by {amount - b:,.2f}" if amount > b else f"{b - amount:,.2f} left"
            lines.append(f"- {cat}: {amount:,.2f} of {b:,.2f} ({left})")
        else:
            lines.append(f"- {cat}: {amount:,.2f}")
    for cat, b in budgets.items():
        if cat not in spend:
            lines.append(f"- {cat}: 0.00 of {float(b):,.2f} ({float(b):,.2f} left)")
    lines.append(f"Money in: {money_in:,.2f}")
    return "\n".join(lines)


def cmd_upcoming(cfg: dict, today: dt.date, days: int) -> str:
    due = []
    for bill in cfg.get("bills", []):
        for offset in range(days + 1):
            d = today + dt.timedelta(days=offset)
            if d.day == int(bill["day"]):
                due.append((d, bill))
                break
    if not due:
        return f"No bills due in the next {days} days."
    lines = [f"Bills due in the next {days} days (reminders only, I do not pay them):"]
    for d, bill in sorted(due, key=lambda x: x[0]):
        lines.append(f"- {d:%a %d %b}: {bill['name']} {float(bill['amount']):,.2f}")
    return "\n".join(lines)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(SKILL / "config.yaml"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    imp = sub.add_parser("import")
    imp.add_argument("--file", required=True)
    imp.add_argument("--source", default="bank")
    sm = sub.add_parser("summary")
    sm.add_argument("--month", default=dt.date.today().strftime("%Y-%m"))
    up = sub.add_parser("upcoming")
    up.add_argument("--days", type=int, default=7)
    up.add_argument("--today")
    args = ap.parse_args()

    try:
        cfg = load_cfg(Path(args.config))
        path = data_file(cfg)
        tx = load_tx(path)
        if args.cmd == "import":
            text = Path(args.file).expanduser().read_text(encoding="utf-8-sig")
            rows = read_rows(text, cfg)
            new, dup = import_rows(tx, rows, args.source, cfg.get("categories", {}))
            save_tx(path, tx)
            print(f"Imported {new} new transaction(s), skipped {dup} already on file.")
        elif args.cmd == "summary":
            print(cmd_summary(cfg, tx, args.month))
        else:
            today = dt.date.fromisoformat(args.today) if args.today else dt.date.today()
            print(cmd_upcoming(cfg, today, args.days))
    except (ValueError, KeyError, OSError, yaml.YAMLError) as e:
        print(f"Finance error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
