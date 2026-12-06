#!/usr/bin/env python3
"""Break the API the way Lab 03 describes: pagination loses its
stable sort, and the cursor becomes a price instead of a book id —
so paging through the list skips books that share a price.

Run from the repo root:

    python labs/03-listing-pagination/break_it.py

Put it back with fix_it.py in the same folder.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import apply_replacements, repo_root

REPLACEMENTS = [
    (
        "stable-sort",
        "app/pagination.py",
        "    ordered = sorted(items, key=lambda x: (x[sort], x[\"id\"]))",
        "    ordered = sorted(items, key=lambda x: x[sort])",
    ),
    (
        "cursor-resume",
        "app/pagination.py",
        '''    if cursor is not None:
        idx = next(
            (i for i, item in enumerate(ordered) if str(item["id"]) == str(cursor)),
            None,
        )
        if idx is None:
            raise HTTPException(status_code=400, detail="Unknown cursor")
        start = idx + 1''',
        '''    if cursor is not None:
        start = next(
            (i for i, item in enumerate(ordered) if item[sort] > float(cursor)),
            len(ordered),
        )''',
    ),
    (
        "cursor-value",
        "app/pagination.py",
        '''    next_cursor = (
        str(page[-1]["id"]) if page and start + limit < len(ordered) else None
    )''',
        '''    next_cursor = (
        str(page[-1][sort]) if page and start + limit < len(ordered) else None
    )''',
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
