#!/usr/bin/env python3
"""Check the API behaves the way Lab 05 needs it to.

v1 must keep returning ``author`` and carry Deprecation headers;
v2 must return ``author_name`` and carry no Deprecation header.

Run from the repo root:

    python labs/05-versioning-breaking-change/verify.py

Exit code 0 means every check passed.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    sys.path.insert(0, str(args.root))

    from fastapi.testclient import TestClient

    from app.main import create_app

    client = TestClient(create_app())
    results: list[bool] = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        results.append(ok)
        line = f"[{'PASS' if ok else 'FAIL'}] {name}"
        if detail and not ok:
            line += f" — {detail}"
        print(line)

    resp = client.get("/v1/books/1")
    body = resp.json()
    check(
        "v1 returns the old field 'author'",
        resp.status_code == 200 and body.get("author") == "Mara Ellison",
        f"got {resp.status_code} {resp.text[:160]}",
    )
    check(
        "v1 does not return the new field 'author_name'",
        "author_name" not in body,
        f"got {resp.text[:160]}",
    )
    check(
        "v1 carries a Deprecation header",
        resp.headers.get("Deprecation") == "true",
        f"got {dict(resp.headers)}",
    )
    check(
        "v1 carries a Sunset header",
        resp.headers.get("Sunset") is not None,
        f"got {dict(resp.headers)}",
    )
    check(
        "v1 Link header points at v2",
        "v2" in resp.headers.get("Link", ""),
        f"got {resp.headers.get('Link')}",
    )

    resp = client.get("/v2/books/1")
    body = resp.json()
    check(
        "v2 returns the new field 'author_name'",
        resp.status_code == 200 and body.get("author_name") == "Mara Ellison",
        f"got {resp.status_code} {resp.text[:160]}",
    )
    check(
        "v2 does not return the old field 'author'",
        "author" not in body,
        f"got {resp.text[:160]}",
    )
    check(
        "v2 carries no Deprecation header",
        resp.headers.get("Deprecation") is None,
        f"got {dict(resp.headers)}",
    )

    resp = client.get("/v1/books")
    items = resp.json()["items"]
    check(
        "every book in the v1 list has 'author'",
        all("author" in book for book in items),
        f"got {resp.text[:160]}",
    )

    resp = client.get("/v2/books")
    items = resp.json()["items"]
    check(
        "every book in the v2 list has 'author_name'",
        all("author_name" in book for book in items),
        f"got {resp.text[:160]}",
    )

    if all(results):
        print("All checks passed.")
        return 0
    print(f"{results.count(False)} check(s) failed.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
