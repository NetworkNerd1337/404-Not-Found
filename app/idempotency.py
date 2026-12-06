"""Idempotency keys (Lab 06).

A client that is not sure its POST went through will retry it — a
dropped connection looks exactly like a failed request. Without
idempotency, the retry creates a second order. With it, the client
sends an ``Idempotency-Key`` header, and the server remembers the
first response for that key:

- Same key, same body: return the stored response again, with an
  ``Idempotency-Replayed: true`` header. No new order is created.
- Same key, different body: the key is being reused for a different
  request, which is a client bug — answer 409.
- No key: process the request normally. Every call creates an order.

The store is in-memory and keyed by a hash of the request body, so
a changed body is caught even if the key is reused.
"""

import hashlib

from fastapi import HTTPException


def body_hash(body: str) -> str:
    """Hash a request body so two different bodies are easy to tell apart."""
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


class IdempotencyStore:
    """Remembers one response per idempotency key."""

    def __init__(self) -> None:
        self.keys: dict[str, dict] = {}

    def lookup(self, key: str, fingerprint: str) -> tuple[int, dict] | None:
        """Return the stored (status, body) for a key, or None.

        Raises 409 if the key was already used with a different body.
        """
        entry = self.keys.get(key)
        if entry is None:
            return None
        if entry["fingerprint"] != fingerprint:
            raise HTTPException(
                status_code=409,
                detail="Idempotency-Key was already used with a different body",
            )
        return entry["status"], entry["body"]

    def save(self, key: str, fingerprint: str, status: int, body: dict) -> None:
        """Remember a response for a key."""
        self.keys[key] = {"fingerprint": fingerprint, "status": status, "body": body}

    def reset(self) -> None:
        """Forget every key. Used by the tests and the labs."""
        self.keys.clear()
