#!/usr/bin/env python3
"""Check the API behaves the way Lab 02 needs it to.

- No token -> 401, in the error envelope.
- A staff token on a write endpoint -> 403, in the envelope.
- The admin token -> the write succeeds.
- Reads stay public, and the other write endpoint (creating a book)
  is still protected.

Run from the repo root:

    python labs/02-auth-tokens/verify.py

Exit code 0 means every check passed.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

ADMIN = {"Authorization": "Bearer tok-admin-001"}
STAFF = {"Authorization": "Bearer tok-staff-002"}
BAD = {"Authorization": "Bearer tok-nope-999"}
ORDER = {"customer_id": 1, "items": [{"book_id": 1, "qty": 1}]}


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

    resp = client.post("/v1/orders", json=ORDER)
    check(
        "creating an order with no token returns 401",
        resp.status_code == 401
        and resp.json().get("error", {}).get("code") == "unauthorized",
        f"got {resp.status_code} {resp.text[:120]}",
    )

    resp = client.post("/v1/orders", json=ORDER, headers=BAD)
    check(
        "creating an order with a made-up token returns 401",
        resp.status_code == 401,
        f"got {resp.status_code}",
    )

    resp = client.post("/v1/orders", json=ORDER, headers=STAFF)
    check(
        "creating an order with a staff token returns 403",
        resp.status_code == 403
        and resp.json().get("error", {}).get("code") == "forbidden",
        f"got {resp.status_code} {resp.text[:120]}",
    )

    resp = client.post("/v1/orders", json=ORDER, headers=ADMIN)
    check(
        "creating an order with the admin token returns 201",
        resp.status_code == 201 and resp.json().get("status") == "placed",
        f"got {resp.status_code} {resp.text[:120]}",
    )

    resp = client.get("/v1/books")
    check(
        "reading the book list needs no token (control)",
        resp.status_code == 200,
        f"got {resp.status_code}",
    )

    resp = client.post(
        "/v1/books",
        json={
            "title": "Control Book",
            "author": "Control Author",
            "isbn": "978-0-00-000000-0",
            "price": 1.0,
            "stock": 1,
            "category": "Fiction",
        },
    )
    check(
        "creating a book with no token still returns 401 (control)",
        resp.status_code == 401,
        f"got {resp.status_code}",
    )

    if all(results):
        print("All checks passed.")
        return 0
    print(f"{results.count(False)} check(s) failed.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
