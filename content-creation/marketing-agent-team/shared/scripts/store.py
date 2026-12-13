#!/usr/bin/env python3
"""Content store for one project (SQLite, standard library only).

CLI:
    store.py init <db>
    store.py add-task <db> --agent NAME --action TEXT --reason TEXT --materials TEXT [--deadline TEXT] [--return-path TEXT]
    store.py list-tasks <db> [--status open|done|cancelled]
    store.py complete-task <db> <task_id>
"""
import argparse
import pathlib
import sqlite3
import sys

SCHEMA_PATH = pathlib.Path(__file__).resolve().parents[1] / "schemas" / "store.sql"
AGENTS = {"trend-scout", "scriptwriter", "reviewer", "video-producer", "distribution", "analyst"}


class StoreError(ValueError):
    pass


def connect(db_path):
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path):
    db_path = pathlib.Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = connect(db_path)
    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    conn.commit()
    return conn


def add_task(conn, agent, action, reason, materials, deadline=None, return_path=None):
    """Create a task for the project owner. Every task needs an action, a reason, and materials."""
    if agent not in AGENTS:
        raise StoreError(f"unknown agent: {agent}")
    for name, value in (("action", action), ("reason", reason), ("materials", materials)):
        if not value or not str(value).strip():
            raise StoreError(f"task {name} is required")
    if return_path:
        materials = f"{materials}\n\nReturn path: {return_path}"
    cur = conn.execute(
        "INSERT INTO tasks (agent, action, reason, materials, deadline) VALUES (?, ?, ?, ?, ?)",
        (agent, action.strip(), reason.strip(), materials.strip(), deadline),
    )
    conn.commit()
    return cur.lastrowid


def list_tasks(conn, status="open"):
    rows = conn.execute(
        "SELECT * FROM tasks WHERE status = ? ORDER BY created_at, id", (status,)
    ).fetchall()
    return [dict(r) for r in rows]


def complete_task(conn, task_id):
    cur = conn.execute(
        "UPDATE tasks SET status = 'done', completed_at = datetime('now') WHERE id = ? AND status = 'open'",
        (task_id,),
    )
    conn.commit()
    if cur.rowcount == 0:
        raise StoreError(f"no open task with id {task_id}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init")
    p.add_argument("db")

    p = sub.add_parser("add-task")
    p.add_argument("db")
    p.add_argument("--agent", required=True)
    p.add_argument("--action", required=True)
    p.add_argument("--reason", required=True)
    p.add_argument("--materials", required=True)
    p.add_argument("--deadline")
    p.add_argument("--return-path")

    p = sub.add_parser("list-tasks")
    p.add_argument("db")
    p.add_argument("--status", default="open", choices=["open", "done", "cancelled"])

    p = sub.add_parser("complete-task")
    p.add_argument("db")
    p.add_argument("task_id", type=int)

    args = parser.parse_args(argv)
    try:
        if args.cmd == "init":
            init_db(args.db)
            print(f"initialized {args.db}")
        else:
            conn = connect(args.db)
            if args.cmd == "add-task":
                task_id = add_task(conn, args.agent, args.action, args.reason, args.materials,
                                   args.deadline, args.return_path)
                print(task_id)
            elif args.cmd == "list-tasks":
                for t in list_tasks(conn, args.status):
                    print(f"[{t['id']}] {t['agent']}: {t['action']} (deadline: {t['deadline'] or 'none'})")
            elif args.cmd == "complete-task":
                complete_task(conn, args.task_id)
                print(f"completed task {args.task_id}")
    except (StoreError, sqlite3.Error) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
