"""Tests for persistence and store operations."""

from tracker.storage import Store


def test_add_and_persist_todo(tmp_path):
    path = tmp_path / "data.json"
    store = Store(path)
    todo = store.add_todo("Buy milk")
    store.save()
    assert todo.id == 1

    # A fresh store loading the same file should see the todo.
    reloaded = Store(path)
    assert len(reloaded.todos) == 1
    assert reloaded.todos[0].title == "Buy milk"


def test_ids_increment_independently(tmp_path):
    store = Store(tmp_path / "data.json")
    assert store.add_todo("a").id == 1
    assert store.add_todo("b").id == 2
    assert store.add_habit("x").id == 1  # habits have their own id sequence
    assert store.add_habit("y").id == 2


def test_remove_todo(tmp_path):
    store = Store(tmp_path / "data.json")
    store.add_todo("a")
    assert store.remove_todo(1) is True
    assert store.remove_todo(99) is False
    assert store.todos == []
