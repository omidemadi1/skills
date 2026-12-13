#!/usr/bin/env python3
"""Language-independent near-duplicate check for ideas.

Usage:
    dedup.py check --candidate TEXT --threshold 0.5 --db STORE_DB
    dedup.py compare --a TEXT --b TEXT
"""
import argparse
import re
import sqlite3
import sys
import unicodedata

CJK_RE = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af]+")


def normalize(text):
    text = unicodedata.normalize("NFKC", text).casefold()
    # Drop punctuation and symbols. Keep letters, digits, and marks.
    return "".join(" " if unicodedata.category(ch).startswith(("P", "S", "Z")) else ch for ch in text)


def tokens(text):
    """Word tokens, plus character bigrams for CJK runs that have no spaces."""
    norm = normalize(text)
    result = set(re.findall(r"\w+", norm))
    for run in CJK_RE.findall(norm):
        if len(run) == 1:
            result.add(run)
        else:
            result.update(run[i:i + 2] for i in range(len(run) - 1))
    return result


def similarity(a, b):
    ta, tb = tokens(a), tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def find_duplicates(candidate, existing, threshold):
    """existing: list of (id, text). Returns [(id, score)] at or above threshold, best first."""
    matches = []
    for item_id, text in existing:
        score = similarity(candidate, text)
        if score >= threshold:
            matches.append((item_id, round(score, 3)))
    return sorted(matches, key=lambda m: m[1], reverse=True)


def load_existing(db_path):
    conn = sqlite3.connect(db_path)
    try:
        rows = conn.execute(
            "SELECT id, thesis || ' ' || COALESCE(hook, '') FROM ideas"
        ).fetchall()
    finally:
        conn.close()
    return rows


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--candidate", required=True)
    c.add_argument("--threshold", type=float, required=True)
    c.add_argument("--db", required=True)
    m = sub.add_parser("compare")
    m.add_argument("--a", required=True)
    m.add_argument("--b", required=True)
    args = parser.parse_args(argv)

    if args.cmd == "compare":
        print(round(similarity(args.a, args.b), 3))
        return 0
    matches = find_duplicates(args.candidate, load_existing(args.db), args.threshold)
    if not matches:
        print("no duplicate")
        return 0
    for item_id, score in matches:
        print(f"duplicate of idea {item_id} (score {score})")
    return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
