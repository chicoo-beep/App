"""Data models for todos and habits.

We use plain dataclasses plus simple ``to_dict`` / ``from_dict`` helpers so the
data can be serialised to JSON without any third-party libraries.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta


def _today() -> date:
    return date.today()


@dataclass
class Todo:
    """A single todo item."""

    id: int
    title: str
    done: bool = False
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "done": self.done,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Todo":
        return cls(
            id=data["id"],
            title=data["title"],
            done=data.get("done", False),
            created_at=data.get("created_at", datetime.now().isoformat(timespec="seconds")),
        )


@dataclass
class Habit:
    """A habit you want to perform regularly.

    ``check_ins`` is a list of ISO date strings (one per day completed). We keep
    it as a list of strings rather than ``date`` objects so it serialises to JSON
    cleanly; helpers below convert as needed.
    """

    id: int
    name: str
    check_ins: list[str] = field(default_factory=list)

    def check_in(self, day: date | None = None) -> bool:
        """Record a completion for ``day`` (defaults to today).

        Returns ``True`` if a new check-in was added, ``False`` if that day was
        already recorded (so callers can give friendly feedback).
        """
        day = day or _today()
        key = day.isoformat()
        if key in self.check_ins:
            return False
        self.check_ins.append(key)
        self.check_ins.sort()
        return True

    def current_streak(self, today: date | None = None) -> int:
        """Number of consecutive days completed ending today or yesterday.

        We allow the streak to count from yesterday so a habit isn't considered
        "broken" simply because you haven't checked in yet today.
        """
        if not self.check_ins:
            return 0
        today = today or _today()
        days = {date.fromisoformat(d) for d in self.check_ins}

        # Anchor the streak at today if done, otherwise yesterday if done.
        if today in days:
            cursor = today
        elif (today - timedelta(days=1)) in days:
            cursor = today - timedelta(days=1)
        else:
            return 0

        streak = 0
        while cursor in days:
            streak += 1
            cursor -= timedelta(days=1)
        return streak

    def to_dict(self) -> dict:
        return {"id": self.id, "name": self.name, "check_ins": list(self.check_ins)}

    @classmethod
    def from_dict(cls, data: dict) -> "Habit":
        return cls(
            id=data["id"],
            name=data["name"],
            check_ins=list(data.get("check_ins", [])),
        )
