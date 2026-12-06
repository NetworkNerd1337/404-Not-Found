# Lab 02 — Auth tokens

Reads are public. Writes are not. This lab is about the two
different ways a request can be refused, and the one-line mistake
that removes the refusal entirely.

## The concept

Authentication answers "who are you?" Authorisation answers "are
you allowed to do this?" They have different status codes:

- **401 Unauthorized** — no token, or a token that does not exist.
  The server does not know who you are.
- **403 Forbidden** — a real token, but the wrong role for the job.
  The server knows who you are, and the answer is still no.

Demo tokens: `tok-admin-001` (admin, can write) and `tok-staff-002`
(staff, read-only). A client sends one in a header:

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
route. Now create an order with no token at all:

```bash
curl -X POST http://127.0.0.1:8000/v1/orders \
  -H 'Content-Type: application/json' \
  -d '{"customer_id": 1, "items": [{"book_id": 1, "qty": 1}]}'
```

It returns 201. Anyone on the internet can now create orders.
The route still works perfectly — that is what makes this bug
dangerous. Nothing looks broken.

## Fix it

In `app/main.py`, find `create_order` (the `/v1/orders` POST route)
and restore the dependency:

```python
def create_order(payload: OrderCreate, request: Request, current_user: dict = Depends(require_role("admin"))):
```

The parameter is never used in the function body — its job is to
run before the body does. Restart the server and try the three
cases: no token gives 401, the staff token gives 403, the admin
token gives 201.

## Check your work

```bash
python labs/02-auth-tokens/verify.py
```

No token 401, made-up token 401, staff token 403, admin token 201
— plus two controls, that reads stay public and that creating a
book still requires a token.

Next: [Lab 03 — Listing: filter, sort, paginate](Lab-03-Listing-Pagination)
