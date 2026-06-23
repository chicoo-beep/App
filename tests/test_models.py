"""Tests for the data models, focusing on habit streak logic."""

from datetime import date, timedelta

from tracker.models import Habit, Todo


def test_todo_roundtrip():
    todo = Todo(id=1, title="Buy milk")
    restored = Todo.from_dict(todo.to_dict())
    assert restored == todo


def test_habit_check_in_is_idempotent_per_day():
    habit = Habit(id=1, name="Read")
    assert habit.check_in(date(2026, 6, 22)) is True
    # Checking in again the same day does nothing.
    assert habit.check_in(date(2026, 6, 22)) is False
    assert habit.check_ins == ["2026-06-22"]


def test_streak_counts_consecutive_days_ending_today():
    today = date(2026, 6, 22)
    habit = Habit(id=1, name="Read")
    for offset in (0, 1, 2):  # today, yesterday, day before
        habit.check_in(today - timedelta(days=offset))
    assert habit.current_streak(today=today) == 3


def test_streak_allows_yesterday_when_today_not_done_yet():
    today = date(2026, 6, 22)
    habit = Habit(id=1, name="Read")
    habit.check_in(today - timedelta(days=1))
    habit.check_in(today - timedelta(days=2))
    assert habit.current_streak(today=today) == 2


def test_streak_breaks_on_gap():
    today = date(2026, 6, 22)
    habit = Habit(id=1, name="Read")
    habit.check_in(today)
    habit.check_in(today - timedelta(days=3))  # gap
    assert habit.current_streak(today=today) == 1


def test_streak_is_zero_when_stale():
    today = date(2026, 6, 22)
    habit = Habit(id=1, name="Read")
    habit.check_in(today - timedelta(days=5))
    assert habit.current_streak(today=today) == 0
