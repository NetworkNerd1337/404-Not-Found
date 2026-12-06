# Lab 03 — Listing: filter, sort, paginate

A list endpoint that returns everything works fine with 20 books.
It falls over with 20,000. This lab is about the three controls
that make lists work at scale — and the one mistake that makes
pages skip rows.

## Goal

Page through the whole book list, by cursor and by offset, and get
every book exactly once, in a stable order.

## The concept, in plain language

Three controls, three jobs:

- **Filter** — `?category=Fiction` narrows the list. (This API
  filters by category in the same way; try it.)
- **Sort** — `?sort=price` orders the list. The sort field must be
  one the API knows, or you get a 400.
- **Paginate** — `?limit=5` takes five at a time instead of all
  twenty. Two ways to ask for the next page:

  - **Offset**: `?limit=5&offset=5` — "skip the first five". Simple,
    good for jumping to a page number.
  - **Cursor**: `?limit=5&cursor=12` — "start after the book with
    id 12". The cursor is the id of the last item on the previous
    page, and the API returns it as `next_cursor`.

The rule that makes both of them correct: **sort by the requested
field AND by id**. The id is the tiebreaker. Several books share a
price — four of them cost 12.99 — but no two books share an id, so
(price, id) order is stable: the same request always returns the
same page. Without the tiebreaker, the order of tied rows is
unspecified, and paging can repeat or skip them.

The cursor has a matching rule: **the cursor must be an id, not a
value of the sort field**. A price is not unique — three books cost
9.99 — so "everything after price 12.99" skips the books that cost
exactly 12.99 and have not been seen yet. An id is unique, so
"everything after id 12" skips nothing. The helpers live in
`app/pagination.py`.

## Break it

```bash
python labs/03-listing-pagination/break_it.py
```

The script changes three things in `app/pagination.py`: the sort
loses its id tiebreaker, the cursor is treated as a price instead
of an id, and `next_cursor` becomes the last item's price instead
of its id. Walk the list with a cursor and watch books vanish:

```bash
curl 'http://127.0.0.1:8000/v1/books?sort=price&limit=5'
curl 'http://127.0.0.1:8000/v1/books?sort=price&limit=5&cursor=12.99'
```

The first page ends with a book that costs 12.99, and the cursor
it returns is `12.99`. The second page starts after every book
costing 12.99 — including the two 12.99 books you have not seen
yet. They are gone from the walk, and nothing errors: the pages
look fine, they are just incomplete. A client that trusts the
walk now has a catalogue with holes in it.

## Fix it

Open `app/pagination.py` and restore the three lines:

```python
ordered = sorted(items, key=lambda x: (x[sort], x["id"]))
```

The cursor must resume by id:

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

And the next cursor must be the last item's id:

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

The checks: a cursor walk returns all 20 books exactly once in
stable (price, id) order; an offset walk does the same; an unknown
sort field returns 400; an unknown cursor returns 400; `limit=0`
returns 422; the first page reports the full total of 20.

If you get stuck, `python labs/03-listing-pagination/fix_it.py`
applies the fix for you.

## What you learned

- Sort by the field AND by id — the id is the tiebreaker that
  makes the order stable.
- A cursor must be a unique key (an id), never a value that ties
  (a price).
- A pagination bug does not error. It returns pages that look
  fine and quietly lose rows.
