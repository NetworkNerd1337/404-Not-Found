# Lab 05 — Versioning and the breaking change

Every API changes. The question is whether the change breaks the
clients that already exist. This lab is about shipping a change
without breaking anyone.

## The concept

A breaking change is any change that makes an existing client's
requests fail or its parsing break: renaming a field, removing a
field, changing a field's type. Renaming `author` to `author_name`
is a breaking change — a client that reads `book["author"]` gets
nothing after the rename.

The fix is versioning: the old behaviour keeps living at one URL,
and the new behaviour lives at another.

- `GET /v1/books/1` returns the book with `author`, exactly as it
  always has.
- `GET /v2/books/1` returns the same book with `author_name`.

Two serializers, two routes, one store. The serializers live in
`app/main.py` (`book_v1` and `book_v2`) and the models in
`app/models.py` (`Book` and `BookV2`).

Versioning alone is not enough. Every v1 response carries three
headers:

- `Deprecation: true` — this version is deprecated.
- `Sunset: Sat, 01 Aug 2027 00:00:00 GMT` — the date after which
  v1 stops answering.
- `Link: </v2/books>; rel="successor-version"` — where to go
  instead.

A client can read those headers and warn its owner, months before
anything breaks. The headers are added by a middleware in
`app/main.py` that runs on every `/v1/` response.

## Break it

```bash
python labs/05-versioning-breaking-change/break_it.py
```

The script ships the rename in place: the v1 route now returns
the v2 shape. Compare the two versions:

```bash
curl http://127.0.0.1:8000/v1/books/1
curl http://127.0.0.1:8000/v2/books/1
```

They are identical now, and both say `author_name`. Every v1
client that reads `author` is broken, and nothing told them it
was coming.

## Fix it

In `app/main.py`, find `get_book_v1` and restore the v1
serializer:

```python
return book_v1(book)
```

That is the whole fix — one function call. The v1 route serves
the old shape again, the v2 route keeps serving the new one, and
the deprecation middleware keeps telling v1 clients where to go.

## Check your work

```bash
python labs/05-versioning-breaking-change/verify.py
```

v1 returns `author` and not `author_name`, and carries
`Deprecation`, `Sunset`, and `Link` headers; v2 returns
`author_name` and not `author`, with no `Deprecation` header; and
every book in each version's list has the right field.

Next: [Lab 06 — Rate limits and idempotency](Lab-06-Rate-Limits-Idempotency)
