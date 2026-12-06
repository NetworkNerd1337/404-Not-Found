"""Baseline behaviour of the reference API.

These tests run against the app as shipped (correct state). They
prove the fixed behaviour every lab's verify script checks, and
they catch regressions in the app itself.
"""

from conftest import ADMIN, BAD_TOKEN, GOOD_BOOK, ORDER, STAFF


def test_health_and_root(client):
    assert client.get("/health").json() == {"status": "ok", "version": "1.0.0"}
    root = client.get("/").json()
    assert root["name"] == "Fern & Fable Books API"
    assert root["docs"] == "/docs"


def test_docs_load(client):
    resp = client.get("/docs")
    assert resp.status_code == 200
    assert "swagger" in resp.text.lower()


def test_list_books_defaults(client):
    page = client.get("/v1/books").json()
    assert page["total"] == 20
    assert len(page["items"]) == 10  # default limit
    assert page["next_cursor"] is not None


def test_list_books_filter_by_category(client):
    page = client.get("/v1/books", params={"category": "Fiction", "limit": 100}).json()
    assert page["total"] == 7
    assert all(book["category"] == "Fiction" for book in page["items"])
    page = client.get("/v1/books", params={"category": "Nope", "limit": 100}).json()
    assert page["total"] == 0


def test_get_book_and_missing_book_envelope(client):
    resp = client.get("/v1/books/1")
    assert resp.status_code == 200
    assert resp.json()["title"] == "The Salt Road"
    resp = client.get("/v1/books/999")
    assert resp.status_code == 404
    assert resp.json() == {
        "error": {"code": "not_found", "message": "Book not found"}
    }


def test_unknown_route_uses_envelope(client):
    resp = client.get("/v1/nope")
    assert resp.status_code == 404
    assert resp.json()["error"]["code"] == "not_found"


def test_create_book_and_validation(client):
    resp = client.post("/v1/books", json=GOOD_BOOK, headers=ADMIN)
    assert resp.status_code == 201
    assert resp.json()["id"] == 21
    for bad in (
        {**GOOD_BOOK, "price": -5},
        {**GOOD_BOOK, "stock": -1},
        {**GOOD_BOOK, "title": ""},
    ):
        resp = client.post("/v1/books", json=bad, headers=ADMIN)
        assert resp.status_code == 422
        assert resp.json()["error"]["code"] == "validation_error"
    resp = client.post("/v1/books", json={"title": "Only a title"}, headers=ADMIN)
    assert resp.status_code == 422


def test_auth_matrix_on_orders(client):
    assert client.post("/v1/orders", json=ORDER).status_code == 401
    assert client.post("/v1/orders", json=ORDER, headers=BAD_TOKEN).status_code == 401
    assert client.post("/v1/orders", json=ORDER, headers=STAFF).status_code == 403
    resp = client.post("/v1/orders", json=ORDER, headers=ADMIN)
    assert resp.status_code == 201
    assert resp.json()["total"] == 12.99
    assert resp.json()["status"] == "placed"


def test_order_rejects_unknown_customer_and_book(client):
    resp = client.post(
        "/v1/orders",
        json={"customer_id": 999, "items": [{"book_id": 1, "qty": 1}]},
        headers=ADMIN,
    )
    assert resp.status_code == 404
    resp = client.post(
        "/v1/orders",
        json={"customer_id": 1, "items": [{"book_id": 999, "qty": 1}]},
        headers=ADMIN,
    )
    assert resp.status_code == 404


def test_cursor_walk_returns_every_book_once(client):
    seen = []
    cursor = None
    for _ in range(10):
        params = {"sort": "price", "limit": 5}
        if cursor is not None:
            params["cursor"] = cursor
        page = client.get("/v1/books", params=params).json()
        seen.extend(page["items"])
        cursor = page["next_cursor"]
        if cursor is None:
            break
    assert len(seen) == 20 and len({b["id"] for b in seen}) == 20
    keys = [(b["price"], b["id"]) for b in seen]
    assert keys == sorted(keys)


def test_offset_walk_returns_every_book_once(client):
    seen = []
    for offset in (0, 5, 10, 15):
        page = client.get(
            "/v1/books", params={"sort": "price", "limit": 5, "offset": offset}
        ).json()
        seen.extend(page["items"])
    assert len(seen) == 20 and len({b["id"] for b in seen}) == 20


def test_pagination_errors(client):
    assert client.get("/v1/books", params={"sort": "nonsense"}).status_code == 400
    assert client.get("/v1/books", params={"cursor": "9999"}).status_code == 400
    assert client.get("/v1/books", params={"limit": 0}).status_code == 422
    assert client.get("/v1/books", params={"limit": 101}).status_code == 422


def test_v1_and_v2_shapes_and_headers(client):
    v1 = client.get("/v1/books/1")
    assert v1.json()["author"] == "Mara Ellison"
    assert "author_name" not in v1.json()
    assert v1.headers["Deprecation"] == "true"
    assert v1.headers["Sunset"] == "Sat, 01 Aug 2027 00:00:00 GMT"
    assert "v2" in v1.headers["Link"]
    v2 = client.get("/v2/books/1")
    assert v2.json()["author_name"] == "Mara Ellison"
    assert "author" not in v2.json()
    assert "Deprecation" not in v2.headers


def test_rate_limit_returns_429_with_retry_after(client):
    codes = [
        client.post("/v1/orders", json=ORDER, headers=ADMIN).status_code
        for _ in range(6)
    ]
    assert codes[:5] == [201] * 5
    assert codes[5] == 429
    resp = client.post("/v1/orders", json=ORDER, headers=ADMIN)
    assert resp.status_code == 429
    assert resp.headers["Retry-After"].isdigit()
    assert resp.json()["error"]["code"] == "rate_limited"


def test_idempotency_replay_and_conflict(client):
    keyed = {**ADMIN, "Idempotency-Key": "test-key-1"}
    first = client.post("/v1/orders", json=ORDER, headers=keyed)
    replay = client.post("/v1/orders", json=ORDER, headers=keyed)
    assert first.status_code == 201
    assert replay.status_code == 201
    assert replay.json()["id"] == first.json()["id"]
    assert replay.headers["Idempotency-Replayed"] == "true"
    total = client.get("/v1/orders", params={"limit": 100}).json()["total"]
    assert total == 16  # 15 seeded + 1 created, the replay added none
    conflict = client.post(
        "/v1/orders",
        json={"customer_id": 2, "items": [{"book_id": 2, "qty": 1}]},
        headers=keyed,
    )
    assert conflict.status_code == 409
    assert conflict.json()["error"]["code"] == "conflict"


def test_no_key_means_no_idempotency(client):
    first = client.post("/v1/orders", json=ORDER, headers=ADMIN)
    second = client.post("/v1/orders", json=ORDER, headers=ADMIN)
    assert first.json()["id"] != second.json()["id"]


def test_seed_data_counts(client):
    assert client.get("/v1/books", params={"limit": 100}).json()["total"] == 20
    assert client.get("/v1/customers", params={"limit": 100}).json()["total"] == 10
    assert client.get("/v1/orders", params={"limit": 100}).json()["total"] == 15
    assert client.get("/v1/customers/1").json()["name"] == "Alice Moreau"
