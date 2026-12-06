# Lab 06 — Rate limits and idempotency

Two things happen to every real API: clients retry requests they
are not sure went through, and clients (or attackers) send too
many requests. This lab is about surviving both.

## Goal

Make a retried order creation return the first order instead of
creating a second one, and make the sixth rapid order return a
429 with a Retry-After header.

## The concept, in plain language

**Idempotency** answers a simple question: if the client sends the
same request twice, does it happen twice? For a `GET`, the answer
is naturally no — reading changes nothing. For a `POST` that
creates an order, the answer is yes, unless the API does something
about it. And clients *will* send it twice: a dropped connection
looks exactly like a failed request, so a careful client retries.
Without idempotency, the retry creates a second order, charges
the customer twice, and ships two copies.

The fix is an `Idempotency-Key` header. The client invents a
unique key per order attempt and sends it with the request:

```
Idempotency-Key: order-attempt-7f3a
```

The server remembers the first response for that key. If the same
key arrives again with the same body, the server returns the stored
response — with an `Idempotency-Replayed: true` header — and creates
nothing. If the same key arrives with a *different* body, that is
a client bug, and the server answers 409. If there is no key, the
request is processed normally. The store lives in
`app/idempotency.py`; the key is a hash of the request body, so a
changed body is caught even if the key is reused.

**Rate limiting** answers a different question: how many requests
is one client allowed in a window? This API allows 5 order
creations per 60 seconds per token. The sixth gets a 429 — "Too
Many Requests" — with a `Retry-After` header saying how many
seconds to wait, and the error envelope. The limiter lives in
`app/ratelimit.py` and counts in a sliding window: old requests
fall out of the window as time passes.

Note the order of the two checks in the order route: the
idempotency lookup runs *before* the rate limiter. A retry is a
client being polite, and replaying a stored response should not
count against its limit.

## Break it

```bash
python labs/06-rate-limits-idempotency/break_it.py
```

The script disables both protections in `app/main.py`: the rate
limiter call is commented out, and the idempotency lookup and save
are disabled. Now create the same order twice with the same key:

```bash
curl -X POST http://127.0.0.1:8000/v1/orders \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer tok-admin-001' \
  -H 'Idempotency-Key: lab06-demo-1' \
  -d '{"customer_id": 1, "items": [{"book_id": 1, "qty": 1}]}'
```

Run it twice. The two responses have different order ids — the
shop just sold the same order twice. And you can run it twenty
times in a row with no 429: nothing is limiting anyone.

## Fix it

Open `app/main.py` and find `_place_order`. Restore the three
lines the break removed:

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
same order id both times, the second marked `Idempotency-Replayed:
true`, and the order list grows by one, not two. Then send six
rapid orders without a key: the first five succeed, the sixth
returns 429 with a `Retry-After` header.

## Check your work

```bash
python labs/06-rate-limits-idempotency/verify.py
```

The checks: the same key twice returns one order and a replay
header; the same key with a different body returns 409; two
identical POSTs with no key create two orders; five rapid orders
succeed and the sixth returns 429 with `Retry-After` and the
envelope. The rate-limit checks run against a fresh app, so the
earlier requests in the script do not count against the limit.

If you get stuck, `python labs/06-rate-limits-idempotency/fix_it.py`
applies the fix for you.

## What you learned

- A retry is not a new request. An idempotency key makes the
  server treat it as the same one.
- A replay must not count against the rate limit — check the key
  first, limit second.
- 429 is a polite refusal: it tells the client how long to wait,
  in the same envelope as every other error.
