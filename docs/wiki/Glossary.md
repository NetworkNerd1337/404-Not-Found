# Glossary

**404** — The HTTP status code for "Not Found": the resource does
not exist. The series' namesake.

**422** — "Unprocessable Entity": the server understood the
request, but the content is invalid. Used for validation failures.

**429** — "Too Many Requests": the client has exceeded the rate
limit. Comes with a `Retry-After` header.

**API** — Application Programming Interface: a set of endpoints
that programs use to talk to each other over HTTP.

**Bearer token** — A token sent in the `Authorization` header
(`Authorization: Bearer <token>`) that identifies the caller.

**Breaking change** — A change that makes existing clients fail or
misread responses: renaming or removing a field, changing a type.

**Cursor** — A value returned with a page of results that marks
where the next page starts. In this API, the cursor is the id of
the last item on the page.

**Deprecation header** — `Deprecation: true` on a response, telling
clients that the version they are using is going away. Paired with
a `Sunset` date and a `Link` to the successor.

**Endpoint** — One URL and method combination on an API, for
example `GET /v1/books`.

**Envelope** — The one error shape this API uses for every error:
`{"error": {"code": "...", "message": "..."}}`.

**FastAPI** — The Python web framework the reference API is built
on. It generates the interactive docs at `/docs` from the code.

**Idempotency key** — A unique header value (`Idempotency-Key`)
the client sends with a POST, so a retry returns the first
response instead of creating a second resource.

**Offset paging** — Paging by skipping rows: `?limit=5&offset=10`.

**Pydantic** — The validation library FastAPI uses. Models declare
the shape and constraints of request bodies; FastAPI validates
incoming JSON against them.

**Rate limiting** — Refusing requests over a limit (here, 5 order
creations per 60 seconds per token) with a 429.

**Seed data** — The starter data in `data/seed.json`: 20 books, 10
customers, 15 orders. Loaded into memory at startup.

**Sunset header** — A date after which a deprecated API version
stops answering.

**Uvicorn** — The server that runs the FastAPI app.

**Validation** — Checking a request against the model before doing
any work: required fields present, numbers in range, strings
non-empty.

**Versioning** — Serving old and new behaviour at different URLs
(`/v1` and `/v2`) so a change does not break existing clients.

Next: [Contributing](Contributing)
