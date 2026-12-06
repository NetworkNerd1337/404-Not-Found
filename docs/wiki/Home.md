# 404 Not Found

APIs and backends, learned by breaking them. One small API, eight
labs, one real thing broken and fixed in each.

The reference app is the **Fern & Fable Books API**: a FastAPI app
serving a fictional online bookstore — 20 books, 10 customers, 15
orders. Pure Python, no Docker, runs on any laptop.

## Quick start

```bash
git clone https://github.com/NetworkNerd1337/404-Not-Found.git
cd 404-Not-Found
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
bash run.sh
```

Then `curl http://127.0.0.1:8000/health`, and open
<http://127.0.0.1:8000/docs> for the interactive API docs. Lab 00
walks through all of this in detail.

## The labs

| Lab | Title | What breaks |
| --- | --- | --- |
| 00 | [Setup](Lab-00-Setup) | — (get the API running) |
| 01 | [Your first endpoint](Lab-01-First-Endpoint) | A missing book returns a bare `{"detail": ...}` instead of the error envelope |
| 02 | [Auth tokens](Lab-02-Auth-Tokens) | A write endpoint loses its auth check |
| 03 | [Listing: filter, sort, paginate](Lab-03-Listing-Pagination) | The cursor becomes a price, so paging skips books |
| 04 | [Validation and errors](Lab-04-Validation-Errors) | The model loses its constraints — negative prices accepted |
| 05 | [Versioning and the breaking change](Lab-05-Versioning-Breaking-Change) | A field rename ships in place, breaking v1 clients |
| 06 | [Rate limits and idempotency](Lab-06-Rate-Limits-Idempotency) | Retried orders duplicate, and nothing limits anyone |
| Capstone | [Launch day](Capstone-Launch-Day) | All five bugs at once, on launch morning |

## How a lab works

1. **Break it** — run the lab's `break_it.py`.
2. **See it fail** — call the API and watch the wrong behaviour.
3. **Fix it** — edit the code, following the fix-it steps.
4. **Prove it** — run the lab's `verify.py`. All checks green
   means the lab is done.

Stuck? A lab's `fix_it.py` applies the fix for you. To undo every
lab's break at once: `python labs/reset-all.py`.

## The series

This is part of the Breaking Prod lab venture: hands-on labs for
beginner to intermediate learners, one reference environment per
series, free and laptop-only. See [Reading Order](Reading-Order)
for how the series fit together, and
[Contents](Contents) for every page in this wiki.

Next: [Lab 00 — Setup](Lab-00-Setup)
