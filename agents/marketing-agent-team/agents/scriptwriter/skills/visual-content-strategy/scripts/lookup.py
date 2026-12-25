#!/usr/bin/env python3
"""
Fast zero-dependency lookup tool for the visual-content-strategy skill.
Searches references/catalog.json and prints only matching Framework IDs + paths (~200-600 tokens)
so the agent never loads massive reference tables into context.

Usage:
  python3 scripts/lookup.py "tiered pricing DM"
  python3 scripts/lookup.py "invisalign" --limit 5
  python3 scripts/lookup.py --pillar 04b --limit 10
  python3 scripts/lookup.py --id CNV-001
  python3 scripts/lookup.py --cluster "3-Tier Hook Escalation Ladder"
  python3 scripts/lookup.py --ap AP-01 --limit 8
  python3 scripts/lookup.py --list-pillars
"""
import argparse
import json
import os
import re
import sys

SKILL_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG_PATH = os.path.join(SKILL_ROOT, "references", "catalog.json")


def load_catalog():
    with open(CATALOG_PATH, encoding="utf-8") as f:
        return json.load(f)


def score_entry(entry, terms):
    title_l = entry["title"].lower()
    blob_l = entry["search_blob"]
    summary_l = entry["summary"].lower()
    score = 0
    for t in terms:
        if t in title_l:
            score += 5
        elif t in blob_l:
            score += 2
        elif t in summary_l:
            score += 1
    return score


def main():
    p = argparse.ArgumentParser(description="Search visual-content-strategy frameworks.")
    p.add_argument("query", nargs="*", help="Keywords to search (e.g. 'pricing DM', 'near miss hook')")
    p.add_argument("--pillar", help="Filter by pillar code (e.g. 01a, 02b, 04b, 05)")
    p.add_argument("--id", help="Exact Framework ID lookup (e.g. CNV-001)")
    p.add_argument("--cluster", help="Filter by variant cluster substring")
    p.add_argument("--ap", help="Filter by anti-pattern code (e.g. AP-01)")
    p.add_argument("--creator", help="Filter by creator (mmahdi.mirzaei or ameliagonzamonte)")
    p.add_argument("--limit", type=int, default=8, help="Max results to return (default: 8)")
    p.add_argument("--list-pillars", action="store_true", help="List available pillar codes and counts")
    args = p.parse_args()

    cat = load_catalog()

    if args.list_pillars:
        counts = {}
        for e in cat:
            key = (e["pillar"], e["pillar_slug"])
            counts[key] = counts.get(key, 0) + 1
        print(f"Total frameworks: {len(cat)}")
        for (code, slug), cnt in sorted(counts.items()):
            print(f"  {code}  {slug:34s}  {cnt:3d} frameworks")
        return

    if args.id:
        target = args.id.strip().upper()
        matches = [e for e in cat if e["id"] == target]
    else:
        matches = cat
        if args.pillar:
            matches = [e for e in matches if e["pillar"].lower() == args.pillar.lower()]
        if args.cluster:
            cl = args.cluster.lower()
            matches = [e for e in matches if cl in e["variant_cluster"].lower()]
        if args.ap:
            ap = args.ap.upper()
            matches = [e for e in matches if e["ap_code"] == ap]
        if args.creator:
            cr = args.creator.lower()
            matches = [e for e in matches if cr in e["creator"].lower()]

        query_str = " ".join(args.query).strip().lower()
        if query_str:
            terms = [t for t in re.split(r"[^a-z0-9@]+", query_str) if len(t) >= 2]
            scored = []
            for e in matches:
                sc = score_entry(e, terms)
                if sc > 0:
                    scored.append((sc, e))
            if not scored:
                # Lightweight full-text fallback inside atomic framework files (zero context cost)
                for e in matches:
                    fpath = os.path.join(SKILL_ROOT, e["path"])
                    if os.path.exists(fpath):
                        body = open(fpath, encoding="utf-8").read().lower()
                        sc = sum(1 for t in terms if t in body)
                        if sc > 0:
                            scored.append((sc, e))
            scored.sort(key=lambda x: (-x[0], x[1]["id"]))
            matches = [e for _, e in scored]

    matches = matches[: args.limit]
    if not matches:
        print("No matching frameworks found. Try broader keywords or --list-pillars.")
        sys.exit(0)

    print(f"Showing {len(matches)} match(es):")
    for e in matches:
        vc = f" | cluster: {e['variant_cluster']}" if e["variant_cluster"] else ""
        hs = f" | handles: {', '.join(e['handles'][:4])}" if e["handles"] else ""
        print(f"- {e['id']} | {e['title']} (~{e['tokens_est']} tok) | {e['path']}")
        print(f"  trigger: {e['trigger']} | ap: {e['ap_code']}{vc}{hs}")
        if e["summary"]:
            print(f"  summary: {e['summary']}")


if __name__ == "__main__":
    main()
