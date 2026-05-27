"""Task service: persistence, status transitions, and helpers."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task import Task, TaskUpdate
from app.models.user import User
from app.schemas.task import TaskCreateIn
from app.services import notifications
from app.services.letter import LetterContext, render_letter_text
from app.services.task_id_generator import next_task_id

VALID_PRIORITIES = {"low", "medium", "high", "urgent"}
VALID_STATUS = {"pending", "in_progress", "completed", "delayed", "cancelled"}

ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "pending": {"in_progress", "cancelled"},
    "in_progress": {"completed", "delayed", "cancelled"},
    "delayed": {"in_progress", "completed", "cancelled"},
    "completed": set(),
    "cancelled": set(),
}


def is_transition_allowed(current: str, target: str) -> bool:
    return target in ALLOWED_TRANSITIONS.get(current, set())


def fmt_assigned_name(user: User | None) -> str:
    return user.name if user else "—"


def create_task(
    db: Session,
    *,
    creator: User,
    payload: TaskCreateIn,
) -> Task:
    if payload.priority not in VALID_PRIORITIES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "invalid_priority", "message": "Bad priority"},
        )

    assignee = db.get(User, payload.assigned_to)
    if assignee is None or not assignee.is_active or assignee.role != "employee":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "invalid_assignee", "message": "Assignee not valid"},
        )

    if creator.role != "super_admin" and assignee.division_code != creator.division_code:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "out_of_division", "message": "Assignee outside your division"},
        )

    task_id = next_task_id(db, creator.division_code)

    task = Task(
        task_id=task_id,
        title=payload.title,
        description=payload.description,
        raw_voice_transcript=payload.raw_voice_transcript or "",
        formatted_letter=payload.formatted_letter or "",
        priority=payload.priority,
        deadline=payload.deadline,
        status="pending",
        assigned_by=creator.id,
        assigned_to=assignee.id,
        location=payload.location,
        division_code=creator.division_code,
        language=payload.language,
    )

    if not task.formatted_letter:
        task.formatted_letter = render_letter_text(
            LetterContext(
                task_id=task_id,
                title=task.title,
                description=task.description,
                deadline=task.deadline,
                priority=task.priority,
                assigned_to_name=assignee.name,
                assigned_to_designation=assignee.designation or "—",
                assigned_by_name=creator.name,
                location=task.location,
                division_name=creator.division_name,
                issuance_date=datetime.now(timezone.utc),
                language=task.language or "hi",  # type: ignore[arg-type]
            )
        )

    db.add(task)
    db.flush()

    # R13: kick off SMS + WhatsApp assignment notifications
    notifications.schedule_assignment_notifications(db, task=task, employee=assignee)

    db.commit()
    db.refresh(task)
    return task


def list_tasks_for(db: Session, user: User) -> list[Task]:
    if user.role == "employee":
        stmt = (
            select(Task)
            .where(Task.assigned_to == user.id)
            .order_by(Task.updated_at.desc())
        )
    elif user.role == "dfo":
        stmt = (
            select(Task)
            .where(Task.division_code == user.division_code)
            .order_by(Task.updated_at.desc())
        )
    else:
        stmt = select(Task).order_by(Task.updated_at.desc())
    return list(db.execute(stmt).scalars())


def get_task_for(db: Session, user: User, task_pk: str) -> Task:
    task = db.get(Task, task_pk) or db.execute(
        select(Task).where(Task.task_id == task_pk)
    ).scalar_one_or_none()

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "task_not_found", "message": "Task not found"},
        )

    if user.role == "employee" and task.assigned_to != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "forbidden", "message": "Not your task"},
        )
    if user.role == "dfo" and task.division_code != user.division_code:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "forbidden", "message": "Out of division"},
        )
    return task


def apply_status_update(
    db: Session,
    *,
    task: Task,
    actor: User,
    target_status: str,
    message: str,
    voice_note_url: str | None = None,
) -> TaskUpdate:
    if task.assigned_to != actor.id and actor.role == "employee":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "forbidden", "message": "Not your task"},
        )

    if target_status not in VALID_STATUS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "invalid_status", "message": "Unknown status"},
        )

    if not is_transition_allowed(task.status, target_status):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "code": "invalid_status_transition",
                "message": f"Cannot transition from {task.status} to {target_status}",
            },
        )

    upd = TaskUpdate(
        task_id=task.id,
        updated_by=actor.id,
        status_update=target_status,
        message=message,
        voice_note_url=voice_note_url,
    )
    task.status = target_status
    task.updated_at = datetime.now(timezone.utc)
    db.add(upd)
    db.commit()
    db.refresh(upd)
    return upd


def edit_task(
    db: Session,
    *,
    task: Task,
    actor: User,
    payload: dict,
) -> Task:
    """DFO-only edit. Updates only provided fields."""
    if actor.role not in {"dfo", "super_admin"}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "forbidden", "message": "DFO only"},
        )
    if actor.role == "dfo" and task.division_code != actor.division_code:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "out_of_division", "message": "Out of division"},
        )

    if (assigned_to := payload.get("assigned_to")):
        new_assignee = db.get(User, assigned_to)
        if (
            new_assignee is None
            or not new_assignee.is_active
            or new_assignee.role != "employee"
            or (actor.role == "dfo" and new_assignee.division_code != actor.division_code)
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"code": "invalid_assignee", "message": "Bad assignee"},
            )
        task.assigned_to = new_assignee.id

    if (priority := payload.get("priority")):
        if priority not in VALID_PRIORITIES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"code": "invalid_priority"},
            )
        task.priority = priority

    for field in ("title", "description", "location"):
        value = payload.get(field)
        if value is not None:
            setattr(task, field, value)

    if (deadline := payload.get("deadline")):
        task.deadline = deadline

    task.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(task)
    return task
