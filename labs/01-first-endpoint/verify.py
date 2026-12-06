#!/usr/bin/env python3
"""Check the API behaves the way Lab 01 needs it to.

A missing book must return a 404 in the error envelope:

    {"error": {"code": "not_found", "message": "Book not found"}}

Run from the repo root:

    python labs/01-first-endpoint/verify.py

Exit code 0 means every check passed. Any other exit code means
at least one check failed, and the output says which.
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
    check(
        "existing book returns 200 with its title",
        resp.status_code == 200 and resp.json().get("title") == "The Salt Road",
        f"got {resp.status_code} {resp.text[:120]}",
    )

    resp = client.get("/v1/books/999")
    body = resp.json()
    check(
        "missing book returns 404",
        resp.status_code == 404,
        f"got {resp.status_code}",
    )
    check(
        "missing book uses the error envelope",
        isinstance(body.get("error"), dict)
        and body["error"].get("code") == "not_found"
        and "message" in body["error"],
        f"got {resp.text[:160]}",
    )
    check(
        "missing book body has no bare 'detail' key",
        "detail" not in body,
        f"got {resp.text[:160]}",
    )

    resp = client.get("/v1/books/abc")
    check(
        "a non-numeric id returns 422 in the envelope",
        resp.status_code == 422
        and isinstance(resp.json().get("error"), dict),
        f"got {resp.status_code} {resp.text[:120]}",
    )

    resp = client.get("/v1/orders/999")
    check(
        "a missing order also uses the envelope (control)",
        resp.status_code == 404
        and resp.json().get("error", {}).get("code") == "not_found",
        f"got {resp.status_code} {resp.text[:120]}",
    )

    if all(results):
        print("All checks passed.")
        return 0
    print(f"{results.count(False)} check(s) failed.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
