"""Fern & Fable Books API — the reference app for the 404 Not Found labs.

Routes are versioned: /v1 and /v2. v2 renames the book field
``author`` to ``author_name``; v1 keeps ``author``. Every v1 response
carries Deprecation headers pointing at v2.

Everything the labs break lives in this file on purpose: the 404
envelope, the auth check on order creation, the v1 serializer, and
the order route's rate-limit and idempotency calls. Each lab's
break_it.py changes one small piece of it, and fix_it.py puts it
back. The rest of the app (models, store, auth, pagination, the
rate limiter, the idempotency store) is in its own module, so a lab
only ever touches the one file it is about.
"""

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from .auth import require_role
from .errors import http_exception_handler, validation_exception_handler
from .idempotency import IdempotencyStore, body_hash
from .models import BookCreate, BookV2, OrderCreate
from .pagination import paginate
from .ratelimit import RateLimiter
from .store import Store


def book_v1(book: dict) -> dict:
    """A book as v1 returns it: the field is called ``author``."""
    return {
        "id": book["id"],
        "title": book["title"],
        "author": book["author"],
        "isbn": book["isbn"],
        "price": book["price"],
        "stock": book["stock"],
        "category": book["category"],
    }


def book_v2(book: dict) -> dict:
    """A book as v2 returns it: ``author`` was renamed to ``author_name``."""
    return BookV2(
        id=book["id"],
        title=book["title"],
        author_name=book["author"],
        isbn=book["isbn"],
        price=book["price"],
        stock=book["stock"],
        category=book["category"],
    ).model_dump()


def client_key(request: Request) -> str:
    """Identify the caller for rate limiting: token if present, else IP."""
    auth = request.headers.get("Authorization")
    if auth:
        return auth
    host = request.client.host if request.client else "unknown"
    return f"ip:{host}"


def create_app() -> FastAPI:
    """Build a fresh app with a fresh store, limiter, and key store."""
    store = Store()
    limiter = RateLimiter(limit=5, window_seconds=60)
    idempotency = IdempotencyStore()

    app = FastAPI(title="Fern & Fable Books API", version="1.0.0")
    # Register for both HTTPException classes: routes raise FastAPI's,
    # but the router raises Starlette's for an unmatched path, and each
    # class needs its own entry or the default {"detail": ...} leaks out.
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)

    @app.middleware("http")
    async def add_deprecation_headers(request: Request, call_next):
        response = await call_next(request)
        if request.url.path.startswith("/v1/"):
            response.headers["Deprecation"] = "true"
            response.headers["Sunset"] = "Sat, 01 Aug 2027 00:00:00 GMT"
            response.headers["Link"] = '</v2/books>; rel="successor-version"'
        return response

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok", "version": "1.0.0"}

    @app.get("/")
    def root() -> dict:
        return {
            "name": "Fern & Fable Books API",
            "version": "1.0.0",
            "docs": "/docs",
            "health": "/health",
        }

    @app.get("/v1/books")
    def list_books_v1(
        sort: str = "title",
        limit: int = Query(10, ge=1, le=100),
        offset: int = Query(0, ge=0),
        cursor: str | None = None,
        category: str | None = None,
    ) -> dict:
        books = [book_v1(book) for book in store.books.values()]
        if category is not None:
            books = [book for book in books if book["category"] == category]
        return paginate(
            books,
            sort=sort,
            limit=limit,
            offset=offset,
            cursor=cursor,
        )

    @app.get("/v1/books/{book_id}")
    def get_book_v1(book_id: int) -> dict:
        book = store.books.get(book_id)
        if book is None:
            raise HTTPException(status_code=404, detail="Book not found")
        return book_v1(book)

    @app.post("/v1/books", status_code=201)
    def create_book(
        payload: BookCreate, current_user: dict = Depends(require_role("admin"))
    ) -> JSONResponse:
        return JSONResponse(
            status_code=201, content=store.create_book(payload.model_dump())
        )

    @app.get("/v2/books")
    def list_books_v2(
        sort: str = "title",
        limit: int = Query(10, ge=1, le=100),
        offset: int = Query(0, ge=0),
        cursor: str | None = None,
        category: str | None = None,
    ) -> dict:
        books = [book_v2(book) for book in store.books.values()]
        if category is not None:
            books = [book for book in books if book["category"] == category]
        return paginate(
            books,
            sort=sort,
            limit=limit,
            offset=offset,
            cursor=cursor,
        )

    @app.get("/v2/books/{book_id}")
    def get_book_v2(book_id: int) -> dict:
        book = store.books.get(book_id)
        if book is None:
            raise HTTPException(status_code=404, detail="Book not found")
        return book_v2(book)

    @app.get("/v1/customers")
    def list_customers(
        limit: int = Query(10, ge=1, le=100), offset: int = Query(0, ge=0)
    ) -> dict:
        return paginate(
            list(store.customers.values()), sort="id", limit=limit, offset=offset
        )

    @app.get("/v1/customers/{customer_id}")
    def get_customer(customer_id: int) -> dict:
        customer = store.customers.get(customer_id)
        if customer is None:
            raise HTTPException(status_code=404, detail="Customer not found")
        return customer

    @app.get("/v1/orders")
    def list_orders(
        limit: int = Query(10, ge=1, le=100),
        offset: int = Query(0, ge=0),
        cursor: str | None = None,
    ) -> dict:
        return paginate(
            list(store.orders.values()), sort="id", limit=limit, offset=offset,
            cursor=cursor,
        )

    @app.get("/v1/orders/{order_id}")
    def get_order(order_id: int) -> dict:
        order = store.orders.get(order_id)
        if order is None:
            raise HTTPException(status_code=404, detail="Order not found")
        return order

    def _place_order(payload: OrderCreate, request: Request) -> JSONResponse:
        key = request.headers.get("Idempotency-Key")
        fingerprint = body_hash(payload.model_dump_json())
        if key:
            replay = idempotency.lookup(key, fingerprint)
            if replay is not None:
                status, body = replay
                return JSONResponse(
                    status_code=status,
                    content=body,
                    headers={"Idempotency-Replayed": "true"},
                )
        limiter.check(client_key(request))
        try:
            order = store.create_order(
                payload.customer_id,
                [item.model_dump() for item in payload.items],
            )
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc))
        if key:
            idempotency.save(key, fingerprint, 201, order)
        return JSONResponse(status_code=201, content=order)

    @app.post("/v1/orders", status_code=201)
    def create_order(payload: OrderCreate, request: Request, current_user: dict = Depends(require_role("admin"))):
        return _place_order(payload, request)

    @app.post("/v2/orders", status_code=201)
    def create_order_v2(payload: OrderCreate, request: Request, current_user: dict = Depends(require_role("admin"))):
        return _place_order(payload, request)

    return app


app = create_app()
