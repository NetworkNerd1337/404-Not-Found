"""Shared fixtures for the 404 Not Found tests."""

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.main import create_app  # noqa: E402

ADMIN = {"Authorization": "Bearer tok-admin-001"}
STAFF = {"Authorization": "Bearer tok-staff-002"}
BAD_TOKEN = {"Authorization": "Bearer tok-nope-999"}
ORDER = {"customer_id": 1, "items": [{"book_id": 1, "qty": 1}]}
GOOD_BOOK = {
    "title": "A Good Book",
    "author": "Good Author",
    "isbn": "978-0-00-000001-7",
    "price": 10.0,
    "stock": 3,
    "category": "Fiction",
}


@pytest.fixture
def client():
    """A fresh TestClient on a fresh app (fresh store, limiter, keys)."""
    return TestClient(create_app())
