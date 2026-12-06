# Capstone — Launch day

Everything you have learned, at once. The shop launches today,
and the API is broken in five ways. Find them all, fix them all,
and prove it with one command.

## Goal

Find and fix five planted bugs — one from each of Labs 02, 03,
04, 05, and 06 — until the whole test suite goes green.

## The situation

It is launch morning. The Fern & Fable Books API is live, the
first customers are about to arrive, and last night's deploy broke
five things. The bug reports are already coming in:

1. **"Anyone can place orders."** A customer noticed the order
   endpoint works with no login at all. (Lab 02)
2. **"Books are missing from the catalogue."** A client paging
   through the book list counts 17 books. There are 20. (Lab 03)
3. **"A book costs minus five pounds."** A bad payload got through
   and is now sitting in the catalogue. (Lab 04)
4. **"Our app broke overnight."** A client reading `author` from
   v1 now gets nothing — the field changed name without warning.
   (Lab 05)
5. **"We were charged twice."** A customer retried an order after
   a dropped connection and got two orders for it. (Lab 06)

Five bugs, five labs. You know where each one lives.

## Break it

```bash
python capstone/break_it.py
```

This applies all five breaks at once. Then run the verifier and
read the failures — they are your bug list:

```bash
python capstone/verify.py
```

## Fix it

Work through the failures one at a time, using what the labs
taught you. A map, if you want it:

| Failure | Where to look | Lab |
| --- | --- | --- |
| Orders with no token return 201 | `create_order` in `app/main.py` — the auth dependency is gone | 02 |
| The cursor walk returns 17 books | `app/pagination.py` — the sort lost its tiebreaker and the cursor is a price, not an id | 03 |
| A negative price returns 201 | `BookCreate` in `app/models.py` — the constraints are gone | 04 |
| v1 returns `author_name` | `get_book_v1` in `app/main.py` — it serves the v2 shape | 05 |
| The same key twice creates two orders | `_place_order` in `app/main.py` — the idempotency lookup and save are disabled | 06 |

Fix each one, restart the server, and re-run the verifier after
each fix to watch the failure count fall. The verify script checks
the behaviour, not the code — any fix that makes the behaviour
right passes, even if it is not the fix the lab showed you.

## Check your work

```bash
python capstone/verify.py
```

All checks green means launch day is saved: the API answers on
`/health`, auth refuses and admits the right callers, the cursor
walk returns all 20 books exactly once, v1 and v2 serve their own
shapes, a negative price is refused, and a retried order creates
one order, not two.

If you get stuck, `python capstone/fix_it.py` applies all five
fixes at once — but the point of the capstone is finding them
yourself. Try to get at least three by hand before you reach for
it.

## What you learned

- Real outages are several small bugs at once, and the symptoms
  point at different parts of the system.
- The verify script is the source of truth: fix the behaviour,
  and the checks go green.
- Everything in this series composes: the envelope, auth,
  pagination, validation, versioning, and idempotency are separate
  mechanisms, and a working API needs all of them.
