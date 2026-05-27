from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.integrations.firebase_auth import StubFirebaseAuth, get_firebase_auth
from app.models.user import User
from app.schemas.auth import (
    EmailLoginIn,
    MeOut,
    PhoneStartIn,
    PhoneStartOut,
    PhoneVerifyIn,
    RefreshIn,
    TokenPair,
)
from app.security.deps import get_current_user
from app.services import auth as auth_svc

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/phone/start", response_model=PhoneStartOut)
def phone_start(payload: PhoneStartIn, db: Session = Depends(get_db)):
    dev_otp = auth_svc.request_otp(db, payload.phone)
    fb = get_firebase_auth()
    return PhoneStartOut(sent=True, dev_otp=dev_otp if isinstance(fb, StubFirebaseAuth) else None)


@router.post("/phone/verify", response_model=TokenPair)
def phone_verify(payload: PhoneVerifyIn, db: Session = Depends(get_db)):
    user = auth_svc.verify_otp(db, payload.phone, payload.otp)
    access, refresh, ttl = auth_svc.issue_token_pair(db, user)
    return TokenPair(access_token=access, refresh_token=refresh, expires_in=ttl)


@router.post("/email/login", response_model=TokenPair)
def email_login(payload: EmailLoginIn, db: Session = Depends(get_db)):
    user = auth_svc.email_login(db, payload.email, payload.password)
    access, refresh, ttl = auth_svc.issue_token_pair(db, user)
    return TokenPair(access_token=access, refresh_token=refresh, expires_in=ttl)


@router.post("/refresh", response_model=TokenPair)
def refresh(payload: RefreshIn, db: Session = Depends(get_db)):
    user = auth_svc.consume_refresh_token(db, payload.refresh_token)
    access, refresh_token, ttl = auth_svc.issue_token_pair(db, user)
    return TokenPair(access_token=access, refresh_token=refresh_token, expires_in=ttl)


@router.get("/me", response_model=MeOut)
def me(user: User = Depends(get_current_user)):
    return MeOut(
        id=user.id,
        name=user.name,
        role=user.role,
        designation=user.designation,
        division_code=user.division_code,
        division_name=user.division_name,
        preferred_language=user.preferred_language,
        phone=user.phone,
        email=user.email,
    )
