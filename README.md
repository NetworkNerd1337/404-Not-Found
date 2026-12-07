# 404 Not Found

![Python](https://img.shields.io/badge/Python-3.12%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.165-009688)
![License](https://img.shields.io/badge/License-Apache--2.0-blue)

APIs and backends, learned by breaking them. One small API, eight
labs, one real thing broken and fixed in each.

The reference app is the **Fern & Fable Books API**: a FastAPI app
serving a fictional online bookstore: 20 books, 10 customers, 15
orders. Pure Python, no Docker, runs on any laptop. Each lab breaks
one thing about how APIs work (the 404, auth, pagination,
validation, versioning, rate limits) and you fix it, then prove it
with a script.

## Quick start

```bash
git clone https://github.com/NetworkNerd1337/404-Not-Found.git
cd 404-Not-Found
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
bash run.sh
```

Then, in a second terminal:

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/v1/books | python3 -m json.tool | head -30
```

Open <http://127.0.0.1:8000/docs> for the interactive API docs.
Lab 00 walks through all of this in detail.

## The labs

| Lab | Title | What breaks |
| --- | --- | --- |
| 00-setup | Setup | Nothing (get the API running) |
| 01-first-endpoint | Your first endpoint | A missing book returns a bare `{"detail": ...}` instead of the error envelope |
| 02-auth-tokens | Auth tokens | A write endpoint loses its auth check, anyone can create orders |
| 03-listing-pagination | Listing: filter, sort, paginate | The cursor becomes a price, so paging skips books that share one |
| 04-validation-errors | Validation and errors | The model loses its constraints, negative prices accepted |
| 05-versioning-breaking-change | Versioning and the breaking change | A field rename ships in place, breaking every v1 client |
| 06-rate-limits-idempotency | Rate limits and idempotency | Retried orders duplicate, and nothing limits anyone |
| capstone | Launch day | All five bugs at once, on launch morning |

## How a lab works

```mermaid
flowchart LR
    classDef charcoal fill:#1A1A1A,stroke:#C9A86A,color:#F5F1E8
    classDef green fill:#1A1A1A,stroke:#4ADE80,color:#4ADE80
    classDef bronze fill:#1A1A1A,stroke:#C9A86A,color:#C9A86A
    classDef blue fill:#1A1A1A,stroke:#38BDF8,color:#38BDF8
    A[Break it]:::green --> B[See it fail]:::blue
    B --> C[Fix it]:::bronze
    C --> D[Prove it]:::green
    D -->|verify.py green| A
    class A,B,C,D charcoal
```

1. **Break it**: run the lab's `break_it.py`. It changes one
   small piece of the app, the way a real mistake would.
2. **See it fail**: call the API and watch the wrong behaviour
   with your own eyes. Every lab README shows the exact curl.
3. **Fix it**: edit the code, following the fix-it steps.
4. **Prove it**: run the lab's `verify.py`. All checks green
   means the lab is done.

Stuck? A lab's `fix_it.py` applies the fix for you, try it by
hand first. To undo every lab's break at once:
`python labs/reset-all.py`.

## The API at a glance

| Resource | Endpoints |
| --- | --- |
| Books | `GET /v1/books`, `GET /v1/books/{id}`, `POST /v1/books` |
| Customers | `GET /v1/customers`, `GET /v1/customers/{id}` |
| Orders | `GET /v1/orders`, `GET /v1/orders/{id}`, `POST /v1/orders` |
| v2 books | `GET /v2/books`, `GET /v2/books/{id}` |
| Meta | `GET /`, `GET /health`, `GET /docs` |

One error envelope, everywhere:

```json
{"error": {"code": "not_found", "message": "Book not found"}}
```

Reads are public. Writes need a bearer token, demo tokens
`tok-admin-001` (admin, can write) and `tok-staff-002` (staff,
read-only). They are demo values; a real API would never hardcode
tokens.

## FAQ

**Do I need Docker?**
No. This series is pure Python: FastAPI, Uvicorn, pytest. If you
have Python 3.12 or newer, you have everything you need.

**Do I need to know FastAPI already?**
No. Lab 00 assumes nothing, and each lab explains the concept in
plain language before it breaks anything. Some Python helps.

**How long does a lab take?**
About 30 to 45 minutes each. The capstone takes a bit longer; it is
five bugs at once.

**What if I break something I cannot fix?**
Run the lab's `fix_it.py`, or `python labs/reset-all.py` to restore
the whole app. The seed data reloads from `data/seed.json` on every
restart, so nothing you do is permanent.

**Where do I start?**
Lab 00, then in order. The capstone assumes Labs 01 to 06.

## Answers

**Spoiler warning.** Every lab folder has a `fix_it.py` that applies the finished fix for that lab, and `capstone/fix_it.py` fixes every fault in the capstone. They live on the `main` branch, not a separate one, and the repo's CI runs them.

Opening one gives away that lab's answer, and running one skips the exercise. `break_it.py` only sets up the fault, so it is safe to run. Each lab's README walks through its own steps, so reading ahead in a lab can give those away too.

Try each lab on your own first. Using these when you are truly stuck is fine.

## The series

This is one of six labs in the Application Platform Series. Same formula every time: one thing, built up lab by lab, on your laptop, for $0. Pick any of them, start at Lab 00, and go in order inside that repo. You don't need to have done the others first.

- **404 Not Found** (this repo): APIs and backends with FastAPI (versioning, pagination, rate limits)
- [Lost in Transit](https://github.com/NetworkNerd1337/Lost-in-Transit): message queues with RabbitMQ (dead letters, retries, durability)
- [Cache Money](https://github.com/NetworkNerd1337/Cache-Money): caching with Redis (TTLs, stampedes, stale reads)
- [Trust No One](https://github.com/NetworkNerd1337/Trust-No-One): identity, auth and secrets with Keycloak and Vault
- [Hack Yourself](https://github.com/NetworkNerd1337/Hack-Yourself): web app security, attacking and then patching a vulnerable shop
- [Run It Again](https://github.com/NetworkNerd1337/Run-It-Again): configuration management with Ansible (idempotency, drift, roles)

More series live on the [Learning Labs](https://ryanthomashuff.com/learning-labs/) page.

## License

Apache-2.0. See [LICENSE](LICENSE).
