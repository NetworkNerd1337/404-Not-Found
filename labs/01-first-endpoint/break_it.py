#!/usr/bin/env python3
"""Break the API the way Lab 01 describes: a missing book returns a
bare {"detail": ...} body instead of the error envelope.

Run from the repo root:

    python labs/01-first-endpoint/break_it.py

Put it back with fix_it.py in the same folder.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import apply_replacements, repo_root

REPLACEMENTS = [
    (
        "bare-404",
        "app/main.py",
        '''    @app.get("/v1/books/{book_id}")
    def get_book_v1(book_id: int) -> dict:
        book = store.books.get(book_id)
        if book is None:
            raise HTTPException(status_code=404, detail="Book not found")''',
        '''    @app.get("/v1/books/{book_id}")
    def get_book_v1(book_id: int) -> dict:
        book = store.books.get(book_id)
        if book is None:
            return JSONResponse(status_code=404, content={"detail": "Book not found"})''',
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
