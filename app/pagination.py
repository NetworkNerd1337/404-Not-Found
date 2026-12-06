"""Listing helpers: filtering, sorting, and pagination.

Two ways to page through a list:

- Offset paging: ``?limit=5&offset=10`` — simple, good for small
  lists and for jumping to a page number.
- Cursor paging: ``?limit=5&cursor=12`` — the cursor is the id of
  the last item on the previous page. The next page starts right
  after it, so it cannot skip or repeat an item even if rows are
  added or removed in between.

The rule that makes both of them correct (Lab 03): sort by the
requested field AND by id. The id is the tiebreaker. Two books can
share a price, but no two books share an id, so the order is
stable — the same request always returns the same page, and paging
through the whole list returns every item exactly once.
"""

from fastapi import HTTPException

SORT_FIELDS = {"title", "author", "price", "stock", "id"}


def paginate(
    items: list[dict],
    *,
    sort: str,
    limit: int,
    offset: int = 0,
    cursor: str | None = None,
) -> dict:
    """Return one page of items, plus the total and the next cursor."""
    if sort not in SORT_FIELDS:
        raise HTTPException(status_code=400, detail=f"Unknown sort field: {sort}")
    ordered = sorted(items, key=lambda x: (x[sort], x["id"]))
    start = offset
    if cursor is not None:
        idx = next(
            (i for i, item in enumerate(ordered) if str(item["id"]) == str(cursor)),
            None,
        )
        if idx is None:
            raise HTTPException(status_code=400, detail="Unknown cursor")
        start = idx + 1
    page = ordered[start : start + limit]
    next_cursor = (
        str(page[-1]["id"]) if page and start + limit < len(ordered) else None
    )
    return {
        "items": page,
        "total": len(ordered),
        "limit": limit,
        "offset": start,
        "next_cursor": next_cursor,
    }
