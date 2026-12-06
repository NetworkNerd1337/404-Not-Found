#!/usr/bin/env python3
"""Check the API behaves the way Lab 03 needs it to.

Paging through the whole book list — by cursor and by offset —
must return every book exactly once, in stable (price, id) order.
Bad sort fields and unknown cursors must fail in the envelope.

Run from the repo root:

    python labs/03-listing-pagination/verify.py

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

    def walk_cursor() -> list[dict]:
        seen: list[dict] = []
        cursor = None
        for _ in range(10):
            params = {"sort": "price", "limit": 5}
            if cursor is not None:
                params["cursor"] = cursor
            resp = client.get("/v1/books", params=params)
            assert resp.status_code == 200, resp.text
            page = resp.json()
            seen.extend(page["items"])
            cursor = page["next_cursor"]
            if cursor is None:
                break
        return seen

    def walk_offset() -> list[dict]:
        seen: list[dict] = []
        for offset in (0, 5, 10, 15):
            resp = client.get(
                "/v1/books", params={"sort": "price", "limit": 5, "offset": offset}
            )
            assert resp.status_code == 200, resp.text
            seen.extend(resp.json()["items"])
        return seen

    walked = walk_cursor()
    ids = [book["id"] for book in walked]
    check(
        "cursor walk returns all 20 books exactly once",
        len(ids) == 20 and len(set(ids)) == 20,
        f"got {len(ids)} items, {len(set(ids))} unique: {ids}",
    )
    keys = [(book["price"], book["id"]) for book in walked]
    check(
        "cursor walk is in stable (price, id) order",
        keys == sorted(keys),
        f"order is {keys}",
    )

    walked = walk_offset()
    ids = [book["id"] for book in walked]
    check(
        "offset walk returns all 20 books exactly once",
        len(ids) == 20 and len(set(ids)) == 20,
        f"got {len(ids)} items, {len(set(ids))} unique: {ids}",
    )

    resp = client.get("/v1/books", params={"sort": "nonsense"})
    check(
        "an unknown sort field returns 400 in the envelope",
        resp.status_code == 400
        and resp.json().get("error", {}).get("code") == "bad_request",
        f"got {resp.status_code} {resp.text[:120]}",
    )

    resp = client.get("/v1/books", params={"cursor": "9999"})
    check(
        "an unknown cursor returns 400 in the envelope",
        resp.status_code == 400,
        f"got {resp.status_code} {resp.text[:120]}",
    )

    resp = client.get("/v1/books", params={"limit": 0})
    check(
        "limit=0 returns 422 in the envelope",
        resp.status_code == 422
        and isinstance(resp.json().get("error"), dict),
        f"got {resp.status_code} {resp.text[:120]}",
    )

    resp = client.get("/v1/books")
    check(
        "the first page reports the full total",
        resp.status_code == 200 and resp.json().get("total") == 20,
        f"got {resp.text[:120]}",
    )

    resp = client.get("/v1/books", params={"category": "Fiction", "limit": 100})
    check(
        "filtering by category returns only Fiction books",
        resp.status_code == 200
        and resp.json().get("total") == 7
        and all(book["category"] == "Fiction" for book in resp.json()["items"]),
        f"got {resp.text[:160]}",
    )

    if all(results):
        print("All checks passed.")
        return 0
    print(f"{results.count(False)} check(s) failed.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
