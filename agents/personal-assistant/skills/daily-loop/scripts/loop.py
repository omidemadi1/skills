#!/usr/bin/env python3
"""Daily loop for the personal assistant.

  loop.py plan [--date YYYY-MM-DD]             schedule open tasks, bring back overdue ones, print today
  loop.py checkin                              read the evening report (JSON on stdin) and log it
  loop.py prioritise --match TEXT --weight N   record a priority the user stated outright
  loop.py show                                 refresh Priorities, Context and USER.md, print priorities

Learned state (postponements, reasons, effort sizes, reschedule history, done log)
lives in data/signals.json.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

import yaml

from scheduler import schedule
from tasks_store import AreaTaskFile, TaskFile

SKILL = Path(__file__).resolve().parent.parent
USERMD_START = "<!-- daily-loop:start -->"
USERMD_END = "<!-- daily-loop:end -->"
PROJECT_STEP = 0.5
PROJECT_CAP = 5.0
POSTPONE_STEP = 0.5
POSTPONE_CAP = 2.0
FLAG_AFTER = 3
REASON_DAYS = 7
REASON_HINTS = {
    "blocked": "waiting on something else; kept out of the plan until you unblock it",
    "too_big": "too big for one sitting; split it into smaller steps",
    "unclear": "no clear next step yet; write the very next action",
    "not_important": "still matters? keep it or drop it",
    "forgot": "set a reminder time for it",
    "no_time": "needs a free slot; scheduled around your capacity",
}


# --- config and storage -------------------------------------------------------

def load_cfg(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def data_dir(cfg: dict) -> Path:
    d = Path(cfg.get("data_dir") or SKILL / "data").expanduser()
    d.mkdir(parents=True, exist_ok=True)
    return d


def make_store(cfg: dict):
    t = cfg["tasks"]
    if t.get("format", "flat") == "areas":
        return AreaTaskFile(t["file"])
    fields = {k: t[f"{k}_field"] for k in ("id", "title", "status", "priority", "due", "project")}
    return TaskFile(t["file"], fields)


def resolve_one(store, views: list, value) -> str | None:
    """Map an ID or an exact title (case-insensitive) to one task ID, or None."""
    text = str(value).strip()
    ids = {str(store.get(v, "id")) for v in views}
    if text in ids:
        return text
    matches = [str(store.get(v, "id")) for v in views
               if str(store.get(v, "title")).strip().lower() == text.lower()]
    return matches[0] if len(matches) == 1 else None


def is_open(store, cfg: dict, task: dict) -> bool:
    return store.get(task, "status") in cfg["tasks"]["open_values"]


def project_key(store, task: dict) -> str | None:
    """Area-qualified project name, so two projects both called MVP stay separate."""
    project = store.get(task, "project")
    if not project:
        return None
    area = task.get("area")
    return f"{area}/{project}" if area else str(project)


def due_date(store, task: dict) -> dt.date | None:
    due = store.get(task, "due")
    if not due:
        return None
    try:
        return dt.date.fromisoformat(str(due).strip().replace("/", "-")[:10])
    except ValueError:
        return None


def empty_signals() -> dict:
    return {"postponed": {}, "project_weight": {}, "stated_priorities": [],
            "last_checkin": None, "effort": {}, "reasons": {}, "reschedules": {},
            "done_log": {}, "activity": {}}


def load_signals(cfg: dict) -> dict:
    p = data_dir(cfg) / "signals.json"
    loaded = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    return {**empty_signals(), **loaded}


def save_signals(cfg: dict, sig: dict) -> None:
    (data_dir(cfg) / "signals.json").write_text(
        json.dumps(sig, ensure_ascii=False, indent=2), encoding="utf-8")


def set_stated(sig: dict, match: str, weight: float) -> None:
    for sp in sig["stated_priorities"]:
        if sp["match"].lower() == match.lower():
            sp["weight"] = weight
            return
    sig["stated_priorities"].append({"match": match, "weight": weight})


def effort_units(cfg: dict, sig: dict, task_id: str) -> float:
    size = sig["effort"].get(task_id, "medium")
    return float(cfg["planning"]["effort_units"].get(size, 2))


def capacity(cfg: dict, sig: dict, day: dt.date) -> float:
    """Effort units per day: learned from the last two weeks of check-ins, clamped."""
    p = cfg["planning"]
    recent = [units for d, units in sig["done_log"].items()
              if 0 <= (day - dt.date.fromisoformat(d)).days <= 14]
    if len(recent) < 3:
        return float(p["capacity_default"])
    average = sum(recent) / len(recent)
    return min(max(average * 1.2, float(p["capacity_min"])), float(p["capacity_max"]))


def active_reason(sig: dict, task_id: str, day: dt.date) -> dict | None:
    r = sig["reasons"].get(task_id)
    if not r:
        return None
    if r["reason"] == "blocked":
        return r  # blocked lasts until the user unblocks it
    age = (day - dt.date.fromisoformat(r["on"])).days
    return r if age <= REASON_DAYS else None


# --- ranking ------------------------------------------------------------------

def score(task: dict, store, cfg: dict, sig: dict, day: dt.date) -> float:
    p = cfg["plan"]
    s = float(p["priority_weights"].get(str(store.get(task, "priority") or "").lower(), 1))
    d = due_date(store, task)
    if d:
        days = (d - day).days
        if days < 0:
            # Overdue beats everything, and the longer overdue, the higher (up to +3).
            s += 8 + min(-days, 30) / 10
        elif days == 0:
            s += 6
        elif days <= 3:
            s += 3
    key = project_key(store, task)
    if key:
        s += sig["project_weight"].get(key, 0.0)
    tid = str(store.get(task, "id"))
    s += min(sig["postponed"].get(tid, 0) * POSTPONE_STEP, POSTPONE_CAP)
    haystack = f"{store.get(task, 'title') or ''} {key or ''}".lower()
    for sp in sig["stated_priorities"]:
        if sp["match"].lower() in haystack:
            s += float(sp["weight"])
    return s


def describe(store, task: dict) -> str:
    title = store.get(task, "title") or store.get(task, "id")
    key = project_key(store, task)
    due = store.get(task, "due")
    extras = [x for x in (key, f"due {due}" if due else None) if x]
    return f"{title} ({', '.join(extras)})" if extras else str(title)


def task_flags(store, sig: dict, task: dict, day: dt.date) -> list:
    tid = str(store.get(task, "id"))
    flags = []
    n = sig["postponed"].get(tid, 0)
    if n >= FLAG_AFTER:
        flags.append(f"postponed {n}x")
    r = active_reason(sig, tid, day)
    if r:
        flags.append(f"{r['reason'].replace('_', ' ')}: {REASON_HINTS.get(r['reason'], '')}")
    return flags


def _apply_due(store, tasks: list, moves: dict) -> list:
    for v in tasks:
        tid = str(store.get(v, "id"))
        if tid in moves:
            store.set(v, "due", moves[tid][1].isoformat())
    return tasks


# --- plan ---------------------------------------------------------------------

def cmd_plan(cfg: dict, day: dt.date) -> str:
    store = make_store(cfg)
    sig = load_signals(cfg)
    views = store.load()
    open_views = [v for v in views if is_open(store, cfg, v)]
    if not open_views:
        return f"Nothing open for {day:%a %d %b}. Add tasks in the bot, or tell me what to plan."

    ready, blocked = [], []
    for v in open_views:
        r = active_reason(sig, str(store.get(v, "id")), day)
        (blocked if r and r["reason"] == "blocked" else ready).append(v)

    ranked = sorted(ready, key=lambda v: score(v, store, cfg, sig, day), reverse=True)
    by_id = {str(store.get(v, "id")): v for v in open_views}
    cap = capacity(cfg, sig, day)
    horizon = int(cfg["planning"]["horizon_days"])
    items = [(str(store.get(v, "id")), due_date(store, v)) for v in ranked]
    placed, late, unplaced = schedule(items, day, lambda _d: cap,
                                      lambda tid: effort_units(cfg, sig, tid), horizon)

    # Overdue tasks that now have a slot move to that day, so they return to the program.
    moves = {}
    for tid, due in items:
        if due and due < day and tid in placed:
            moves[tid] = (due, placed[tid])
    if moves:
        store.update(lambda tasks: _apply_due(store, tasks, moves))
        for tid, (old, new) in moves.items():
            sig["reschedules"].setdefault(tid, []).append(
                {"from": old.isoformat(), "to": new.isoformat(), "on": day.isoformat()})
            store.set(by_id[tid], "due", new.isoformat())
        save_signals(cfg, sig)

    order = {str(store.get(v, "id")): i for i, v in enumerate(ranked)}
    today = sorted([tid for tid in placed if placed[tid] == day], key=lambda t: order[t])

    lines = [f"Plan for {day:%a %d %b} (about {cap:g} units of work):"]
    if today:
        for i, tid in enumerate(today, 1):
            v = by_id[tid]
            flags = task_flags(store, sig, v, day)
            suffix = f" — {'; '.join(flags)}" if flags else ""
            lines.append(f"{i}. {describe(store, v)}{suffix}")
    else:
        lines.append("Nothing scheduled for today.")

    if moves:
        lines += ["", f"Back from overdue ({len(moves)}):"]
        for t, (old, new) in list(moves.items())[:5]:
            lines.append(f"- {store.get(by_id[t], 'title')}: was due {old:%d %b}, now {new:%d %b}")
        if len(moves) > 5:
            lines.append(f"- and {len(moves) - 5} more, listed in the Plans note for {day.isoformat()}")

    needs = [(v, task_flags(store, sig, v, day)) for v in ranked]
    needs = [(v, f) for v, f in needs if f][:3]
    if needs:
        lines += ["", "Needs a decision:"]
        lines += [f"- {describe(store, v)}: {'; '.join(f)}" for v, f in needs]

    if blocked:
        lines += ["", f"Blocked, not scheduled: {', '.join(str(store.get(v, 'title')) for v in blocked)}"]
    if late:
        lines += ["", f"{len(late)} task(s) can't finish by their due date at this pace."]
    if unplaced:
        lines += ["", f"{len(unplaced)} task(s) don't fit in the next {horizon} days. "
                      "Tell me which to drop or defer."]

    # Week preview in the vault
    plans = Path(cfg["vault"]["path"]).expanduser() / cfg["vault"]["plans_folder"]
    plans.mkdir(parents=True, exist_ok=True)
    note = [f"# Plan for {day.isoformat()}", "", f"Capacity: {cap:g} units a day", ""]
    for offset in range(7):
        d = day + dt.timedelta(days=offset)
        day_ids = sorted([t for t in placed if placed[t] == d], key=lambda t: order[t])
        note.append(f"## {d.isoformat()}")
        note += [f"- [ ] {describe(store, by_id[t])}" for t in day_ids] or ["- nothing scheduled"]
        note.append("")
    (plans / f"{day.isoformat()}.md").write_text("\n".join(note) + "\n", encoding="utf-8")

    return "\n".join(lines)


# --- check-in -----------------------------------------------------------------

def write_daily(cfg: dict, day: dt.date, payload: dict, done_names: list,
                not_names: list, reason_lines: list) -> Path:
    folder = Path(cfg["vault"]["path"]).expanduser() / cfg["vault"]["daily_folder"]
    folder.mkdir(parents=True, exist_ok=True)
    lines = ["---", "type: daily-checkin", f"date: {day.isoformat()}",
             f"energy: {payload.get('energy', '')}", "tags: [daily]", "---", "", "## Done"]
    lines += [f"- {n}" for n in done_names] or ["- nothing logged"]
    lines += ["", "## Carried over"] + ([f"- {n}" for n in not_names] or ["- nothing"])
    lines += ["", "## Why"] + (reason_lines or ["- nothing recorded"])
    lines += ["", "## Notes", str(payload.get("notes", "")).strip() or "-"]
    note = folder / f"{day.isoformat()}.md"
    note.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return note


def cmd_checkin(cfg: dict, payload: dict) -> str:
    day = dt.date.fromisoformat(payload.get("date") or dt.date.today().isoformat())
    sig = load_signals(cfg)
    if sig.get("last_checkin") == day.isoformat():
        return "Today's check-in is already logged, so I left it as it is."

    store = make_store(cfg)
    views = store.load()
    by_id = {str(store.get(v, "id")): v for v in views}
    unmatched, problems = [], []

    def resolve_list(values) -> list:
        ids = []
        for value in values:
            tid = resolve_one(store, views, value)
            (ids if tid else unmatched).append(tid or str(value))
        return ids

    done = set(resolve_list(payload.get("done", [])))
    not_done = set(resolve_list(payload.get("not_done", [])))
    unblock = resolve_list(payload.get("unblocked", []))

    for key, size in (payload.get("effort") or {}).items():
        tid = resolve_one(store, views, key)
        if tid is None:
            unmatched.append(str(key))
        elif size not in cfg["planning"]["effort_units"]:
            problems.append(f"unknown size '{size}' for {key}")
        else:
            sig["effort"][tid] = size

    reason_lines = []
    for key, info in (payload.get("reasons") or {}).items():
        tid = resolve_one(store, views, key)
        reason = str((info or {}).get("reason", ""))
        if tid is None:
            unmatched.append(str(key))
        elif reason not in REASON_HINTS:
            problems.append(f"unknown reason '{reason}' for {key}")
        else:
            note = str(info.get("note", "")).strip()
            sig["reasons"][tid] = {"reason": reason, "note": note, "on": day.isoformat()}
            title = str(store.get(by_id[tid], "title"))
            reason_lines.append(f"- {title}: {reason.replace('_', ' ')}" + (f" — {note}" if note else ""))

    for tid in unblock:
        if sig["reasons"].get(tid, {}).get("reason") == "blocked":
            sig["reasons"].pop(tid, None)

    done_value = cfg["tasks"]["done_value"]

    def mark_done(tasks: list) -> list:
        for t in tasks:
            if str(store.get(t, "id")) in done:
                store.set(t, "status", done_value)
        return tasks

    store.update(mark_done)

    units_done = 0.0
    for tid in done:
        v = by_id[tid]
        key = project_key(store, v)
        if key:
            sig["project_weight"][key] = min(sig["project_weight"].get(key, 0.0) + PROJECT_STEP,
                                             PROJECT_CAP)
            sig["activity"][key] = day.isoformat()
        sig["postponed"].pop(tid, None)
        sig["reasons"].pop(tid, None)
        units_done += effort_units(cfg, sig, tid)
    sig["done_log"][day.isoformat()] = units_done

    for tid in not_done:
        sig["postponed"][tid] = sig["postponed"].get(tid, 0) + 1

    for sp in payload.get("stated_priorities", []):
        set_stated(sig, str(sp["match"]), float(sp.get("weight", 3)))

    sig["last_checkin"] = day.isoformat()
    save_signals(cfg, sig)

    write_daily(cfg, day, payload,
                [str(store.get(by_id[t], "title")) for t in done],
                [str(store.get(by_id[t], "title")) for t in not_done],
                reason_lines)
    refresh_views(cfg, sig, store, day)

    reply = (f"Logged {len(done)} done and {len(not_done)} carried over. "
             f"Your plan comes at {cfg['schedule']['plan_time']}.")
    if unmatched:
        reply += " Could not match: " + "; ".join(unmatched) + "."
    if problems:
        reply += " Not saved: " + "; ".join(problems) + "."
    return reply


# --- priorities, context and USER.md -------------------------------------------

def cmd_prioritise(cfg: dict, match: str, weight: float) -> str:
    sig = load_signals(cfg)
    set_stated(sig, match, weight)
    save_signals(cfg, sig)
    refresh_views(cfg, sig, make_store(cfg), dt.date.today())
    return f"Noted: '{match}' is a priority (weight {weight:g})."


def cmd_show(cfg: dict) -> str:
    sig = load_signals(cfg)
    refresh_views(cfg, sig, make_store(cfg), dt.date.today())
    return render_priorities(sig)


def render_priorities(sig: dict) -> str:
    lines = ["# Priorities", "", "## Stated by you"]
    lines += [f"- [stated] {s['match']} (weight {float(s['weight']):g})"
              for s in sig["stated_priorities"]] or ["- none yet"]
    lines += ["", "## Inferred from check-ins (correct me if wrong)"]
    inferred = [(p, w) for p, w in sorted(sig["project_weight"].items(), key=lambda kv: -kv[1])
                if w != 0]
    lines += [f"- [inferred] {p} (weight {w:+.1f})" for p, w in inferred] or ["- none yet"]
    return "\n".join(lines) + "\n"


def render_context(cfg: dict, store, views: list, sig: dict, day: dt.date) -> str:
    by_id = {str(store.get(v, "id")): v for v in views}
    groups: dict = {}
    for v in views:
        key = project_key(store, v) or "(no project)"
        g = groups.setdefault(key, {"open": 0, "overdue": 0, "blocked": 0})
        if is_open(store, cfg, v):
            g["open"] += 1
            d = due_date(store, v)
            if d and d < day:
                g["overdue"] += 1
            r = active_reason(sig, str(store.get(v, "id")), day)
            if r and r["reason"] == "blocked":
                g["blocked"] += 1

    def last_done(key: str) -> str:
        return sig["activity"].get(key, "")

    lines = ["# Context", f"Updated {day.isoformat()}", "", "## Current focus (you told me)"]
    stated = sorted(sig["stated_priorities"], key=lambda s: -float(s["weight"]))
    lines += [f"- {s['match']}" for s in stated] or ["- not set yet. Ask at the weekly review."]
    lines += ["", "## Projects, most recently worked on first"]
    for key in sorted(groups, key=last_done, reverse=True):
        g = groups[key]
        lines.append(f"- {key}: {g['open']} open, {g['overdue']} overdue, "
                     f"{g['blocked']} blocked, last done {last_done(key) or 'never'}")
    lines += ["", "## Why things slipped (recent)"]
    recent = sorted(sig["reasons"].items(), key=lambda kv: kv[1]["on"], reverse=True)[:10]
    for tid, r in recent:
        title = str(store.get(by_id[tid], "title")) if tid in by_id else tid
        note = f" — {r['note']}" if r.get("note") else ""
        lines.append(f"- {r['on']} {title}: {r['reason'].replace('_', ' ')}{note}")
    if not recent:
        lines.append("- nothing recorded yet")
    lines += ["", "## Capacity",
              f"- about {capacity(cfg, sig, day):g} effort units a day, learned from your check-ins"]
    return "\n".join(lines) + "\n"


def refresh_views(cfg: dict, sig: dict, store, day: dt.date) -> None:
    vault = Path(cfg["vault"]["path"]).expanduser()
    vault.mkdir(parents=True, exist_ok=True)
    (vault / cfg["vault"]["priorities_note"]).write_text(render_priorities(sig), encoding="utf-8")
    context_name = cfg["vault"].get("context_note", "Context.md")
    (vault / context_name).write_text(
        render_context(cfg, store, store.load(), sig, day), encoding="utf-8")
    sync_usermd(cfg, sig)


def top_priorities(sig: dict, n: int = 3) -> list:
    stated = [s["match"] for s in sorted(sig["stated_priorities"],
                                         key=lambda s: -float(s["weight"]))]
    inferred = [f"{p} (inferred)" for p, w in sorted(sig["project_weight"].items(),
                                                     key=lambda kv: -kv[1]) if w > 0]
    return (stated + inferred)[:n]


def sync_usermd(cfg: dict, sig: dict) -> int:
    """Rewrite only the daily-loop block in USER.md. Refuses to exceed the char limit."""
    path = Path(cfg["usermd"]["path"]).expanduser()
    limit = int(cfg["usermd"]["char_limit"])
    top = top_priorities(sig)
    block = "\n".join([
        USERMD_START,
        f"Top priorities: {'; '.join(top) if top else 'not learned yet'}.",
        f"Check-in {cfg['schedule']['checkin_time']}, plan {cfg['schedule']['plan_time']}.",
        USERMD_END,
    ])
    existing = path.read_text(encoding="utf-8") if path.exists() else ""
    if USERMD_START in existing and USERMD_END in existing:
        head, rest = existing.split(USERMD_START, 1)
        _, tail = rest.split(USERMD_END, 1)
        new = head + block + tail
    else:
        new = (existing.rstrip() + "\n\n" if existing.strip() else "") + block + "\n"
    if len(new) > limit:
        raise SystemExit(f"USER.md would be {len(new)} characters, over the {limit} limit. "
                         "Prune other entries first.")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(new, encoding="utf-8")
    return len(new)


# --- entry point --------------------------------------------------------------

def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(SKILL / "config.yaml"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan").add_argument("--date")
    sub.add_parser("checkin")
    pr = sub.add_parser("prioritise")
    pr.add_argument("--match", required=True)
    pr.add_argument("--weight", type=float, default=3)
    sub.add_parser("show")
    args = ap.parse_args()

    try:
        cfg = load_cfg(Path(args.config))
        if args.cmd == "plan":
            day = dt.date.fromisoformat(args.date) if args.date else dt.date.today()
            print(cmd_plan(cfg, day))
        elif args.cmd == "checkin":
            print(cmd_checkin(cfg, json.load(sys.stdin)))
        elif args.cmd == "prioritise":
            print(cmd_prioritise(cfg, args.match, args.weight))
        elif args.cmd == "show":
            print(cmd_show(cfg))
    except SystemExit as e:
        print(e, file=sys.stderr)
        return 1
    except (ValueError, KeyError, OSError) as e:
        print(f"Daily loop error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
