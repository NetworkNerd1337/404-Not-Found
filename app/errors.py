"""One consistent error envelope for the whole API.

Every error this API returns looks the same:

    {"error": {"code": "not_found", "message": "Book not found"}}

Clients never have to guess the shape of an error. The two handlers
below make sure of that: HTTP errors raised anywhere in the app, and
Pydantic validation failures (422), both come back in the envelope.
"""

from fastapi import HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

_STATUS_CODES = {
    400: "bad_request",
    401: "unauthorized",
    403: "forbidden",
    404: "not_found",
    409: "conflict",
    422: "validation_error",
    429: "rate_limited",
}


def error_body(code: str, message: str) -> dict:
    """Build the envelope body for one error."""
    return {"error": {"code": code, "message": message}}


def error_response(status: int, code: str, message: str) -> JSONResponse:
    """Build a full error response in the envelope shape."""
    return JSONResponse(status_code=status, content=error_body(code, message))


def _code_for_status(status: int) -> str:
    return _STATUS_CODES.get(status, "error")


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Turn any raised HTTPException into the envelope.

    Headers on the exception (for example Retry-After on a 429) are
    passed through untouched.
    """
    return JSONResponse(
        status_code=exc.status_code,
        content=error_body(_code_for_status(exc.status_code), str(exc.detail)),
        headers=getattr(exc, "headers", None),
    )


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Turn Pydantic validation failures (422) into the envelope.

    FastAPI's default 422 body is {"detail": [...]}. Clients of this
    API should never see that shape, so the first validation error is
    summarised into the envelope instead.
    """
    errors = exc.errors()
    if errors:
        first = errors[0]
        location = ".".join(str(part) for part in first.get("loc", []))
        message = f"{location}: {first.get('msg', 'invalid input')}"
    else:
        message = "invalid input"
    return error_response(422, "validation_error", message)
