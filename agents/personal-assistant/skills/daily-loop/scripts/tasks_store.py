"""Safe read and write for the Telegram task bot's JSON file.

The agent and the bot both use this same locking, so neither can overwrite
the other's changes. Accepts a top-level list of tasks or {"tasks": [...]}.
Other keys in the file are kept as they are.
"""
from __future__ import annotations

import datetime
import fcntl
import json
import os
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path


class TaskFile:
    def __init__(self, path, fields: dict):
        # fields maps logical names (id, title, status...) to the JSON keys in the file.
        self.path = Path(path).expanduser()
        self.fields = fields

    def get(self, task: dict, logical: str):
        return task.get(self.fields[logical])

    def set(self, task: dict, logical: str, value) -> None:
        task[self.fields[logical]] = value

    def load(self) -> list:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._locked():
            return self._tasks_of(self._read_raw())

    def update(self, mutate) -> list:
        """Apply mutate(tasks) -> tasks under lock, then write atomically."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._locked():
            raw = self._read_raw()
            tasks = mutate(self._tasks_of(raw))
            if isinstance(raw, dict):
                raw["tasks"] = tasks
            else:
                raw = tasks
            if self.path.exists():
                shutil.copy2(self.path, self._bak_path())
            self._atomic_write(raw)
            return tasks

    # internals ------------------------------------------------------------

    def _lock_path(self) -> Path:
        return Path(str(self.path) + ".lock")

    def _bak_path(self) -> Path:
        return Path(str(self.path) + ".bak")

    @contextmanager
    def _locked(self):
        with open(self._lock_path(), "w") as lock_file:
            fcntl.flock(lock_file, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(lock_file, fcntl.LOCK_UN)

    def _read_raw(self):
        if not self.path.exists():
            return []
        text = self.path.read_text(encoding="utf-8").strip()
        return json.loads(text) if text else []

    @staticmethod
    def _tasks_of(raw) -> list:
        if isinstance(raw, list):
            return raw
        if isinstance(raw, dict) and isinstance(raw.get("tasks"), list):
            return raw["tasks"]
        raise ValueError('Task file must be a list or {"tasks": [...]}')

    def _atomic_write(self, raw) -> None:
        fd, tmp = tempfile.mkstemp(dir=self.path.parent, prefix=".tasks-", suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(raw, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, self.path)


def normalise_due(value) -> str | None:
    """Return an ISO date (YYYY-MM-DD) or None. Accepts 2026/10/09 and 2026-10-09."""
    if not value:
        return None
    text = str(value).strip().replace("/", "-")
    try:
        return datetime.date.fromisoformat(text).isoformat()
    except ValueError:
        return None


class AreaTaskFile:
    """Tasks stored as {"areas": {area: {"projects": {project: {"tasks": [...]}}}}}.

    Each task is presented as a flat view with id, title, status ("open" or "done"),
    priority, due (ISO or None), project and area. Writes change only the "done"
    flag of tasks whose status changed, so other keys the bot stores are kept.
    A task's id is "area/project/title"; a repeated title in one project gets "#2", "#3".
    """

    def __init__(self, path, fields: dict | None = None):
        self.path = Path(path).expanduser()
        self.fields = fields or {k: k for k in ("id", "title", "status", "priority",
                                                 "due", "project", "area")}

    def get(self, task: dict, logical: str):
        return task.get(self.fields[logical])

    def set(self, task: dict, logical: str, value) -> None:
        task[self.fields[logical]] = value

    def load(self) -> list:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._locked():
            return self._views(self._read_raw())

    def update(self, mutate) -> list:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._locked():
            raw = self._read_raw()
            views = self._views(raw)
            before = {v["id"]: (v["status"], v["due"]) for v in views}
            views = mutate(views)
            changed = False
            for v in views:
                status0, due0 = before.get(v["id"], (None, None))
                if v["status"] != status0:
                    v["_src"]["done"] = v["status"] == "done"
                    changed = True
                if v["due"] != due0:
                    v["_src"]["due"] = v["due"] or ""
                    changed = True
            if changed:
                if self.path.exists():
                    shutil.copy2(self.path, self._bak_path())
                self._atomic_write(raw)
            return views

    # internals ------------------------------------------------------------

    def _lock_path(self) -> Path:
        return Path(str(self.path) + ".lock")

    def _bak_path(self) -> Path:
        return Path(str(self.path) + ".bak")

    @contextmanager
    def _locked(self):
        with open(self._lock_path(), "w") as lock_file:
            fcntl.flock(lock_file, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(lock_file, fcntl.LOCK_UN)

    def _read_raw(self) -> dict:
        if not self.path.exists():
            return {"areas": {}}
        text = self.path.read_text(encoding="utf-8").strip()
        raw = json.loads(text) if text else {"areas": {}}
        if not isinstance(raw, dict) or not isinstance(raw.get("areas"), dict):
            raise ValueError('Task file must have a top-level "areas" object')
        return raw

    @staticmethod
    def _views(raw: dict) -> list:
        views, seen = [], {}
        for area_name, area in raw.get("areas", {}).items():
            for project_name, project in (area.get("projects") or {}).items():
                for task in project.get("tasks") or []:
                    title = str(task.get("title", "")).strip()
                    base = f"{area_name}/{project_name}/{title}"
                    seen[base] = seen.get(base, 0) + 1
                    task_id = base if seen[base] == 1 else f"{base}#{seen[base]}"
                    views.append({
                        "id": task_id,
                        "title": title,
                        "status": "done" if task.get("done") else "open",
                        "priority": "",
                        "due": normalise_due(task.get("due")),
                        "project": project_name,
                        "area": area_name,
                        "_src": task,
                    })
        return views

    def _atomic_write(self, raw: dict) -> None:
        fd, tmp = tempfile.mkstemp(dir=self.path.parent, prefix=".tasks-", suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(raw, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, self.path)
