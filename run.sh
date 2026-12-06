#!/usr/bin/env bash
# Start the Fern & Fable Books API on 127.0.0.1:8000.
# Run this from the repo root, after Lab 00 created the virtualenv.
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -d .venv ]; then
  echo "No .venv found. Do Lab 00 first: python3 -m venv .venv && .venv/bin/pip install -r requirements.txt" >&2
  exit 1
fi

.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
