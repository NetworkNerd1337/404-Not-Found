# Lab 03 — Listing: filter, sort, paginate

A list endpoint that returns everything works fine with 20 books.
It falls over with 20,000. This lab is about the three controls
that make lists work at scale — and the one mistake that makes
pages skip rows.

## The concept

Three controls, three jobs:

- **Filter** — `?category=Fiction` narrows the list.
- **Sort** — `?sort=price` orders the list. An unknown sort field
  returns a 400.
- **Paginate** — `?limit=5` takes five at a time. Two ways to ask
  for the next page: **offset** (`?limit=5&offset=5`, "skip the
  first five") and **cursor** (`?limit=5&cursor=12`, "start after
  the book with id 12", returned as `next_cursor`).

Two rules make both kinds of paging correct:

1. **Sort by the requested field AND by id.** The id is the
   tiebreaker. Several books share a price — four cost 12.99 — but
   no two books share an id, so (price, id) order is stable.
2. **The cursor must be an id, not a value of the sort field.** A
   price is not unique, so "everything after price 12.99" skips
   the books that cost exactly 12.99 and have not been seen yet.
   An id is unique, so "everything after id 12" skips nothing.

The helpers live in `app/pagination.py`.

## Break it

```bash
python labs/03-listing-pagination/break_it.py
```

The sort loses its id tiebreaker, the cursor is treated as a price
instead of an id, and `next_cursor` becomes the last item's price.
Walk the list with a cursor:

```bash
curl 'http://127.0.0.1:8000/v1/books?sort=price&limit=5'
curl 'http://127.0.0.1:8000/v1/books?sort=price&limit=5&cursor=12.99'
```

The first page ends with a book costing 12.99, and the cursor it
returns is `12.99`. The second page starts after every book
costing 12.99 — including the two you have not seen yet. They are
gone from the walk, and nothing errors: the pages look fine, they
are just incomplete.

## Fix it

In `app/pagination.py`, restore the stable sort, the resume by id,
and the cursor as the last item's id:

```python
ordered = sorted(items, key=lambda x: (x[sort], x["id"]))
```

```python
if cursor is not None:
    idx = next(
        (i for i, item in enumerate(ordered) if str(item["id"]) == str(cursor)),
        None,
    )
    if idx is None:
        raise HTTPException(status_code=400, detail="Unknown cursor")
    start = idx + 1
```

```python
next_cursor = (
    str(page[-1]["id"]) if page and start + limit < len(ordered) else None
)
```

Restart the server and walk the list again — all 20 books, each
exactly once.

## Check your work

```bash
python labs/03-listing-pagination/verify.py
```

A cursor walk and an offset walk each return all 20 books exactly
once in stable (price, id) order; an unknown sort field returns
400; an unknown cursor returns 400; `limit=0` returns 422;
filtering by category returns only Fiction books.

Next: [Lab 04 — Validation and errors](Lab-04-Validation-Errors)
