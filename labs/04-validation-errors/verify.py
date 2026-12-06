#!/usr/bin/env python3
"""Check the API behaves the way Lab 04 needs it to.

Bad payloads must come back as 422 in the error envelope; a good
payload must create the book. The checks cover a negative price, a
negative stock, an empty title, and a missing field.

Run from the repo root:

    python labs/04-validation-errors/verify.py

Exit code 0 means every check passed.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

ADMIN = {"Authorization": "Bearer tok-admin-001"}
GOOD = {
    "title": "A Good Book",
    "author": "Good Author",
    "isbn": "978-0-00-000001-7",
    "price": 10.0,
    "stock": 3,
    "category": "Fiction",
}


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

    def post_book(payload: dict):
        return client.post("/v1/books", json=payload, headers=ADMIN)

    resp = post_book({**GOOD, "price": -5})
    check(
        "a negative price returns 422 in the envelope",
        resp.status_code == 422
        and resp.json().get("error", {}).get("code") == "validation_error",
        f"got {resp.status_code} {resp.text[:120]}",
    )

    resp = post_book({**GOOD, "stock": -1})
    check(
        "a negative stock returns 422 in the envelope",
        resp.status_code == 422,
        f"got {resp.status_code} {resp.text[:120]}",
    )

    resp = post_book({**GOOD, "title": ""})
    check(
        "an empty title returns 422 in the envelope",
        resp.status_code == 422,
        f"got {resp.status_code} {resp.text[:120]}",
    )

    missing = dict(GOOD)
    del missing["isbn"]
    resp = post_book(missing)
    check(
        "a missing required field returns 422 in the envelope",
        resp.status_code == 422,
        f"got {resp.status_code} {resp.text[:120]}",
    )

    resp = post_book(GOOD)
    check(
        "a good payload creates the book (201)",
        resp.status_code == 201 and resp.json().get("title") == "A Good Book",
        f"got {resp.status_code} {resp.text[:120]}",
    )

    resp = client.post(
        "/v1/orders",
        json={"customer_id": 1, "items": [{"book_id": 1, "qty": 0}]},
        headers=ADMIN,
    )
    check(
        "an order line with quantity 0 returns 422 (control)",
        resp.status_code == 422,
        f"got {resp.status_code} {resp.text[:120]}",
    )

    if all(results):
        print("All checks passed.")
        return 0
    print(f"{results.count(False)} check(s) failed.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
