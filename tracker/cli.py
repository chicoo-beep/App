"""Command-line interface for the todo and habit tracker.

Run ``python -m tracker --help`` to see the available commands.
"""

from __future__ import annotations

import argparse
import sys

from .storage import Store


def _print_todos(store: Store) -> None:
    if not store.todos:
        print("No todos yet. Add one with: tracker todo add \"Buy milk\"")
        return
    print("Todos:")
    for todo in store.todos:
        mark = "x" if todo.done else " "
        print(f"  [{mark}] {todo.id}. {todo.title}")


def _print_habits(store: Store) -> None:
    if not store.habits:
        print("No habits yet. Add one with: tracker habit add \"Read 10 pages\"")
        return
    print("Habits:")
    for habit in store.habits:
        streak = habit.current_streak()
        suffix = f"🔥 {streak} day streak" if streak else "no current streak"
        print(f"  {habit.id}. {habit.name} ({suffix})")


# --- command handlers ---------------------------------------------------


def cmd_todo_add(store: Store, args) -> int:
    todo = store.add_todo(args.title)
    store.save()
    print(f"Added todo #{todo.id}: {todo.title}")
    return 0


def cmd_todo_list(store: Store, args) -> int:
    _print_todos(store)
    return 0


def cmd_todo_done(store: Store, args) -> int:
    todo = store.get_todo(args.id)
    if todo is None:
        print(f"No todo with id {args.id}", file=sys.stderr)
        return 1
    todo.done = True
    store.save()
    print(f"Marked todo #{todo.id} as done: {todo.title}")
    return 0


def cmd_todo_remove(store: Store, args) -> int:
    if store.remove_todo(args.id):
        store.save()
        print(f"Removed todo #{args.id}")
        return 0
    print(f"No todo with id {args.id}", file=sys.stderr)
    return 1


def cmd_habit_add(store: Store, args) -> int:
    habit = store.add_habit(args.name)
    store.save()
    print(f"Added habit #{habit.id}: {habit.name}")
    return 0


def cmd_habit_list(store: Store, args) -> int:
    _print_habits(store)
    return 0


def cmd_habit_checkin(store: Store, args) -> int:
    habit = store.get_habit(args.id)
    if habit is None:
        print(f"No habit with id {args.id}", file=sys.stderr)
        return 1
    if habit.check_in():
        store.save()
        print(f"Checked in '{habit.name}' — current streak: {habit.current_streak()} day(s) 🔥")
    else:
        print(f"Already checked in '{habit.name}' today. Nice consistency!")
    return 0


def cmd_habit_remove(store: Store, args) -> int:
    if store.remove_habit(args.id):
        store.save()
        print(f"Removed habit #{args.id}")
        return 0
    print(f"No habit with id {args.id}", file=sys.stderr)
    return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tracker",
        description="A tiny command-line todo and habit tracker.",
    )
    parser.add_argument("--data", help="Path to the data file (overrides default and $TRACKER_DATA).")
    sub = parser.add_subparsers(dest="group", required=True)

    # todo group
    todo = sub.add_parser("todo", help="Manage todos").add_subparsers(dest="action", required=True)

    p = todo.add_parser("add", help="Add a todo")
    p.add_argument("title")
    p.set_defaults(func=cmd_todo_add)

    p = todo.add_parser("list", help="List todos")
    p.set_defaults(func=cmd_todo_list)

    p = todo.add_parser("done", help="Mark a todo as done")
    p.add_argument("id", type=int)
    p.set_defaults(func=cmd_todo_done)

    p = todo.add_parser("remove", help="Remove a todo")
    p.add_argument("id", type=int)
    p.set_defaults(func=cmd_todo_remove)

    # habit group
    habit = sub.add_parser("habit", help="Manage habits").add_subparsers(dest="action", required=True)

    p = habit.add_parser("add", help="Add a habit")
    p.add_argument("name")
    p.set_defaults(func=cmd_habit_add)

    p = habit.add_parser("list", help="List habits with streaks")
    p.set_defaults(func=cmd_habit_list)

    p = habit.add_parser("checkin", help="Record today's completion of a habit")
    p.add_argument("id", type=int)
    p.set_defaults(func=cmd_habit_checkin)

    p = habit.add_parser("remove", help="Remove a habit")
    p.add_argument("id", type=int)
    p.set_defaults(func=cmd_habit_remove)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    store = Store(args.data)
    return args.func(store, args)


if __name__ == "__main__":
    raise SystemExit(main())
