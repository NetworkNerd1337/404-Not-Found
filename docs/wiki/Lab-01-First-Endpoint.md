# Lab 01 — Your first endpoint

Build the habit every API client depends on: when a resource does
not exist, the API says so in the same shape it uses for every
other error. This lab is the series' namesake — a 404 that is
actually useful.

## The concept

`GET /v1/books/1` returns book 1. `GET /v1/books/999` asks for a
book that does not exist, and the honest answer is 404 Not Found.
But *how* the 404 is delivered matters as much as the status code:
this API has one error envelope for everything:

```json
{"error": {"code": "not_found", "message": "Book not found"}}
```

The code is machine-readable, the message is human-readable. Every
error in this API — 400, 401, 403, 404, 409, 422, 429 — uses it.
The handlers that enforce that live in `app/errors.py`.

In FastAPI, a route signals an error by raising `HTTPException`.
The handler turns it into the envelope. A route that returns a
response object directly bypasses the handler entirely — which is
exactly the bug in this lab.

## Break it

```bash
python labs/01-first-endpoint/break_it.py
```

Then:

```bash
curl http://127.0.0.1:8000/v1/books/999
```

You get a 404 — the status is right — but the body is
`{"detail": "Book not found"}`. The envelope is gone. A client
written against the envelope now sees a shape it does not
recognise, and a client that only checks the status code would
never notice anything changed.

## Fix it

In `app/main.py`, find `get_book_v1` and replace the returned
response with the raise that lets the error handler do its job:

```python
raise HTTPException(status_code=404, detail="Book not found")
```

The rule: **raise errors, don't return them.** Restart the server
and try the request again — the body should be the envelope.

## Check your work

```bash
python labs/01-first-endpoint/verify.py
```

An existing book returns 200 with its title; a missing book
returns 404 in the envelope, with no bare `detail` key; a
non-numeric id returns 422 in the envelope; a missing order also
uses the envelope (a control — that endpoint was never broken).

Next: [Lab 02 — Auth tokens](Lab-02-Auth-Tokens)
