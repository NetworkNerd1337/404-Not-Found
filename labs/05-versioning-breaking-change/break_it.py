#!/usr/bin/env python3
"""Break the API the way Lab 05 describes: the v2 field rename is
shipped in place, so v1 clients get ``author_name`` and lose the
``author`` field they depend on.

Run from the repo root:

    python labs/05-versioning-breaking-change/break_it.py

Put it back with fix_it.py in the same folder.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import apply_replacements, repo_root

REPLACEMENTS = [
    (
        "rename",
        "app/main.py",
        '''        return book_v1(book)

    @app.post("/v1/books", status_code=201)''',
        '''        return book_v2(book)

    @app.post("/v1/books", status_code=201)''',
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
