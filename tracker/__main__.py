"""Allow running the tracker as ``python -m tracker``."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
