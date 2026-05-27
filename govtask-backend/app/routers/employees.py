from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.user import User
from app.schemas.employee import EmployeeCreateIn, EmployeeOut, EmployeeUpdateIn
from app.security.deps import assert_division, get_current_user, require_roles

router = APIRouter(prefix="/employees", tags=["employees"])


def _to_out(u: User) -> EmployeeOut:
    return EmployeeOut(
        id=u.id,
        name=u.name,
        designation=u.designation,
        phone=u.phone,
        email=u.email,
        role=u.role,
        division_code=u.division_code,
        division_name=u.division_name,
        preferred_language=u.preferred_language,
        is_active=u.is_active,
    )


@router.get("/", response_model=list[EmployeeOut])
def list_employees(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stmt = select(User).where(User.role == "employee").order_by(User.name)
    if user.role == "dfo":
        stmt = stmt.where(User.division_code == user.division_code)
    if user.role == "employee":
        # employees see themselves only
        stmt = stmt.where(User.id == user.id)
    return [_to_out(u) for u in db.execute(stmt).scalars()]


@router.post("/add", response_model=EmployeeOut, status_code=status.HTTP_201_CREATED)
def add_employee(
    payload: EmployeeCreateIn,
    user: User = Depends(require_roles("dfo", "super_admin")),
    db: Session = Depends(get_db),
):
    # duplicate phone (R5.3)
    if db.execute(
        select(User).where(User.phone == payload.phone, User.is_active.is_(True))
    ).scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"code": "duplicate_phone", "message": "Phone already registered"},
        )

    new_user = User(
        name=payload.name,
        designation=payload.designation,
        phone=payload.phone,
        email=payload.email,
        role="employee",
        division_code=user.division_code,
        division_name=user.division_name,
        preferred_language=payload.preferred_language,
        is_active=True,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return _to_out(new_user)


@router.patch("/{employee_id}", response_model=EmployeeOut)
def edit_employee(
    employee_id: str,
    payload: EmployeeUpdateIn,
    user: User = Depends(require_roles("dfo", "super_admin")),
    db: Session = Depends(get_db),
):
    target = db.get(User, employee_id)
    if target is None or target.role != "employee":
        raise HTTPException(status_code=404, detail={"code": "not_found"})
    assert_division(user, target.division_code)

    if payload.name is not None:
        target.name = payload.name
    if payload.designation is not None:
        target.designation = payload.designation
    if payload.phone is not None:
        if db.execute(
            select(User).where(
                User.phone == payload.phone,
                User.is_active.is_(True),
                User.id != target.id,
            )
        ).scalar_one_or_none():
            raise HTTPException(
                status_code=409,
                detail={"code": "duplicate_phone", "message": "Phone already registered"},
            )
        target.phone = payload.phone
    if payload.preferred_language is not None:
        target.preferred_language = payload.preferred_language

    db.commit()
    db.refresh(target)
    return _to_out(target)


@router.delete("/{employee_id}", response_model=EmployeeOut)
def deactivate_employee(
    employee_id: str,
    user: User = Depends(require_roles("dfo", "super_admin")),
    db: Session = Depends(get_db),
):
    target = db.get(User, employee_id)
    if target is None or target.role != "employee":
        raise HTTPException(status_code=404, detail={"code": "not_found"})
    assert_division(user, target.division_code)
    target.is_active = False
    db.commit()
    db.refresh(target)
    return _to_out(target)
