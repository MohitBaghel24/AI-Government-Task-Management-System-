"""FastAPI auth dependencies (JWT verification + role decorator)."""

from __future__ import annotations

from typing import Iterable

import jwt
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.user import User
from app.security.jwt_util import decode_token


def _bearer(request: Request) -> str:
    auth = request.headers.get("Authorization") or request.headers.get("authorization")
    if not auth or not auth.lower().startswith("bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "missing_token", "message": "Missing bearer token"},
        )
    return auth.split(" ", 1)[1].strip()


def get_current_user(
    request: Request, db: Session = Depends(get_db)
) -> User:
    token = _bearer(request)
    try:
        claims = decode_token(token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "expired_token", "message": "Token expired"},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "invalid_token", "message": "Invalid token"},
        )

    if claims.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "invalid_token", "message": "Wrong token type"},
        )

    required = ("user_id", "role", "division_id")
    if not all(claims.get(c) for c in required):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "invalid_claims", "message": "Missing required claims"},
        )

    user = db.get(User, claims["user_id"])
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "invalid_user", "message": "User not found or deactivated"},
        )
    return user


def require_roles(*roles: str):
    role_set = set(roles)

    def dep(user: User = Depends(get_current_user)) -> User:
        if user.role not in role_set:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={"code": "forbidden", "message": "Role not allowed"},
            )
        return user

    return dep


def assert_division(user: User, division_code: str) -> None:
    if user.role == "super_admin":
        return
    if user.division_code != division_code:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "out_of_division", "message": "Resource not in your division"},
        )
