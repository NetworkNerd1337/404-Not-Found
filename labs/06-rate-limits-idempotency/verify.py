#!/usr/bin/env python3
"""Check the API behaves the way Lab 06 needs it to.

- A retried POST with the same Idempotency-Key returns the first
  order again instead of creating a second one.
- The same key with a different body returns 409.
- Two identical POSTs with no key create two orders.
- Six rapid order creations hit the rate limit: the sixth returns
  429 with a Retry-After header.

The rate-limit checks run against a second, fresh app so the
earlier requests in this script do not count against the limit.

Run from the repo root:

    python labs/06-rate-limits-idempotency/verify.py

Exit code 0 means every check passed.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

ADMIN = {"Authorization": "Bearer tok-admin-001"}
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

    def total_orders() -> int:
        return client.get("/v1/orders", params={"limit": 100}).json()["total"]

    before = total_orders()
    keyed = {**ADMIN, "Idempotency-Key": "lab06-key-1"}
    first = client.post("/v1/orders", json=ORDER, headers=keyed)
    check(
        "first POST with an idempotency key creates the order (201)",
        first.status_code == 201,
        f"got {first.status_code} {first.text[:120]}",
    )
    first_id = first.json().get("id") if first.status_code == 201 else None

    replay = client.post("/v1/orders", json=ORDER, headers=keyed)
    check(
        "same key, same body returns the same order id",
        replay.status_code == 201 and replay.json().get("id") == first_id,
        f"got {replay.status_code} {replay.text[:120]}",
    )
    check(
        "the replay is marked with the Idempotency-Replayed header",
        replay.headers.get("Idempotency-Replayed") == "true",
        f"got {dict(replay.headers)}",
    )
    check(
        "the replay did not create a second order",
        total_orders() == before + 1,
        f"total went from {before} to {total_orders()}",
    )

    conflict = client.post(
        "/v1/orders",
        json={"customer_id": 2, "items": [{"book_id": 2, "qty": 1}]},
        headers=keyed,
    )
    check(
        "same key, different body returns 409 in the envelope",
        conflict.status_code == 409
        and conflict.json().get("error", {}).get("code") == "conflict",
        f"got {conflict.status_code} {conflict.text[:120]}",
    )

    first_nokey = client.post("/v1/orders", json=ORDER, headers=ADMIN)
    second_nokey = client.post("/v1/orders", json=ORDER, headers=ADMIN)
    check(
        "two identical POSTs with no key create two different orders",
        first_nokey.status_code == 201
        and second_nokey.status_code == 201
        and first_nokey.json().get("id") != second_nokey.json().get("id"),
        f"got {first_nokey.status_code} {second_nokey.status_code}",
    )

    # Rate limiting, on a fresh app so nothing above counts.
    limited = TestClient(create_app())
    codes = [
        limited.post("/v1/orders", json=ORDER, headers=ADMIN).status_code
        for _ in range(6)
    ]
    check(
        "the first five rapid orders succeed",
        codes[:5] == [201, 201, 201, 201, 201],
        f"got {codes}",
    )
    sixth = limited.post("/v1/orders", json=ORDER, headers=ADMIN)
    check(
        "the sixth rapid order returns 429",
        sixth.status_code == 429,
        f"got {sixth.status_code}",
    )
    check(
        "the 429 carries a Retry-After header and the envelope",
        sixth.headers.get("Retry-After") is not None
        and sixth.json().get("error", {}).get("code") == "rate_limited",
        f"got {sixth.status_code} {sixth.text[:120]}",
    )

    if all(results):
        print("All checks passed.")
        return 0
    print(f"{results.count(False)} check(s) failed.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
