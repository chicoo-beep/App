"""Loading and saving the tracker's data as JSON.

The data lives in a single JSON file. By default that's under the user's home
directory, but the location can be overridden with the ``TRACKER_DATA``
environment variable or an explicit path (handy for tests).
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from .models import Habit, Todo

DEFAULT_PATH = Path.home() / ".local" / "share" / "tracker" / "data.json"


def data_path(explicit: str | os.PathLike | None = None) -> Path:
    """Resolve which file to use, preferring an explicit path, then env, then default."""
    if explicit is not None:
        return Path(explicit)
    env = os.environ.get("TRACKER_DATA")
    if env:
        return Path(env)
    return DEFAULT_PATH


class Store:
    """In-memory representation of all todos and habits, backed by a JSON file."""

    def __init__(self, path: str | os.PathLike | None = None):
        self.path = data_path(path)
        self.todos: list[Todo] = []
        self.habits: list[Habit] = []
        self.load()

    def load(self) -> None:
        if not self.path.exists():
            return
        raw = json.loads(self.path.read_text(encoding="utf-8") or "{}")
        self.todos = [Todo.from_dict(t) for t in raw.get("todos", [])]
        self.habits = [Habit.from_dict(h) for h in raw.get("habits", [])]

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "todos": [t.to_dict() for t in self.todos],
            "habits": [h.to_dict() for h in self.habits],
        }
        self.path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    # --- id helpers -----------------------------------------------------

    def _next_id(self, items) -> int:
        return max((item.id for item in items), default=0) + 1

    # --- todo operations ------------------------------------------------

    def add_todo(self, title: str) -> Todo:
        todo = Todo(id=self._next_id(self.todos), title=title)
        self.todos.append(todo)
        return todo

    def get_todo(self, todo_id: int) -> Todo | None:
        return next((t for t in self.todos if t.id == todo_id), None)

    def remove_todo(self, todo_id: int) -> bool:
        todo = self.get_todo(todo_id)
        if todo is None:
            return False
        self.todos.remove(todo)
        return True

    # --- habit operations ----------------------------------------------

    def add_habit(self, name: str) -> Habit:
        habit = Habit(id=self._next_id(self.habits), name=name)
        self.habits.append(habit)
        return habit

    def get_habit(self, habit_id: int) -> Habit | None:
        return next((h for h in self.habits if h.id == habit_id), None)

    def remove_habit(self, habit_id: int) -> bool:
        habit = self.get_habit(habit_id)
        if habit is None:
            return False
        self.habits.remove(habit)
        return True
