"""R1 / R2 / R3 — auth service helpers."""

from __future__ import annotations

import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.integrations.firebase_auth import get_firebase_auth
from app.models.auth import LoginAttempt, OtpAttempt, RefreshToken, OtpCode
from app.models.user import User
from app.security.jwt_util import issue_access_token
from app.security.passwords import verify_password

OTP_FAIL_LIMIT = 5
OTP_LOCKOUT_WINDOW_MINUTES = 15
OTP_LOCKOUT_DURATION_MINUTES = 30

EMAIL_FAIL_LIMIT = 5
EMAIL_LOCKOUT_MINUTES = 15


def _hash_token(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def issue_token_pair(db: Session, user: User) -> tuple[str, str, int]:
    settings = get_settings()
    access = issue_access_token(user.id, user.role, user.division_code)

    raw_refresh = secrets.token_urlsafe(48)
    expires = datetime.now(timezone.utc) + timedelta(seconds=settings.jwt_refresh_ttl_seconds)
    db.add(
        RefreshToken(
            user_id=user.id,
            token_hash=_hash_token(raw_refresh),
            expires_at=expires,
        )
    )
    db.commit()
    return access, raw_refresh, settings.jwt_access_ttl_seconds


def consume_refresh_token(db: Session, raw_refresh: str) -> User:
    row = db.execute(
        select(RefreshToken).where(RefreshToken.token_hash == _hash_token(raw_refresh))
    ).scalar_one_or_none()
    if row is None or row.revoked or row.expires_at < datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "invalid_refresh", "message": "Invalid refresh token"},
        )
    row.revoked = True
    user = db.get(User, row.user_id)
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "inactive_user", "message": "Account inactive"},
        )
    return user


# ---------------------------------------------------------------------------
# OTP flow (R1)
# ---------------------------------------------------------------------------


def _is_otp_locked(db: Session, phone: str) -> bool:
    cutoff = datetime.now(timezone.utc) - timedelta(minutes=OTP_LOCKOUT_DURATION_MINUTES)
    fail_window = datetime.now(timezone.utc) - timedelta(minutes=OTP_LOCKOUT_WINDOW_MINUTES)
    fails = list(
        db.execute(
            select(OtpAttempt)
            .where(
                OtpAttempt.phone == phone,
                OtpAttempt.success.is_(False),
                OtpAttempt.occurred_at >= fail_window,
            )
            .order_by(OtpAttempt.occurred_at.desc())
        ).scalars()
    )
    if len(fails) >= OTP_FAIL_LIMIT:
        most_recent = fails[0].occurred_at
        if most_recent >= cutoff:
            return True
    return False


def request_otp(db: Session, phone: str) -> str | None:
    if _is_otp_locked(db, phone):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail={"code": "otp_locked", "message": "Too many attempts; try later"},
        )
    user = db.execute(select(User).where(User.phone == phone)).scalar_one_or_none()
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "user_not_registered", "message": "Phone not registered"},
        )
    
    # Generate 6 digit OTP
    otp = "".join(secrets.choice("0123456789") for _ in range(6))
    otp_hash = _hash_token(otp)
    expires = datetime.now(timezone.utc) + timedelta(minutes=5)
    
    db.add(OtpCode(phone=phone, code_hash=otp_hash, expires_at=expires))
    db.commit()
    
    from app.integrations.twilio_client import get_twilio
    get_twilio().send_sms(phone, f"Your GovTask login OTP is {otp}. It is valid for 5 minutes.")
    
    # Return development OTP if in local testing without twilio
    settings = get_settings()
    if not settings.twilio_account_sid:
        return otp
    return None


def verify_otp(db: Session, phone: str, otp: str) -> User:
    if _is_otp_locked(db, phone):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail={"code": "otp_locked", "message": "Too many attempts; try later"},
        )
    user = db.execute(select(User).where(User.phone == phone)).scalar_one_or_none()
    if user is None or not user.is_active:
        db.add(OtpAttempt(phone=phone, success=False))
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "user_not_registered", "message": "Phone not registered"},
        )
    
    otp_hash = _hash_token(otp)
    record = db.execute(
        select(OtpCode)
        .where(
            OtpCode.phone == phone,
            OtpCode.code_hash == otp_hash,
            OtpCode.used.is_(False),
            OtpCode.expires_at > datetime.now(timezone.utc)
        )
    ).scalar_one_or_none()
    
    ok = record is not None
    
    if ok:
        record.used = True
    
    db.add(OtpAttempt(phone=phone, success=ok))
    db.commit()
    
    if not ok:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "invalid_otp", "message": "Invalid OTP"},
        )
    return user


# ---------------------------------------------------------------------------
# Email/password flow (R2)
# ---------------------------------------------------------------------------


def _email_locked(db: Session, email: str) -> bool:
    window = datetime.now(timezone.utc) - timedelta(minutes=EMAIL_LOCKOUT_MINUTES)
    fails = list(
        db.execute(
            select(LoginAttempt).where(
                LoginAttempt.email == email,
                LoginAttempt.success.is_(False),
                LoginAttempt.occurred_at >= window,
            )
        ).scalars()
    )
    return len(fails) >= EMAIL_FAIL_LIMIT


def email_login(db: Session, email: str, password: str) -> User:
    if _email_locked(db, email):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail={"code": "account_locked", "message": "Too many attempts; try later"},
        )
    user = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
    if user is None or not user.is_active or not user.password_hash:
        db.add(LoginAttempt(email=email, success=False))
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "invalid_credentials", "message": "Invalid credentials"},
        )
    if user.role == "employee":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "method_not_allowed", "message": "Employees must use OTP"},
        )
    ok = verify_password(password, user.password_hash)
    db.add(LoginAttempt(email=email, success=ok))
    db.commit()
    if not ok:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "invalid_credentials", "message": "Invalid credentials"},
        )
    return user
