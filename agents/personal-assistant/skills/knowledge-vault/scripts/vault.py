#!/usr/bin/env python3
"""Obsidian vault helper: projects, logs, next steps, ideas, search and idea resurfacing.

  vault.py project-new --name NAME
  vault.py log --project NAME --text TEXT
  vault.py next --project NAME --text TEXT        replaces the Next step section
  vault.py idea --text TEXT [--tags a,b]
  vault.py resurface [--days 30]                  the oldest open idea that has waited long enough
  vault.py search --query TEXT
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

import yaml

SKILL = Path(__file__).resolve().parent.parent
TEMPLATE = """# {name}

## Goal

## Status
Active

## Log

## Next step

## Open questions

## Related ideas
"""


def load_cfg(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def vault_root(cfg: dict) -> Path:
    return Path(cfg["vault"]["path"]).expanduser()


def project_path(cfg: dict, name: str) -> Path:
    clean = name.strip()
    if not clean or "/" in clean or clean.startswith("."):
        raise ValueError("project name must be a plain name")
    return vault_root(cfg) / cfg["vault"]["projects_folder"] / f"{clean}.md"


def section_bounds(text: str, heading: str) -> tuple:
    """Return (start, end) character offsets of the body under '## heading'."""
    m = re.search(rf"^## {re.escape(heading)}\n", text, re.M)
    if not m:
        raise ValueError(f"no '## {heading}' section in this note")
    start = m.end()
    nxt = re.search(r"^## ", text[start:], re.M)
    end = start + nxt.start() if nxt else len(text)
    return start, end


def append_to_section(text: str, heading: str, line: str) -> str:
    start, end = section_bounds(text, heading)
    body = text[start:end].rstrip("\n")
    new_body = (body + "\n" if body else "") + line + "\n\n"
    return text[:start] + new_body + text[end:]


def replace_section(text: str, heading: str, body: str) -> str:
    start, end = section_bounds(text, heading)
    return text[:start] + body.strip() + "\n\n" + text[end:]


def new_project(cfg: dict, name: str) -> Path:
    path = project_path(cfg, name)
    if path.exists():
        raise ValueError(f"project '{name}' already exists")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(TEMPLATE.format(name=name.strip()), encoding="utf-8")
    return path


def log(cfg: dict, name: str, text: str, today: dt.date) -> Path:
    path = project_path(cfg, name)
    body = path.read_text(encoding="utf-8")
    path.write_text(append_to_section(body, "Log", f"- {today.isoformat()}: {text.strip()}"), encoding="utf-8")
    return path


def set_next(cfg: dict, name: str, text: str) -> Path:
    path = project_path(cfg, name)
    body = path.read_text(encoding="utf-8")
    path.write_text(replace_section(body, "Next step", text.strip()), encoding="utf-8")
    return path


def add_idea(cfg: dict, text: str, tags: list, today: dt.date) -> Path:
    path = vault_root(cfg) / cfg["vault"]["ideas_file"]
    path.parent.mkdir(parents=True, exist_ok=True)
    tag_text = " ".join(f"#{t.strip().lstrip('#')}" for t in tags if t.strip())
    line = f"- [ ] {today.isoformat()} {text.strip()} {tag_text}".rstrip()
    with path.open("a", encoding="utf-8") as f:
        f.write(line + "\n")
    return path


def resurface(cfg: dict, today: dt.date, days: int) -> str:
    path = vault_root(cfg) / cfg["vault"]["ideas_file"]
    if not path.exists():
        return "No ideas yet."
    pattern = re.compile(r"^- \[ \] (\d{4}-\d{2}-\d{2}) (.*)$")
    old = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = pattern.match(line)
        if m and (today - dt.date.fromisoformat(m.group(1))).days >= days:
            old.append((m.group(1), m.group(2)))
    if not old:
        return f"No open idea has waited {days} days yet."
    date, text = sorted(old)[0]
    return f"An idea from {date} is still open: {text}. Build it, park it, or drop it?"


def search(cfg: dict, query: str) -> str:
    hits = []
    for md in sorted(vault_root(cfg).rglob("*.md")):
        if ".obsidian" in md.parts:
            continue
        for n, line in enumerate(md.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if query.lower() in line.lower():
                hits.append(f"{md.relative_to(vault_root(cfg))}:{n}: {line.strip()[:160]}")
                if len(hits) == 10:
                    return "\n".join(hits) + "\n(first 10 matches)"
    return "\n".join(hits) if hits else f"Nothing found for '{query}'."


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(SKILL / "config.yaml"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("project-new").add_argument("--name", required=True)
    lg = sub.add_parser("log")
    lg.add_argument("--project", required=True)
    lg.add_argument("--text", required=True)
    nx = sub.add_parser("next")
    nx.add_argument("--project", required=True)
    nx.add_argument("--text", required=True)
    idea = sub.add_parser("idea")
    idea.add_argument("--text", required=True)
    idea.add_argument("--tags", default="")
    rs = sub.add_parser("resurface")
    rs.add_argument("--days", type=int, default=30)
    sr = sub.add_parser("search")
    sr.add_argument("--query", required=True)
    args = ap.parse_args()
    today = dt.date.today()
    try:
        cfg = load_cfg(Path(args.config))
        if args.cmd == "project-new":
            print(f"Created {new_project(cfg, args.name).name}.")
        elif args.cmd == "log":
            log(cfg, args.project, args.text, today)
            print(f"Logged for {args.project}.")
        elif args.cmd == "next":
            set_next(cfg, args.project, args.text)
            print(f"Next step for {args.project} is now: {args.text.strip()}")
        elif args.cmd == "idea":
            add_idea(cfg, args.text, args.tags.split(","), today)
            print("Idea saved.")
        elif args.cmd == "resurface":
            print(resurface(cfg, today, args.days))
        else:
            print(search(cfg, args.query))
    except (ValueError, OSError, KeyError, yaml.YAMLError) as e:
        print(f"Vault error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
