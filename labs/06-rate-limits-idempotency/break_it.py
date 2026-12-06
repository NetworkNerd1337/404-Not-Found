#!/usr/bin/env python3
"""Break the API the way Lab 06 describes: the rate limiter is
commented out and the idempotency lookup and save are disabled —
so a retried POST creates a second order, and nothing stops a
client hammering the endpoint.

Run from the repo root:

    python labs/06-rate-limits-idempotency/break_it.py

Put it back with fix_it.py in the same folder.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import apply_replacements, repo_root

REPLACEMENTS = [
    (
        "rate-limit",
        "app/main.py",
        "        limiter.check(client_key(request))",
        "        # limiter.check(client_key(request))  # rate limiting disabled",
    ),
    (
        "idempotency",
        "app/main.py",
        '''        if key:
            replay = idempotency.lookup(key, fingerprint)
            if replay is not None:
                status, body = replay
                return JSONResponse(
                    status_code=status,
                    content=body,
                    headers={"Idempotency-Replayed": "true"},
                )''',
        '''        if key:
            # idempotency lookup disabled: every retry creates a new order
            pass''',
    ),
    (
        "idempotency",
        "app/main.py",
        '''        if key:
            idempotency.save(key, fingerprint, 201, order)''',
        '''        # idempotency save disabled: the key is never remembered''',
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
