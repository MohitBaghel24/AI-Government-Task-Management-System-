from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.user import User
from app.schemas.auth import MeOut
from app.schemas.task import ProfileUpdateIn
from app.security.deps import get_current_user

router = APIRouter(prefix="/profile", tags=["profile"])


@router.patch("/me", response_model=MeOut)
def update_profile(
    payload: ProfileUpdateIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.name is not None:
        user.name = payload.name
    if payload.preferred_language is not None:
        user.preferred_language = payload.preferred_language
    db.commit()
    db.refresh(user)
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
