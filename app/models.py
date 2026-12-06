"""Pydantic v2 models for the Fern & Fable Books API.

The constraints on these models are the API's first line of defence:
a book cannot have a negative price, an order line cannot have a
quantity of zero. FastAPI validates incoming JSON against these
models before any route code runs, and a bad payload comes back as
a 422 in the error envelope (see errors.py).
"""

from pydantic import BaseModel, Field


class BookCreate(BaseModel):
    """Payload for creating a book."""

    title: str = Field(min_length=1)
    author: str = Field(min_length=1)
    isbn: str = Field(min_length=1)
    price: float = Field(gt=0)
    stock: int = Field(ge=0)
    category: str = Field(min_length=1)


class Book(BookCreate):
    """A book as stored, with its id."""

    id: int


class BookV2(BaseModel):
    """A book as v2 of the API returns it.

    v2 renames ``author`` to ``author_name``. Same data, new field
    name. v1 keeps returning ``author`` — that is the whole point of
    versioning (see Lab 05).
    """

    id: int
    title: str
    author_name: str
    isbn: str
    price: float
    stock: int
    category: str


class Customer(BaseModel):
    """A customer."""

    id: int
    name: str
    email: str


class OrderItem(BaseModel):
    """One line of an order: a book and how many copies."""

    book_id: int
    qty: int = Field(ge=1)


class OrderCreate(BaseModel):
    """Payload for creating an order."""

    customer_id: int
    items: list[OrderItem] = Field(min_length=1)


class Order(BaseModel):
    """An order as stored, with its id, total, and status."""

    id: int
    customer_id: int
    items: list[OrderItem]
    total: float
    status: str
