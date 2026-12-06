"""A small in-memory rate limiter (Lab 06).

Sliding window: each client gets a fixed number of requests per
window (5 per 60 seconds by default). When the limit is hit, the
route raises a 429 with a Retry-After header telling the client how
many seconds to wait. The key is the caller's bearer token, falling
back to their IP address for unauthenticated requests.

In-memory means the counters vanish on restart, and a second server
process would not share them. For a lab that is fine. A production
API would keep counters in Redis or a similar shared store.
"""

import time

from fastapi import HTTPException


class RateLimiter:
    """Sliding-window rate limiter, keyed by client."""

    def __init__(self, limit: int = 5, window_seconds: int = 60) -> None:
        self.limit = limit
        self.window_seconds = window_seconds
        self.hits: dict[str, list[float]] = {}

    def check(self, key: str) -> None:
        """Record one request for key, or raise 429 if over the limit."""
        now = time.monotonic()
        recent = [t for t in self.hits.get(key, []) if now - t < self.window_seconds]
        if len(recent) >= self.limit:
            retry_after = int(self.window_seconds - (now - recent[0])) + 1
            raise HTTPException(
                status_code=429,
                detail="Too many requests",
                headers={"Retry-After": str(retry_after)},
            )
        recent.append(now)
        self.hits[key] = recent

    def reset(self) -> None:
        """Clear all counters. Used by the tests and the labs."""
        self.hits.clear()
