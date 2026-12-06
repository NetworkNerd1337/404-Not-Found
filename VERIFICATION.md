# Verification

How this series was verified, what the results were, and what was
not verified live.

## Pinned versions

| Package | Version |
| --- | --- |
| Python | 3.12.3 (local build), 3.13 (CI) |
| fastapi | 0.165.2 |
| uvicorn | 0.55.0 |
| httpx | 0.29.0 |
| pytest | 9.2.0 |
| PyYAML | 6.0.4 |

## Local verification

A fresh virtualenv was created and `pip install -r requirements.txt`
run. Then:

- **pytest: all tests pass.** Baseline app tests, one drill per lab
  (break makes verify fail, fix makes it pass), the capstone drill,
  the reset-all drill, and the docs checks (wiki Next chain, wiki
  links, README lab table, no forbidden attribution).
- **Live server:** Uvicorn was started on 127.0.0.1:8000 and the
  main endpoints were curled: `/health` (200), `/v1/books` (20
  books), `/v1/books/999` (404 in the envelope), `/docs` (200).
- **Break/fix cycle:** every lab's break-it script was run against
  a copy of the tree, its verify script failed, its fix-it script
  was run, and its verify script passed. The capstone's broken
  state fails exactly five checks (auth x2, pagination, versioning,
  validation, idempotency) and passes after the fix.
- **YAML:** every `.yml` file parses. **JSON:** `data/seed.json`
  parses (20 books, 10 customers, 15 orders). **Shell:** `bash -n`
  passes on `run.sh`.
- **Grep:** clean for attribution words and leftover markers
  outside the tests.

## Bugs found during the build

1. **Unmatched routes bypassed the error envelope.** A request to
   a path with no route returned FastAPI's default
   `{"detail": "Not Found"}`. Cause: the router raises Starlette's
   `HTTPException` for an unmatched path, while routes raise
   FastAPI's subclass — and the handler was only registered for
   FastAPI's class. Fix: register the handler for both classes in
   `create_app()`. The test `test_unknown_route_uses_envelope`
   covers it.
2. **The capstone scripts imported the wrong module path.** The
   capstone's break-it and fix-it scripts inserted the repo root
   into `sys.path` and imported `_common`, which lives in `labs/`.
   Both failed silently (stderr was discarded in the first test
   run) and the capstone drill passed vacuously — the verify script
   passed because nothing had been broken. Fix: insert the `labs/`
   directory into `sys.path`. The capstone drill now asserts at
   least five failing checks on the broken state, so a silent
   no-op break cannot pass again.
3. **The Lab 03 README claimed a category filter the app did not
   have.** Fix: the filter was added to the v1 and v2 book list
   routes, and covered by a test and a verify check.
4. **Starlette's TestClient deprecation warning.** Starlette 1.x
   warns on importing its TestClient with httpx installed. The
   first attempt at silencing it in `pytest.ini` did nothing,
   because the warning class is a `UserWarning`, not a
   `DeprecationWarning`. Fix: filter on `UserWarning` with the
   exact message.

## What was not verified live

- **CI on GitHub.** The workflows are written from the proven
  pattern used by the earlier series (same actions versions, same
  wiki publish flow), but the CI run itself happens after the push.
- **The wiki on GitHub.** The pages live in `docs/wiki/` and the
  Next chain was verified locally; the publish happens through the
  wiki workflow after the push.

## Example outputs

Health check:

```json
{"status": "ok", "version": "1.0.0"}
```

Missing book:

```json
{"error": {"code": "not_found", "message": "Book not found"}}
```

Rate limit (sixth rapid order):

```json
{"error": {"code": "rate_limited", "message": "Too many requests"}}
```

with a `Retry-After` header.
