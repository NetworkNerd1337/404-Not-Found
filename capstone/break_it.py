#!/usr/bin/env python3
"""Break the API the way the capstone describes: five bugs at once,
one from each of Labs 02, 03, 04, 05, and 06.

- Lab 02: the order endpoint loses its auth check.
- Lab 03: pagination loses its stable sort and the cursor becomes
  a price, so books are skipped.
- Lab 04: the BookCreate model loses its constraints.
- Lab 05: the v2 field rename is shipped in place, breaking v1.
- Lab 06: idempotency is disabled, so a retried POST duplicates
  the order.

Run from the repo root:

    python capstone/break_it.py

Put it back with fix_it.py in the same folder.
"""

import argparse
import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "labs"))
from _common import repo_root

# (lab break_it.py path relative to the repo root, replacement names)
PLAN = [
    ("labs/02-auth-tokens/break_it.py", ["auth"]),
    (
        "labs/03-listing-pagination/break_it.py",
        ["stable-sort", "cursor-resume", "cursor-value"],
    ),
    ("labs/04-validation-errors/break_it.py", ["constraints"]),
    ("labs/05-versioning-breaking-change/break_it.py", ["rename"]),
    ("labs/06-rate-limits-idempotency/break_it.py", ["idempotency"]),
]


def _load_module(path: Path, tag: str):
    spec = importlib.util.spec_from_file_location(f"capstone_{tag}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def apply(direction: str, root: Path) -> None:
    for rel, names in PLAN:
        tag = Path(rel).parent.name
        module = _load_module(Path(root) / rel, tag)
        module.apply(direction, Path(root), names)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=repo_root())
    args = parser.parse_args()
    apply("break", args.root)


if __name__ == "__main__":
    main()
