# Lab 01 — Your first endpoint

Build the habit every API client depends on: when a resource does
not exist, the API says so in the same shape it uses for every
other error. This lab is the series' namesake — a 404 that is
actually useful.

## Goal

Fetch one book by id, and make a missing book return a 404 in the
API's error envelope instead of a bare `{"detail": ...}` body.

## The concept, in plain language

An API endpoint is a function that takes a request and returns a
response. `GET /v1/books/1` returns book 1. `GET /v1/books/999`
asks for a book that does not exist, and the honest answer is
"404 Not Found".

But *how* the 404 is delivered matters as much as the status code.
Clients parse errors by code and shape. If success returns a book
object and failure returns a different shape every time, every
client has to guess. So this API has one error envelope for
everything:

```json
{"error": {"code": "not_found", "message": "Book not found"}}
```

The code is machine-readable (`not_found`, `unauthorized`,
`validation_error`), the message is human-readable. Every error in
this API — 400, 401, 403, 404, 409, 422, 429 — uses it. The
handlers that enforce that live in `app/errors.py`: one for raised
HTTP errors, one for Pydantic validation failures.

In FastAPI, a route signals an error by raising `HTTPException`.
The handler turns it into the envelope. A route that returns a
response object directly bypasses the handler entirely — which is
exactly the bug in this lab.

## Break it

```bash
python labs/01-first-endpoint/break_it.py
```

The script changes one thing in `app/main.py`, in the route that
fetches a single book. Read the diff it reports, then look at the
route:

```bash
curl http://127.0.0.1:8000/v1/books/999
```

You get a 404 — the status is right — but the body is
`{"detail": "Book not found"}`. The envelope is gone. A client
written against the envelope now sees a shape it does not
recognise, and a client that only checks the status code would
never notice anything changed. That is the insidious part: the bug
is invisible to anyone who does not read the body.

## Fix it

Open `app/main.py` and find `get_book_v1`. The broken version
returns a response directly:

```python
return JSONResponse(status_code=404, content={"detail": "Book not found"})
```

Replace it with the raise that lets the error handler do its job:

```python
raise HTTPException(status_code=404, detail="Book not found")
```

The rule: **raise errors, don't return them.** A raised
`HTTPException` flows through the handler in `app/errors.py`, which
renders the envelope. A returned response skips the handler, and
the envelope is lost. Restart the server (`run.sh` again, or stop
and start Uvicorn) and try the request again — the body should be
the envelope.

## Check your work

```bash
python labs/01-first-endpoint/verify.py
```

The checks: an existing book returns 200 with its title; a missing
book returns 404 in the envelope, with no bare `detail` key; a
non-numeric id returns 422 in the envelope; a missing order also
uses the envelope (a control — that endpoint was never broken).

If you get stuck, `python labs/01-first-endpoint/fix_it.py` applies
the fix for you.

## What you learned

- A route returns a resource, or raises an `HTTPException`.
- One error envelope, everywhere, so clients never guess.
- Returning an error response directly bypasses the handler — raise
  instead.
