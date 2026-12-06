# Lab 04 — Validation and errors

An API that accepts anything will eventually store something
impossible — a book that costs minus five pounds, an order for
zero copies. This lab is about refusing bad input at the door,
and refusing it in the same shape every time.

## The concept

Validation is the API checking the request before it does any
work. In FastAPI, the check is not code you write in the route —
it is the Pydantic model the route declares. `POST /v1/books`
takes a `BookCreate`, and FastAPI validates the JSON against it
before the route body ever runs. The constraints live in
`app/models.py`:

```python
price: float = Field(gt=0)
stock: int = Field(ge=0)
title: str = Field(min_length=1)
```

Break any of them and FastAPI answers 422 — "Unprocessable
Entity", the status code that means "I understood the request, but
the content is invalid". The validation handler in `app/errors.py`
converts it into the envelope, not FastAPI's default
`{"detail": [...]}` shape:

```json
{"error": {"code": "validation_error", "message": "body.price: Input should be greater than 0"}}
```

## Break it

```bash
python labs/04-validation-errors/break_it.py
```

The script strips the constraints from `BookCreate`. Try it:

```bash
curl -X POST http://127.0.0.1:8000/v1/books \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer tok-admin-001' \
  -d '{"title": "Free Money", "author": "Nobody", "isbn": "978-0-00-000003-1", "price": -5, "stock": -2, "category": "Fiction"}'
```

It returns 201. The shop now sells a book for minus five pounds
with minus two in stock, and the bad data is already stored.

## Fix it

In `app/models.py`, restore the constraints on `BookCreate`:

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
envelope. Note what you did not change: the route, the error
handler, and the client all stay exactly as they were. The model
is the single place where "what counts as a valid book" is
decided.

## Check your work

```bash
python labs/04-validation-errors/verify.py
```

A negative price, a negative stock, an empty title, and a missing
field all return 422 in the envelope; a good payload returns 201;
an order line with quantity 0 returns 422.

Next: [Lab 05 — Versioning and the breaking change](Lab-05-Versioning-Breaking-Change)
