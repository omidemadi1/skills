#!/usr/bin/env python3
"""Portfolio arithmetic: value, allocation, and drift from target. This is not investment advice.

  portfolio.py report [--file PATH]

Reads a holdings CSV (symbol, quantity, price) and reports what the holdings are worth,
how they are split across asset classes, and how far each class is from its target.
Stores nothing. The file is read each time.
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

import yaml

SKILL = Path(__file__).resolve().parent.parent


def load_cfg(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def read_holdings(text: str) -> list:
    reader = csv.DictReader(text.splitlines())
    needed = {"symbol", "quantity", "price"}
    if not reader.fieldnames or not needed.issubset({h.strip().lower() for h in reader.fieldnames}):
        raise ValueError("holdings CSV needs columns: symbol, quantity, price")
    rows = []
    for r in reader:
        r = {k.strip().lower(): (v or "").strip() for k, v in r.items() if k}
        rows.append({"symbol": r["symbol"].upper(),
                     "value": float(r["quantity"]) * float(r["price"])})
    return rows


def report(cfg: dict, holdings: list) -> str:
    classes = cfg.get("asset_classes", {})
    targets = cfg.get("targets", {})
    threshold = float(cfg.get("drift_threshold", 0.05))
    unknown = sorted({h["symbol"] for h in holdings if h["symbol"] not in classes})
    total = sum(h["value"] for h in holdings)
    if total <= 0:
        return "No holdings with value found."

    by_class = defaultdict(float)
    for h in holdings:
        by_class[classes.get(h["symbol"], "unclassified")] += h["value"]

    cur = cfg.get("currency", "")
    lines = [f"Total value: {total:,.2f} {cur}", "", "Allocation against target:"]
    for name in sorted(set(by_class) | set(targets)):
        value = by_class.get(name, 0.0)
        share = value / total
        target = float(targets.get(name, 0.0))
        drift = share - target
        flag = "  <- outside the drift threshold" if abs(drift) > threshold and name in targets else ""
        lines.append(f"- {name}: {share:.1%} (target {target:.0%}, {drift:+.1%}){flag}")
        if name in targets and abs(drift) > threshold:
            amount = target * total - value
            direction = "add" if amount > 0 else "reduce by"
            lines.append(f"    to reach target: {direction} about {abs(amount):,.2f} {cur}")
    if unknown:
        lines += ["", f"Not in asset_classes (counted as unclassified): {', '.join(unknown)}"]
    lines += ["", "This is arithmetic from your holdings file, not advice on what to buy or sell."]
    return "\n".join(lines)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(SKILL / "config.yaml"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    rp = sub.add_parser("report")
    rp.add_argument("--file")
    args = ap.parse_args()
    try:
        cfg = load_cfg(Path(args.config))
        path = Path(args.file or cfg["holdings_file"]).expanduser()
        holdings = read_holdings(path.read_text(encoding="utf-8-sig"))
        print(report(cfg, holdings))
    except (ValueError, KeyError, OSError, yaml.YAMLError) as e:
        print(f"Portfolio error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
