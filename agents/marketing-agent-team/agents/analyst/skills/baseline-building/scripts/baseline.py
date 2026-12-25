#!/usr/bin/env python3
"""Compute per-account view baselines and flag outlier posts.

Usage:
    baseline.py compute --input views.json [--min-samples 5] [--outlier-ratio 10]
    baseline.py flag --input views.json --baselines baselines.json [--outlier-ratio 10]
"""
import argparse
import json
import statistics
import sys


def compute_baselines(rows, min_samples=5, seed=None):
    """rows: list of {account, views}. seed: optional {account: median} used when history is short."""
    by_account = {}
    for row in rows:
        views = row.get("views")
        if views is None:
            continue
        by_account.setdefault(row["account"], []).append(float(views))
    result = {}
    for account, values in by_account.items():
        median = statistics.median(values)
        reliable = len(values) >= min_samples
        result[account] = {"median": median, "samples": len(values), "reliable": reliable}
    for account, median in (seed or {}).items():
        if account not in result or not result[account]["reliable"]:
            result[account] = {"median": float(median), "samples": 0, "reliable": True, "source": "seed"}
    return result


def flag_outliers(rows, baselines, outlier_ratio=10.0):
    """Return rows whose views are at least outlier_ratio times their reliable baseline."""
    flagged = []
    for row in rows:
        base = baselines.get(row["account"])
        views = row.get("views")
        if not base or not base.get("reliable") or views is None or base["median"] <= 0:
            continue
        ratio = float(views) / base["median"]
        if ratio >= outlier_ratio:
            flagged.append({"post_id": row.get("post_id"), "account": row["account"], "ratio": round(ratio, 2)})
    return flagged


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("compute")
    c.add_argument("--input", required=True)
    c.add_argument("--min-samples", type=int, default=5)
    c.add_argument("--outlier-ratio", type=float, default=10.0)
    f = sub.add_parser("flag")
    f.add_argument("--input", required=True)
    f.add_argument("--baselines", required=True)
    f.add_argument("--outlier-ratio", type=float, default=10.0)
    args = parser.parse_args(argv)
    with open(args.input, encoding="utf-8") as fh:
        rows = json.load(fh)
    if args.cmd == "compute":
        print(json.dumps(compute_baselines(rows, args.min_samples), indent=2, sort_keys=True))
    else:
        with open(args.baselines, encoding="utf-8") as fh:
            baselines = json.load(fh)
        print(json.dumps(flag_outliers(rows, baselines, args.outlier_ratio), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
