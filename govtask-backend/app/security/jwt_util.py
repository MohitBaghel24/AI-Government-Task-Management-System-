from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

import jwt

from app.config import get_settings

ALGORITHM = "HS256"


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def issue_access_token(user_id: str, role: str, division_code: str) -> str:
    settings = get_settings()
    iat = now_utc()
    exp = iat + timedelta(seconds=settings.jwt_access_ttl_seconds)
    payload = {
        "sub": user_id,
        "user_id": user_id,
        "role": role,
        "division_id": division_code,
        "iat": int(iat.timestamp()),
        "exp": int(exp.timestamp()),
        "type": "access",
    }
    return jwt.encode(payload, settings.jwt_signing_key, algorithm=ALGORITHM)


def decode_token(token: str) -> dict[str, Any]:
    settings = get_settings()
    return jwt.decode(
        token,
        settings.jwt_signing_key,
        algorithms=[ALGORITHM],
        leeway=settings.jwt_clock_skew_seconds,
    )
