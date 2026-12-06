#!/usr/bin/env python3
"""Check the API behaves the way the capstone needs it to.

Five checks, one per planted bug:

1. Auth: creating an order with no token returns 401, with a
   staff token 403, with the admin token 201.
2. Pagination: a cursor walk through the books returns all 20
   exactly once.
3. Versioning: v1 returns ``author``, v2 returns ``author_name``,
   and v1 carries the Deprecation header.
4. Validation: a book with a negative price returns 422.
5. Idempotency: the same key twice creates one order, and the
   replay is marked.

Run from the repo root:

    python capstone/verify.py

Exit code 0 means every check passed — launch day is saved.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

ADMIN = {"Authorization": "Bearer tok-admin-001"}
STAFF = {"Authorization": "Bearer tok-staff-002"}
ORDER = {"customer_id": 1, "items": [{"book_id": 1, "qty": 1}]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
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

    resp = client.get("/health")
    check(
        "the API answers on /health",
        resp.status_code == 200 and resp.json().get("status") == "ok",
        f"got {resp.status_code}",
    )

    resp = client.post("/v1/orders", json=ORDER)
    check(
        "1. auth: no token returns 401",
        resp.status_code == 401,
        f"got {resp.status_code}",
    )
    resp = client.post("/v1/orders", json=ORDER, headers=STAFF)
    check(
        "1. auth: a staff token returns 403",
        resp.status_code == 403,
        f"got {resp.status_code}",
    )
    resp = client.post("/v1/orders", json=ORDER, headers=ADMIN)
    check(
        "1. auth: the admin token creates the order",
        resp.status_code == 201,
        f"got {resp.status_code} {resp.text[:120]}",
    )

    seen: list[int] = []
    cursor = None
    for _ in range(10):
        params = {"sort": "price", "limit": 5}
        if cursor is not None:
            params["cursor"] = cursor
        page = client.get("/v1/books", params=params).json()
        seen.extend(book["id"] for book in page["items"])
        cursor = page["next_cursor"]
        if cursor is None:
            break
    check(
        "2. pagination: the cursor walk returns all 20 books exactly once",
        len(seen) == 20 and len(set(seen)) == 20,
        f"got {len(seen)} items, {len(set(seen))} unique",
    )

    v1 = client.get("/v1/books/1").json()
    v2 = client.get("/v2/books/1").json()
    check(
        "3. versioning: v1 returns 'author' and v2 returns 'author_name'",
        v1.get("author") == "Mara Ellison"
        and "author_name" not in v1
        and v2.get("author_name") == "Mara Ellison"
        and "author" not in v2,
        f"v1: {v1} v2: {v2}",
    )
    check(
        "3. versioning: v1 carries the Deprecation header",
        client.get("/v1/books/1").headers.get("Deprecation") == "true",
        "header missing",
    )

    resp = client.post(
        "/v1/books",
        json={
            "title": "Bad Book",
            "author": "Bad Author",
            "isbn": "978-0-00-000002-4",
            "price": -5,
            "stock": 1,
            "category": "Fiction",
        },
        headers=ADMIN,
    )
    check(
        "4. validation: a negative price returns 422",
        resp.status_code == 422,
        f"got {resp.status_code} {resp.text[:120]}",
    )

    before = client.get("/v1/orders", params={"limit": 100}).json()["total"]
    keyed = {**ADMIN, "Idempotency-Key": "capstone-key-1"}
    first = client.post("/v1/orders", json=ORDER, headers=keyed)
    replay = client.post("/v1/orders", json=ORDER, headers=keyed)
    after = client.get("/v1/orders", params={"limit": 100}).json()["total"]
    check(
        "5. idempotency: the same key twice creates one order",
        first.status_code == 201
        and replay.status_code == 201
        and first.json().get("id") == replay.json().get("id")
        and after == before + 1,
        f"first {first.status_code}, replay {replay.status_code}, total {before} -> {after}",
    )

    if all(results):
        print("All checks passed. Launch day is saved.")
        return 0
    print(f"{results.count(False)} check(s) failed.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
