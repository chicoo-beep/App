"""End-to-end style tests that drive the CLI via ``main``."""

from tracker.cli import main
from tracker.storage import Store


def run(args, data_file):
    """Invoke the CLI with an isolated data file, returning the exit code."""
    return main(["--data", str(data_file), *args])


def test_todo_lifecycle(tmp_path, capsys):
    data = tmp_path / "data.json"

    assert run(["todo", "add", "Buy milk"], data) == 0
    assert run(["todo", "done", "1"], data) == 0
    out = capsys.readouterr().out
    assert "done" in out.lower()

    store = Store(data)
    assert store.todos[0].done is True


def test_done_unknown_todo_returns_error(tmp_path):
    data = tmp_path / "data.json"
    assert run(["todo", "done", "42"], data) == 1


def test_habit_checkin_creates_streak(tmp_path, capsys):
    data = tmp_path / "data.json"
    assert run(["habit", "add", "Read"], data) == 0
    assert run(["habit", "checkin", "1"], data) == 0
    out = capsys.readouterr().out
    assert "streak" in out.lower()
