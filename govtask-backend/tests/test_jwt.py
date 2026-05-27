from __future__ import annotations

import time

import jwt
import pytest

from app.security.jwt_util import decode_token, issue_access_token


def test_round_trip_claims():
    token = issue_access_token("u-1", "dfo", "KWD")
    claims = decode_token(token)
    assert claims["user_id"] == "u-1"
    assert claims["role"] == "dfo"
    assert claims["division_id"] == "KWD"
    assert claims["type"] == "access"


def test_expired_token_raises():
    from app.config import get_settings

    settings = get_settings()
    payload = {
        "sub": "u-1",
        "user_id": "u-1",
        "role": "dfo",
        "division_id": "KWD",
        "iat": int(time.time()) - 7200,
        "exp": int(time.time()) - 3600,
        "type": "access",
    }
    token = jwt.encode(payload, settings.jwt_signing_key, algorithm="HS256")
    with pytest.raises(jwt.ExpiredSignatureError):
        decode_token(token)
