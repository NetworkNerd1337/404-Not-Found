#!/usr/bin/env python3
"""Check the API is up and the docs load. Lab 00 has no break — this
script just proves the setup worked.

Run from the repo root:

    python labs/00-setup/verify.py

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

    resp = client.get("/health")
    check(
        "GET /health returns 200 with status ok",
        resp.status_code == 200 and resp.json().get("status") == "ok",
        f"got {resp.status_code} {resp.text[:120]}",
    )

    resp = client.get("/")
    check(
        "GET / returns the API info",
        resp.status_code == 200 and "Fern & Fable" in resp.json().get("name", ""),
        f"got {resp.status_code} {resp.text[:120]}",
    )

    resp = client.get("/v1/books")
    check(
        "GET /v1/books returns the 20 seeded books",
        resp.status_code == 200 and resp.json().get("total") == 20,
        f"got {resp.status_code} {resp.text[:120]}",
    )

    resp = client.get("/docs")
    check(
        "GET /docs loads the interactive API docs",
        resp.status_code == 200 and "swagger" in resp.text.lower(),
        f"got {resp.status_code}",
    )

    if all(results):
        print("All checks passed. The API is up.")
        return 0
    print(f"{results.count(False)} check(s) failed.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
