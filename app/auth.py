"""Bearer-token auth for the Fern & Fable Books API.

Reads are public. Writes require a token, and some writes require
the admin role. Two demo tokens exist — they are printed in the lab
READMEs, and they are demo values only. Never ship an API with
tokens hardcoded like this; a real API checks tokens against a
database or an identity provider.

The two errors matter and are different on purpose (Lab 02):
- 401 Unauthorized: no token, or a token that does not exist.
- 403 Forbidden: a real token, but the wrong role for the job.
"""

from fastapi import Depends, HTTPException, Request

# Demo tokens. "admin" can write. "staff" can only read.
TOKENS = {
    "tok-admin-001": {"role": "admin", "name": "Ada Admin"},
    "tok-staff-002": {"role": "staff", "name": "Sam Staff"},
}


def get_current_user(request: Request) -> dict:
    """Return the user for a valid Bearer token, or raise 401."""
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing bearer token")
    token = header[len("Bearer ") :].strip()
    user = TOKENS.get(token)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid bearer token")
    return user


def require_role(role: str):
    """Build a dependency that requires a token with the given role."""

    def _require(user: dict = Depends(get_current_user)) -> dict:
        if user["role"] != role:
            raise HTTPException(
                status_code=403, detail=f"This endpoint requires the {role} role"
            )
        return user

    return _require
