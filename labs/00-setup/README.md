# Lab 00 — Setup

Get the Fern & Fable Books API running on your own machine, and make
your first requests against it. Everything in this series runs on
your laptop: Python, FastAPI, and Uvicorn. No Docker, no cloud
account, nothing to pay for.

## Goal

By the end of this lab you can start the API, ask it for a list of
books, and open its auto-generated documentation in a browser.

## What you need

- Python 3.12 or newer (`python3 --version` to check)
- A terminal

## Steps

### 1. Create a virtual environment

From the repo root:

```bash
python3 -m venv .venv
```

A virtual environment is a private copy of Python's package folder
for this project. Installing into it cannot disturb anything else
on your machine.

### 2. Install the dependencies

```bash
.venv/bin/pip install -r requirements.txt
```

This installs FastAPI (the web framework), Uvicorn (the server that
runs it), httpx (used by the tests), pytest, and PyYAML.

### 3. Start the API

```bash
bash run.sh
```

You should see Uvicorn start and report that it is listening on
`http://127.0.0.1:8000`. Leave that terminal running — the API only
answers while the server is up.

### 4. Make your first requests

In a second terminal, from the repo root:

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/v1/books | python3 -m json.tool | head -30
```

The first answers `{"status": "ok", "version": "1.0.0"}`. The second
returns the first page of the book list: 10 books, a total of 20,
and a `next_cursor` for the next page.

### 5. Open the interactive docs

Open <http://127.0.0.1:8000/docs> in a browser. FastAPI generates
this page from the code: every endpoint, its parameters, and a
"Try it out" button that lets you call the API from the page
itself. You will use it in every lab.

## The reference API, in brief

The API serves a fictional online bookstore, Fern & Fable Books:

| Resource | Endpoints |
| --- | --- |
| Books | `GET /v1/books`, `GET /v1/books/{id}`, `POST /v1/books` |
| Customers | `GET /v1/customers`, `GET /v1/customers/{id}` |
| Orders | `GET /v1/orders`, `GET /v1/orders/{id}`, `POST /v1/orders` |
| v2 books | `GET /v2/books`, `GET /v2/books/{id}` |
| Meta | `GET /`, `GET /health`, `GET /docs` |

The data lives in `data/seed.json`: 20 books, 10 customers, 15
orders. The server loads it into memory at startup and never writes
it back, so restarting the server always restores the same data.
That is deliberate — every lab starts from a known state.

Reads are public. Writes need a bearer token. The demo tokens are:

| Token | Role |
| --- | --- |
| `tok-admin-001` | admin — can write |
| `tok-staff-002` | staff — read-only |

They are demo values, printed here and in the labs that need them.
A real API would never hardcode tokens; these exist so the labs can
focus on how auth behaves, not on how to set it up.

## Check your work

```bash
python labs/00-setup/verify.py
```

All four checks should pass. If one fails, the output says which
endpoint misbehaved — usually the server is not running, or it was
started from the wrong directory. `run.sh` must be run from the
repo root.

## How the labs work

Each lab from here on follows the same loop:

1. **Break it** — run the lab's `break_it.py`. It changes one small
   piece of the app, the way a real mistake would.
2. **See it fail** — call the API and watch the wrong behaviour
   with your own eyes.
3. **Fix it** — edit the code, following the fix-it steps. The
   README tells you exactly what to change and why.
4. **Prove it** — run the lab's `verify.py`. All checks green means
   the lab is done.

If you get stuck, a lab's `fix_it.py` applies the fix for you — but
try it by hand first; the fixing is the learning. To undo every
lab's break at once, run `python labs/reset-all.py`.
