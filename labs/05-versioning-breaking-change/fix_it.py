#!/usr/bin/env python3
"""Put the API back the way Lab 05 needs it: v1 returns ``author``
again, and the rename lives only in v2.

Run from the repo root:

    python labs/05-versioning-breaking-change/fix_it.py
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import repo_root
from break_it import apply


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=repo_root())
    parser.add_argument("--names", nargs="*", default=None)
    args = parser.parse_args()
    apply("fix", args.root, args.names)


if __name__ == "__main__":
    main()
