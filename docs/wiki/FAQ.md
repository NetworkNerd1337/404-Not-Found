# FAQ

**Do I need Docker?**
No. This series is pure Python: FastAPI, Uvicorn, pytest. If you
have Python 3.12 or newer, you have everything you need.

**Do I need to know FastAPI already?**
No. Lab 00 assumes nothing, and each lab explains the concept in
plain language before it breaks anything. Some Python helps.

**How long does a lab take?**
About 30–45 minutes each. The capstone takes a bit longer — it is
five bugs at once.

**What if I break something I cannot fix?**
Run the lab's `fix_it.py`, or `python labs/reset-all.py` to restore
the whole app. The seed data reloads from `data/seed.json` on every
restart, so nothing you do is permanent.

**Where do I start?**
Lab 00, then in order. The capstone assumes Labs 01–06.

**Why is the error always the same shape?**
Because clients parse errors by code and shape. One envelope for
every error — 400, 401, 403, 404, 409, 422, 429 — means a client
handles all errors one way. See [Lab 01](Lab-01-First-Endpoint)
and [The API](The-API).

**Why does the API use demo tokens instead of real auth?**
The tokens exist so the labs can teach how auth behaves, not how
to operate it. A real API would check tokens against a database or
an identity provider, never hardcode them. See
[Lab 02](Lab-02-Auth-Tokens).

**Why is the data in memory instead of a database?**
It keeps the series laptop-only and makes every lab start from the
same known state. The SQL series (SELECT * FROM Chaos) covers
databases; this series covers the API layer on top. See
[The Data](The-Data).

**Can I use the API for my own project?**
Yes — MIT licence. But it is a teaching tool, not a product: no
real auth, no persistence, no deployment. Do not put it on the
public internet as-is.

**How do I report a mistake in a lab?**
Open an issue on the repo with the lab name, the command you ran,
and the full output. See [Contributing](Contributing).

Next: [Glossary](Glossary)
