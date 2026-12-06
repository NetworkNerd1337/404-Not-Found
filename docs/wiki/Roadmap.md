# Roadmap

Where this series goes next. Items are in rough order; nothing
here is promised on a date.

## Done

- The reference API: Fern & Fable Books on FastAPI, in-memory
  store, seed data.
- Labs 00 to 06 and the capstone, each with break-it, fix-it, and
  verify scripts.
- CI drills that prove every break fails and every fix passes.
- The wiki: one page per lab plus reference pages.

## Next

- **A second data set.** A second seed file (a different shop, or
  a bigger catalogue) so learners can re-run the pagination and
  filtering labs against unfamiliar data.
- **A client lab.** A small Python client that consumes the API
  properly: retries with backoff on 429, idempotency keys on every
  POST, cursor paging through the whole catalogue.
- **OpenAPI as a contract.** A lab that treats the generated
  OpenAPI schema as the contract: change the code, watch the
  schema change, and use it to catch a breaking change before it
  ships.
- **A slow endpoint.** A lab on timeouts: an endpoint that takes
  seconds, a client that gives up too early, and the difference
  between a slow response and a lost one.
- **Error taxonomy.** A reference page for the error envelope's
  code list, with guidance on when to add a new code and when to
  reuse one.

## Not planned

- A real database. The in-memory store is a deliberate choice: it
  keeps the series laptop-only and makes every lab start from the
  same state.
- Production auth. The demo tokens exist so the labs can teach how
  auth behaves, not how to operate it.
- Deployment. The API runs on `127.0.0.1:8000` and that is enough.

Next: [Reading Order](Reading-Order)
