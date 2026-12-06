#!/usr/bin/env python3
"""Break the API the way Lab 02 describes: the order endpoint loses
its auth check, so anyone can create an order with no token at all.

Run from the repo root:

    python labs/02-auth-tokens/break_it.py

Put it back with fix_it.py in the same folder.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import apply_replacements, repo_root

REPLACEMENTS = [
    (
        "auth",
        "app/main.py",
        '    def create_order(payload: OrderCreate, request: Request, current_user: dict = Depends(require_role("admin"))):',
        '    def create_order(payload: OrderCreate, request: Request):',
    ),
]


def apply(direction: str, root: Path, names: list[str] | None = None) -> None:
    apply_replacements(root, REPLACEMENTS, direction, names)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=repo_root())
    parser.add_argument("--names", nargs="*", default=None)
    args = parser.parse_args()
    apply("break", args.root, args.names)


if __name__ == "__main__":
    main()
