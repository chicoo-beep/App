# Tracker

A tiny command-line **todo and habit tracker**, written in pure Python (no
third-party runtime dependencies). It's a learning project for getting hands-on
with Claude Code and the GitHub workflow: feature branches, small commits,
pull requests, and CI.

## Features

- **Todos** — add, list, mark done, remove.
- **Habits** — add, check in daily, and track your current streak 🔥.
- Data is stored as a single JSON file, so it's easy to inspect.

## Install

Requires Python 3.10+.

```bash
# From the repo root
pip install -e .
```

This installs a `tracker` command. You can also run it without installing via
`python -m tracker`.

## Usage

```bash
# Todos
tracker todo add "Buy milk"
tracker todo list
tracker todo done 1
tracker todo remove 1

# Habits
tracker habit add "Read 10 pages"
tracker habit checkin 1     # record today's completion
tracker habit list          # shows current streaks
tracker habit remove 1
```

### Where is my data stored?

By default in `~/.local/share/tracker/data.json`. Override it with either:

- the `--data /path/to/file.json` flag, or
- the `TRACKER_DATA` environment variable.

## Development

```bash
pip install -e ".[dev]"   # installs pytest
pytest                    # run the test suite
```

CI runs the same test suite on every push and pull request (see
`.github/workflows/ci.yml`).

## Project layout

```
tracker/
  models.py    # Todo + Habit data models and streak logic
  storage.py   # JSON load/save and store operations
  cli.py       # argparse command-line interface
tests/         # pytest test suite
```
