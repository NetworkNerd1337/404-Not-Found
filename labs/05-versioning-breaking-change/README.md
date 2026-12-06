# Lab 05 — Versioning and the breaking change

Every API changes. The question is whether the change breaks the
clients that already exist. This lab is about shipping a change
without breaking anyone.

## Goal

Ship v2 of the API with a renamed field, keep v1 working exactly
as before, and mark v1 as deprecated so clients know to move.

## The concept, in plain language

A breaking change is any change that makes an existing client's
requests fail or its parsing break: renaming a field, removing a
field, changing a field's type, changing what a status code means.
Renaming `author` to `author_name` is a breaking change — a client
that reads `book["author"]` gets nothing after the rename.

The fix is versioning: the old behaviour keeps living at one URL,
and the new behaviour lives at another.

- `GET /v1/books/1` returns the book with `author`, exactly as it
  always has.
- `GET /v2/books/1` returns the same book with `author_name`.

Two serializers, two routes, one store. The serializers live in
`app/main.py` (`book_v1` and `book_v2`) and the models in
`app/models.py` (`Book` and `BookV2`). Nothing about the data
changes — only the shape it is served in.

Versioning alone is not enough. Clients need to know v1 is going
away, and when. So every v1 response carries three headers:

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
was coming — the rename went out with no version bump, no
deprecation, no warning. This is the most common way a real API
breaks its users: a "small" rename, shipped directly to the only
version that exists.

## Fix it

Open `app/main.py` and find `get_book_v1`. The broken version
returns the v2 shape:

```python
return book_v2(book)
```

Restore the v1 serializer:

```python
return book_v1(book)
```

That is the whole fix — one function call. The v1 route serves
the old shape again, the v2 route keeps serving the new one, and
the deprecation middleware (which was never touched) keeps telling
v1 clients where to go. Restart the server and compare the two
versions again: v1 has `author` and the headers, v2 has
`author_name` and no headers.

## Check your work

```bash
python labs/05-versioning-breaking-change/verify.py
```

The checks: v1 returns `author` and not `author_name`; v1
carries `Deprecation`, `Sunset`, and `Link` headers; v2 returns
`author_name` and not `author`, with no `Deprecation` header; and
every book in each version's list has the right field.

If you get stuck, `python labs/05-versioning-breaking-change/fix_it.py`
applies the fix for you.

## What you learned

- A rename is a breaking change. Ship it as a new version, never
  in place.
- Versioning is two serializers and two routes over one store.
- Deprecation headers are how you tell clients to move, months
  before the old version goes away.
