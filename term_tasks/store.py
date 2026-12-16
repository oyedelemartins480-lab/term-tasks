"""SQLite storage."""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import date
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id       INTEGER PRIMARY KEY,
    title    TEXT NOT NULL CHECK (length(title) > 0),
    tag      TEXT,
    due      TEXT,
    urgent   INTEGER NOT NULL DEFAULT 0,
    done_on  TEXT
);
"""


@dataclass(frozen=True)
class Task:
    id: int
    title: str
    tag: str | None
    due: date | None
    urgent: bool
    done_on: date | None


class Store:
    def __init__(self, path: Path | str):
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.executescript(SCHEMA)

    def add(self, title: str, tag: str | None = None, due: date | None = None, urgent: bool = False) -> int:
        # Reuse the smallest free number among open tasks, so ids stay short to type.
        used = {r[0] for r in self.db.execute("SELECT id FROM tasks")}
        new = next(i for i in range(1, len(used) + 2) if i not in used)
        with self.db:
            self.db.execute("INSERT INTO tasks VALUES (?,?,?,?,?,NULL)",
                            (new, title, tag, due and due.isoformat(), urgent))
        return new

    def _rows(self, where: str, args: tuple = ()) -> list[Task]:
        sql = f"SELECT * FROM tasks WHERE {where} ORDER BY urgent DESC, due IS NULL, due, id"
        day = lambda s: date.fromisoformat(s) if s else None
        return [Task(i, t, g, day(d), bool(u), day(n)) for i, t, g, d, u, n in self.db.execute(sql, args)]

    def open(self, tag: str | None = None) -> list[Task]:
        return self._rows("done_on IS NULL AND (? IS NULL OR tag = ?)", (tag, tag))

    def finished(self, since: date) -> list[Task]:
        return self._rows("done_on >= ?", (since.isoformat(),))

    def get(self, id: int) -> Task:
        rows = self._rows("id = ?", (id,))
        if not rows:
            raise KeyError(id)
        return rows[0]

    def set_done(self, id: int, on: date | None) -> Task:
        task = self.get(id)
        with self.db:
            self.db.execute("UPDATE tasks SET done_on = ? WHERE id = ?", (on and on.isoformat(), id))
        return task

    def remove(self, id: int) -> Task:
        task = self.get(id)
        with self.db:
            self.db.execute("DELETE FROM tasks WHERE id = ?", (id,))
        return task

    def clear_finished(self) -> int:
        with self.db:
            return self.db.execute("DELETE FROM tasks WHERE done_on IS NOT NULL").rowcount
