# Lab 00 — Setup

Get the Fern & Fable Books API running on your own machine, and
make your first requests against it. Everything in this series runs
on your laptop: Python, FastAPI, and Uvicorn. No Docker, no cloud
account, nothing to pay for.

## Goal

By the end of this lab you can start the API, ask it for a list of
books, and open its auto-generated documentation in a browser.

## Steps

1. **Create a virtual environment**, from the repo root:

   ```bash
   python3 -m venv .venv
   ```

2. **Install the dependencies:**

   ```bash
   .venv/bin/pip install -r requirements.txt
   ```

3. **Start the API:**

   ```bash
   bash run.sh
   ```

   Leave that terminal running — the API only answers while the
   server is up.

4. **Make your first requests**, in a second terminal:

   ```bash
   curl http://127.0.0.1:8000/health
   curl http://127.0.0.1:8000/v1/books | python3 -m json.tool | head -30
   ```

5. **Open the interactive docs** at <http://127.0.0.1:8000/docs>.
   FastAPI generates this page from the code: every endpoint, its
   parameters, and a "Try it out" button.

## The reference API, in brief

| Resource | Endpoints |
| --- | --- |
| Books | `GET /v1/books`, `GET /v1/books/{id}`, `POST /v1/books` |
| Customers | `GET /v1/customers`, `GET /v1/customers/{id}` |
| Orders | `GET /v1/orders`, `GET /v1/orders/{id}`, `POST /v1/orders` |
| v2 books | `GET /v2/books`, `GET /v2/books/{id}` |
| Meta | `GET /`, `GET /health`, `GET /docs` |

The data lives in `data/seed.json`: 20 books, 10 customers, 15
orders. The server loads it into memory at startup and never
writes it back, so restarting the server always restores the same
data. Reads are public. Writes need a bearer token — demo tokens
`tok-admin-001` (admin, can write) and `tok-staff-002` (staff,
read-only). They are demo values; a real API would never hardcode
tokens.

## Check your work

```bash
python labs/00-setup/verify.py
```

All four checks should pass. If one fails, the server is usually
not running, or it was started from the wrong directory.

## How the labs work

Each lab follows the same loop: break it with `break_it.py`, see
it fail with curl, fix it by editing the code, prove it with
`verify.py`. If you get stuck, a lab's `fix_it.py` applies the fix
for you. To undo every lab's break at once, run
`python labs/reset-all.py`.

Next: [Lab 01 — Your first endpoint](Lab-01-First-Endpoint)
