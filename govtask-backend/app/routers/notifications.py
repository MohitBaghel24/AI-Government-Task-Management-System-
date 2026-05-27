from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.notification import Notification
from app.models.task import Task
from app.models.user import User
from app.schemas.notification import NotificationOut
from app.security.deps import get_current_user, require_roles

router = APIRouter(prefix="/notifications", tags=["notifications"])


def _to_out(n: Notification) -> NotificationOut:
    return NotificationOut(
        id=n.id,
        user_id=n.user_id,
        task_id=n.task_id,
        channel=n.channel,
        kind=n.kind,
        message=n.message,
        status=n.status,
        failure_reason=n.failure_reason,
        attempt_count=n.attempt_count,
        sent_at=n.sent_at,
        finalized_at=n.finalized_at,
    )


@router.get("/log", response_model=list[NotificationOut])
def notification_log(
    task_id: str | None = None,
    user: User = Depends(require_roles("dfo", "super_admin")),
    db: Session = Depends(get_db),
):
    stmt = select(Notification).order_by(Notification.sent_at.desc())
    if task_id:
        task = db.get(Task, task_id) or db.execute(
            select(Task).where(Task.task_id == task_id)
        ).scalar_one_or_none()
        if task is not None:
            stmt = stmt.where(Notification.task_id == task.id)
    rows = list(db.execute(stmt).scalars())
    if user.role == "dfo":
        ids = {
            t.id
            for t in db.execute(
                select(Task).where(Task.division_code == user.division_code)
            ).scalars()
        }
        rows = [r for r in rows if r.task_id in ids]
    return [_to_out(r) for r in rows]


@router.get("/me", response_model=list[NotificationOut])
def my_notifications(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = list(
        db.execute(
            select(Notification)
            .where(Notification.user_id == user.id)
            .order_by(Notification.sent_at.desc())
        ).scalars()
    )
    return [_to_out(r) for r in rows]
