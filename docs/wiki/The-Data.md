# The Data

What is in the seed file, and why it is shaped the way it is.

## The shop

Fern & Fable Books is a fictional online bookstore. It exists so
the labs have realistic data to work with — real titles, real
prices, real relationships between books, customers, and orders —
without any of it being real. Learners who did the
SELECT * FROM Chaos series already know this shop: the SQL series
uses the same fictional bookstore, one layer down. The API series
is the layer on top.

## The seed file

`data/seed.json` holds 20 books, 10 customers, and 15 orders. The
server loads it into memory at startup and never writes it back,
so restarting the server always restores the same data.

### Books

Each book has an id, title, author, ISBN, price, stock count, and
category. Categories are Fiction, Science, Technology, Nature,
Crafts, Cooking, and History.

The prices are deliberate: several books share a price. Four books
cost 12.99, three cost 9.99, three cost 14.99, two cost 19.99, two
cost 29.99. Those ties are what makes Lab 03's pagination bug
possible — a cursor based on a price skips the books that share
it. If every price were unique, the bug would never show.

### Customers

Ten customers, each with an id, a name, and an email address.
Orders reference customers by id.

### Orders

Fifteen orders, each with an id, a customer id, a list of order
lines (book id and quantity), a total, and a status (`placed`,
`shipped`, or `delivered`). Every total is the sum of its lines at
the books' catalogue prices — the same arithmetic the order
endpoint performs when it creates an order.

## The in-memory store

`app/store.py` loads the seed file into plain dictionaries and
keeps them in memory. `reset()` reloads the seed, discarding any
changes. The tests and the lab verify scripts use fresh app
instances, so each one starts from the seed data.

Nothing is persisted. That is a deliberate choice for a teaching
API: it keeps the series laptop-only, and it means a broken
experiment never corrupts anything permanent. Restart the server
and the shop is whole again.

Next: [Troubleshooting](Troubleshooting)
