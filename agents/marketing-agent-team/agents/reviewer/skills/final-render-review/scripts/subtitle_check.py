#!/usr/bin/env python3
"""Check an SRT subtitle file for timing and reading-speed problems.

Usage: subtitle_check.py <file.srt> [--max-cps 17] [--min-duration 0.7]
Exit 0 when no problems are found, 1 otherwise.
"""
import argparse
import re
import sys

TIME_RE = re.compile(r"(\d{2}):(\d{2}):(\d{2}),(\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2}),(\d{3})")


def to_seconds(h, m, s, ms):
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def parse_srt(text):
    """Return a list of cues: dict(index, start, end, text). Raises ValueError on malformed blocks."""
    cues = []
    blocks = re.split(r"\r?\n\r?\n", text.strip())
    for block in blocks:
        lines = [ln for ln in block.splitlines() if ln.strip()]
        if not lines:
            continue
        if len(lines) < 2:
            raise ValueError(f"malformed cue block: {block[:40]!r}")
        match = TIME_RE.search(lines[1] if lines[0].strip().isdigit() else lines[0])
        if not match:
            raise ValueError(f"missing timing line in block: {block[:40]!r}")
        g = match.groups()
        start = to_seconds(*g[0:4])
        end = to_seconds(*g[4:8])
        body = "\n".join(lines[2:] if lines[0].strip().isdigit() else lines[1:])
        cues.append({"index": len(cues) + 1, "start": start, "end": end, "text": body})
    return cues


def check(cues, max_cps=17.0, min_duration=0.7):
    problems = []
    for i, cue in enumerate(cues):
        duration = cue["end"] - cue["start"]
        if duration <= 0:
            problems.append((cue["index"], "end time is not after start time"))
            continue
        if duration < min_duration:
            problems.append((cue["index"], f"cue lasts {duration:.2f}s, below {min_duration}s"))
        chars = len(re.sub(r"\s", "", cue["text"]))
        cps = chars / duration
        if cps > max_cps:
            problems.append((cue["index"], f"reading speed {cps:.1f} characters per second, above {max_cps}"))
        if i > 0 and cue["start"] < cues[i - 1]["end"]:
            problems.append((cue["index"], f"overlaps cue {cues[i - 1]['index']}"))
    return problems


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file")
    parser.add_argument("--max-cps", type=float, default=17.0)
    parser.add_argument("--min-duration", type=float, default=0.7)
    args = parser.parse_args(argv)
    with open(args.file, encoding="utf-8") as fh:
        try:
            cues = parse_srt(fh.read())
        except ValueError as exc:
            print(f"ERROR: {exc}")
            return 1
    problems = check(cues, args.max_cps, args.min_duration)
    for index, message in problems:
        print(f"cue {index}: {message}")
    if problems:
        return 1
    print(f"{len(cues)} cues, no problems")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
