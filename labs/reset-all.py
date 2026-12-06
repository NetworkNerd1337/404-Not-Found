#!/usr/bin/env python3
"""Reset the whole lab: undo every lab's break, so the API is back
to its correct state.

Run from the repo root:

    python labs/reset-all.py
"""

import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import repo_root

LABS = [
    "01-first-endpoint",
    "02-auth-tokens",
    "03-listing-pagination",
    "04-validation-errors",
    "05-versioning-breaking-change",
    "06-rate-limits-idempotency",
]


def main() -> None:
    root = repo_root()
    for lab in LABS:
        path = root / "labs" / lab / "break_it.py"
        spec = importlib.util.spec_from_file_location(f"reset_{lab}", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.apply("fix", root)
    print("The API is back to its correct state.")


if __name__ == "__main__":
    main()
