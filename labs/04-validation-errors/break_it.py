#!/usr/bin/env python3
"""Break the API the way Lab 04 describes: the BookCreate model
loses its constraints, so a book with a negative price, negative
stock, or an empty title is accepted instead of rejected with a 422.

Run from the repo root:

    python labs/04-validation-errors/break_it.py

Put it back with fix_it.py in the same folder.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import apply_replacements, repo_root

REPLACEMENTS = [
    (
        "constraints",
        "app/models.py",
        '''class BookCreate(BaseModel):
    """Payload for creating a book."""

    title: str = Field(min_length=1)
    author: str = Field(min_length=1)
    isbn: str = Field(min_length=1)
    price: float = Field(gt=0)
    stock: int = Field(ge=0)
    category: str = Field(min_length=1)''',
        '''class BookCreate(BaseModel):
    """Payload for creating a book."""

    title: str
    author: str
    isbn: str
    price: float
    stock: int
    category: str''',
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
