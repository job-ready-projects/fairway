"""API-key protection for writes. Reads stay open."""

import hmac
from typing import Annotated

from fastapi import Depends, HTTPException, Request
from fastapi.security import APIKeyHeader

API_KEY_HEADER = "X-API-Key"
SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})

_api_key_header = APIKeyHeader(name=API_KEY_HEADER, auto_error=False)


def require_api_key_for_writes(
    request: Request, provided: Annotated[str | None, Depends(_api_key_header)]
) -> None:
    if request.method in SAFE_METHODS:
        return
    expected: str | None = request.app.state.api_key
    if expected is None:
        raise HTTPException(status_code=503, detail="writes are disabled: no API key configured")
    if provided is None or not hmac.compare_digest(provided.encode(), expected.encode()):
        raise HTTPException(
            status_code=401,
            detail="missing or invalid API key",
            headers={"WWW-Authenticate": "ApiKey"},
        )
