# The API

A reference for the Fern & Fable Books API: every endpoint, what
it takes, and what it returns. The interactive version lives at
<http://127.0.0.1:8000/docs> while the server is running.

## Base URL

```
http://127.0.0.1:8000
```

## Endpoints

| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| GET | `/` | none | API name, version, docs link |
| GET | `/health` | none | `{"status": "ok", "version": "1.0.0"}` |
| GET | `/v1/books` | none | List books, filtered, sorted, paginated |
| GET | `/v1/books/{id}` | none | One book |
| POST | `/v1/books` | admin | Create a book |
| GET | `/v2/books` | none | List books, v2 shape (`author_name`) |
| GET | `/v2/books/{id}` | none | One book, v2 shape |
| GET | `/v1/customers` | none | List customers |
| GET | `/v1/customers/{id}` | none | One customer |
| GET | `/v1/orders` | none | List orders |
| GET | `/v1/orders/{id}` | none | One order |
| POST | `/v1/orders` | admin | Create an order |
| POST | `/v2/orders` | admin | Create an order (v2) |

## Listing parameters

The list endpoints take these query parameters:

| Parameter | Default | Meaning |
| --- | --- | --- |
| `sort` | `title` | Sort field: `title`, `author`, `price`, `stock`, `id` |
| `limit` | `10` | Page size, 1 to 100 |
| `offset` | `0` | Rows to skip (offset paging) |
| `cursor` | none | Id of the last item on the previous page (cursor paging) |
| `category` | none | Filter books by category (books only) |

The response shape for a list:

```json
{
  "items": ["..."],
  "total": 20,
  "limit": 5,
  "offset": 0,
  "next_cursor": "5"
}
```

`next_cursor` is `null` on the last page.

## Errors

Every error uses one envelope:

```json
{"error": {"code": "not_found", "message": "Book not found"}}
```

| Status | Code | Meaning |
| --- | --- | --- |
| 400 | `bad_request` | Bad sort field, unknown cursor |
| 401 | `unauthorized` | Missing or invalid token |
| 403 | `forbidden` | Valid token, wrong role |
| 404 | `not_found` | No such book, customer, or order |
| 409 | `conflict` | Idempotency key reused with a different body |
| 422 | `validation_error` | Payload fails the model |
| 429 | `rate_limited` | Over the rate limit; see `Retry-After` |

## Auth

Writes need a bearer token in the `Authorization` header:

```
Authorization: Bearer tok-admin-001
```

Demo tokens: `tok-admin-001` (admin, can write) and
`tok-staff-002` (staff, read-only). Demo values only.

## Versioning

v1 returns a book with the field `author`. v2 returns the same
book with `author_name`. Every v1 response carries
`Deprecation: true`, a `Sunset` date, and a `Link` header pointing
at v2. See [Lab 05](Lab-05-Versioning-Breaking-Change).

## Rate limits and idempotency

Order creation is limited to 5 requests per 60 seconds per token;
the sixth returns 429 with a `Retry-After` header. Sending an
`Idempotency-Key` header with a POST makes a retry return the
first response instead of creating a second order. See
[Lab 06](Lab-06-Rate-Limits-Idempotency).

Next: [The Data](The-Data)
