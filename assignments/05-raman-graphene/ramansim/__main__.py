"""Allow running the simulator with ``python -m ramansim``."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
