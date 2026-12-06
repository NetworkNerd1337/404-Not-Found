# Lab 04 — Validation and errors

An API that accepts anything will eventually store something
impossible — a book that costs minus five pounds, an order for
zero copies. This lab is about refusing bad input at the door,
and refusing it in the same shape every time.

## Goal

Make bad payloads come back as 422 in the error envelope, and good
payloads pass through untouched.

## The concept, in plain language

Validation is the API checking the request before it does any work:
is every required field present, is the price a number above zero,
is the quantity at least one? In FastAPI, the check is not code you
write in the route — it is the Pydantic model the route declares.
`POST /v1/books` takes a `BookCreate`, and FastAPI validates the
JSON against it before the route body ever runs. The constraints
live in `app/models.py`:

```python
price: float = Field(gt=0)
stock: int = Field(ge=0)
title: str = Field(min_length=1)
```

A price must be greater than zero. Stock must be zero or more. A
title must not be empty. Break any of them and FastAPI answers 422
— "Unprocessable Entity", the status code that means "I understood
the request, but the content is invalid". And because the validation
handler in `app/errors.py` converts it, the 422 comes back in the
envelope, not in FastAPI's default `{"detail": [...]}` shape:

```json
{"error": {"code": "validation_error", "message": "body.price: Input should be greater than 0"}}
```

The important part is not the exact message — it is that the shape
is the same shape every other error uses, so a client handles all
errors one way.

## Break it

```bash
python labs/04-validation-errors/break_it.py
```

The script strips the constraints from `BookCreate` in
`app/models.py`. The fields are still required, but nothing about
their values is checked any more. Try it:

```bash
curl -X POST http://127.0.0.1:8000/v1/books \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer tok-admin-001' \
  -d '{"title": "Free Money", "author": "Nobody", "isbn": "978-0-00-000003-1", "price": -5, "stock": -2, "category": "Fiction"}'
```

It returns 201. The shop now sells a book for minus five pounds
with minus two in stock. Nothing downstream will make sense of
that — the order total goes negative, the stock count goes more
negative — and the bad data is already stored. Validation exists
precisely so nonsense never gets this far.

## Fix it

Open `app/models.py` and restore the constraints on `BookCreate`:

```python
class BookCreate(BaseModel):
    """Payload for creating a book."""

    title: str = Field(min_length=1)
    author: str = Field(min_length=1)
    isbn: str = Field(min_length=1)
    price: float = Field(gt=0)
    stock: int = Field(ge=0)
    category: str = Field(min_length=1)
```

Restart the server and send the bad payload again — 422, in the
envelope. Note what you did not have to change: the route, the
error handler, and the client all stay exactly as they were. The
model is the single place where "what counts as a valid book" is
decided, and every endpoint that takes a book gets the check for
free.

## Check your work

```bash
python labs/04-validation-errors/verify.py
```

The checks: a negative price, a negative stock, an empty title,
and a missing field all return 422 in the envelope; a good payload
returns 201; an order line with quantity 0 returns 422 (a control
— that model was never broken).

If you get stuck, `python labs/04-validation-errors/fix_it.py`
applies the fix for you.

## What you learned

- Validation belongs in the model, not in the route — one place,
  enforced everywhere the model is used.
- 422 means "understood, but invalid", and it uses the same error
  envelope as everything else.
- Bad data accepted once is stored forever. Refuse it at the door.
