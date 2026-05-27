"""R19.6 — slowapi-based per-user rate limiter (100 req/min)."""

from __future__ import annotations

from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address


def _key(request: Request) -> str:
    auth = request.headers.get("authorization") or ""
    if auth.lower().startswith("bearer "):
        return f"jwt:{auth[7:][:32]}"
    return f"ip:{get_remote_address(request)}"


limiter = Limiter(key_func=_key, default_limits=["100/minute"])
