"""In-memory store for the Fern & Fable Books API.

The data lives in data/seed.json and is loaded into plain dicts at
startup. Nothing is persisted: restart the server (or call reset())
and the seed data is back. That is deliberate — every lab starts
from the same known state, and a broken experiment never corrupts
anything permanent.
"""

import copy
import json
from pathlib import Path

SEED_PATH = Path(__file__).resolve().parent.parent / "data" / "seed.json"


class Store:
    """Holds books, customers, and orders in memory."""

    def __init__(self) -> None:
        self.books: dict[int, dict] = {}
        self.customers: dict[int, dict] = {}
        self.orders: dict[int, dict] = {}
        self.next_order_id = 1
        self.next_book_id = 1
        self.load()

    def load(self) -> None:
        """(Re)load the seed file, discarding any changes."""
        with open(SEED_PATH, encoding="utf-8") as f:
            seed = json.load(f)
        self.books = {book["id"]: copy.deepcopy(book) for book in seed["books"]}
        self.customers = {
            customer["id"]: copy.deepcopy(customer)
            for customer in seed["customers"]
        }
        self.orders = {
            order["id"]: copy.deepcopy(order) for order in seed["orders"]
        }
        self.next_order_id = max(self.orders) + 1 if self.orders else 1
        self.next_book_id = max(self.books) + 1 if self.books else 1

    def reset(self) -> None:
        """Restore the seed data. Used by the tests and the labs."""
        self.load()

    def create_order(self, customer_id: int, items: list[dict]) -> dict:
        """Create an order, pricing each line from the book catalogue.

        Raises KeyError if the customer or any book does not exist.
        """
        if customer_id not in self.customers:
            raise KeyError(f"customer {customer_id} does not exist")
        total = 0.0
        lines = []
        for item in items:
            book = self.books.get(item["book_id"])
            if book is None:
                raise KeyError(f"book {item['book_id']} does not exist")
            total += round(book["price"] * item["qty"], 2)
            lines.append({"book_id": item["book_id"], "qty": item["qty"]})
        order = {
            "id": self.next_order_id,
            "customer_id": customer_id,
            "items": lines,
            "total": round(total, 2),
            "status": "placed",
        }
        self.orders[order["id"]] = order
        self.next_order_id += 1
        return copy.deepcopy(order)

    def create_book(self, data: dict) -> dict:
        """Add a book and return it with its new id."""
        book = {"id": self.next_book_id, **data}
        self.books[book["id"]] = copy.deepcopy(book)
        self.next_book_id += 1
        return copy.deepcopy(book)
