# Lab 02 — Auth tokens

Reads are public. Writes are not. This lab is about the two
different ways a request can be refused, and the one-line mistake
that removes the refusal entirely.

## Goal

Protect the order endpoint with a bearer token, so an
unauthenticated request gets a 401, a wrong-role request gets a
403, and the admin token gets through.

## The concept, in plain language

Authentication answers "who are you?" Authorisation answers "are
you allowed to do this?" They are different questions, and they
have different status codes:

- **401 Unauthorized** — the request has no token, or a token that
  does not exist. The server does not know who you are. The fix is
  to send a valid token.
- **403 Forbidden** — the token is real, but the role behind it is
  not allowed to do this. The server knows who you are, and the
  answer is still no. Sending the same token again will not help.

This API has two demo tokens (from Lab 00):

| Token | Role | Can write? |
| --- | --- | --- |
| `tok-admin-001` | admin | Yes |
| `tok-staff-002` | staff | No — read-only |

A client sends one in a header:

```
Authorization: Bearer tok-admin-001
```

In FastAPI, the check is a dependency: the route declares
`current_user: dict = Depends(require_role("admin"))`, and FastAPI
runs that function before the route body. If it raises, the route
never runs. The check lives in `app/auth.py`.

## Break it

```bash
python labs/02-auth-tokens/break_it.py
```

The script removes the auth dependency from the order-creation
route — one argument deleted from one function signature. Now try
to create an order with no token at all:

```bash
curl -X POST http://127.0.0.1:8000/v1/orders \
  -H 'Content-Type: application/json' \
  -d '{"customer_id": 1, "items": [{"book_id": 1, "qty": 1}]}'
```

It returns 201. Anyone on the internet can now create orders in
the shop. The route still works perfectly — that is what makes this
bug dangerous. Nothing looks broken. The only sign is the missing
check, and you have to read the route to see it.

## Fix it

Open `app/main.py` and find `create_order` (the `/v1/orders` POST
route). The broken signature is:

```python
def create_order(payload: OrderCreate, request: Request):
```

Restore the dependency:

```python
def create_order(payload: OrderCreate, request: Request, current_user: dict = Depends(require_role("admin"))):
```

The parameter is never used in the function body — its job is to
run before the body does. That is the whole point of a dependency:
it guards the route, and the route does not have to think about
auth at all. Restart the server and try the three cases:

```bash
# no token -> 401
curl -X POST http://127.0.0.1:8000/v1/orders \
  -H 'Content-Type: application/json' \
  -d '{"customer_id": 1, "items": [{"book_id": 1, "qty": 1}]}'

# staff token -> 403
curl -X POST http://127.0.0.1:8000/v1/orders \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer tok-staff-002' \
  -d '{"customer_id": 1, "items": [{"book_id": 1, "qty": 1}]}'

# admin token -> 201
curl -X POST http://127.0.0.1:8000/v1/orders \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer tok-admin-001' \
  -d '{"customer_id": 1, "items": [{"book_id": 1, "qty": 1}]}'
```

## Check your work

```bash
python labs/02-auth-tokens/verify.py
```

The checks: no token 401, made-up token 401, staff token 403,
admin token 201 — plus two controls, that reads stay public and
that creating a book still requires a token (that endpoint was
never broken).

If you get stuck, `python labs/02-auth-tokens/fix_it.py` applies
the fix for you.

## What you learned

- 401 means "I don't know who you are"; 403 means "I know, and
  the answer is no".
- A dependency guarding a route is load-bearing even though the
  route body never uses it.
- A missing auth check is invisible in normal use — the endpoint
  works fine, for everyone, which is the problem.
