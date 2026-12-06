# Lab 06 — Rate limits and idempotency

Two things happen to every real API: clients retry requests they
are not sure went through, and clients (or attackers) send too
many requests. This lab is about surviving both.

## The concept

**Idempotency** answers a simple question: if the client sends the
same request twice, does it happen twice? For a `GET`, naturally
no. For a `POST` that creates an order, yes — unless the API does
something about it. And clients *will* send it twice: a dropped
connection looks exactly like a failed request, so a careful
client retries.

The fix is an `Idempotency-Key` header. The client invents a
unique key per order attempt:

```
Idempotency-Key: order-attempt-7f3a
```

The server remembers the first response for that key. The same key
with the same body returns the stored response — with an
`Idempotency-Replayed: true` header — and creates nothing. The
same key with a different body is a client bug, and the server
answers 409. No key means the request is processed normally. The
store lives in `app/idempotency.py`.

**Rate limiting** answers how many requests one client is allowed
in a window. This API allows 5 order creations per 60 seconds per
token. The sixth gets a 429 — "Too Many Requests" — with a
`Retry-After` header saying how many seconds to wait, and the
error envelope. The limiter lives in `app/ratelimit.py`.

Note the order of the two checks in the order route: the
idempotency lookup runs *before* the rate limiter. A retry is a
client being polite, and replaying a stored response should not
count against its limit.

## Break it

```bash
python labs/06-rate-limits-idempotency/break_it.py
```

The rate limiter call is commented out, and the idempotency
lookup and save are disabled. Create the same order twice with
the same key:

```bash
curl -X POST http://127.0.0.1:8000/v1/orders \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer tok-admin-001' \
  -H 'Idempotency-Key: lab06-demo-1' \
  -d '{"customer_id": 1, "items": [{"book_id": 1, "qty": 1}]}'
```

Run it twice. The two responses have different order ids — the
shop just sold the same order twice. And you can run it twenty
times in a row with no 429.

## Fix it

In `app/main.py`, find `_place_order` and restore the idempotency
lookup, the rate-limit check, and the save:

```python
if key:
    replay = idempotency.lookup(key, fingerprint)
    if replay is not None:
        status, body = replay
        return JSONResponse(
            status_code=status,
            content=body,
            headers={"Idempotency-Replayed": "true"},
        )
limiter.check(client_key(request))
```

and, after the order is created:

```python
if key:
    idempotency.save(key, fingerprint, 201, order)
```

Restart the server and repeat the two requests with the same key:
same order id both times, the second marked
`Idempotency-Replayed: true`. Then send six rapid orders without
a key: the first five succeed, the sixth returns 429.

## Check your work

```bash
python labs/06-rate-limits-idempotency/verify.py
```

The same key twice returns one order and a replay header; the
same key with a different body returns 409; two identical POSTs
with no key create two orders; five rapid orders succeed and the
sixth returns 429 with `Retry-After` and the envelope.

Next: [Capstone — Launch day](Capstone-Launch-Day)
