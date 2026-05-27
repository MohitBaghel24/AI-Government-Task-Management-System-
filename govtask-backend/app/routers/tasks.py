from __future__ import annotations

import logging
from datetime import datetime

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_db
from app.integrations.openai_client import get_openai
from app.integrations.storage import get_storage
from app.models.task import Task, TaskProof, TaskUpdate
from app.models.user import User
from app.schemas.task import (
    FormattedDraft,
    ProofOut,
    TaskCreateIn,
    TaskEditIn,
    TaskFormatTextIn,
    TaskOut,
    TaskTimelineEntry,
    TaskUpdateOut,
)
from app.security.deps import get_current_user, require_roles
from app.services import tasks as task_svc
from app.services.ai_extract import extract_draft
from app.services.letter import LetterContext, render_letter_pdf

log = logging.getLogger(__name__)
router = APIRouter(prefix="/tasks", tags=["tasks"])


def _task_to_out(task: Task, db: Session) -> TaskOut:
    assignee = db.get(User, task.assigned_to)
    return TaskOut(
        id=task.id,
        task_id=task.task_id,
        title=task.title,
        description=task.description,
        priority=task.priority,
        deadline=task.deadline,
        status=task.status,
        assigned_by=task.assigned_by,
        assigned_to=task.assigned_to,
        assigned_to_name=assignee.name if assignee else None,
        location=task.location,
        division_code=task.division_code,
        language=task.language,
        formatted_letter=task.formatted_letter,
        created_at=task.created_at,
        updated_at=task.updated_at,
    )


@router.get("/", response_model=list[TaskOut])
def list_tasks(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return [_task_to_out(t, db) for t in task_svc.list_tasks_for(db, user)]


@router.post("/create", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreateIn,
    user: User = Depends(require_roles("dfo", "super_admin")),
    db: Session = Depends(get_db),
):
    task = task_svc.create_task(db, creator=user, payload=payload)
    return _task_to_out(task, db)


@router.get("/{task_pk}", response_model=TaskOut)
def get_task(
    task_pk: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _task_to_out(task_svc.get_task_for(db, user, task_pk), db)


@router.patch("/{task_pk}/status", response_model=TaskUpdateOut)
async def update_status(
    task_pk: str,
    status_update: str = Form(...),
    message: str = Form(..., min_length=1, max_length=1000),
    voice_note: UploadFile | None = File(default=None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    task = task_svc.get_task_for(db, user, task_pk)

    voice_note_url: str | None = None
    if voice_note is not None and voice_note.filename:
        blob = await voice_note.read()
        if len(blob) > settings.voice_note_max_bytes:
            raise HTTPException(
                status_code=413,
                detail={"code": "voice_note_too_large", "message": "Max 10 MB"},
            )
        if voice_note.content_type and not voice_note.content_type.startswith("audio/"):
            raise HTTPException(
                status_code=415,
                detail={"code": "voice_note_type", "message": "Audio only"},
            )
        stored = get_storage().upload(
            prefix=f"voice-notes/{task.task_id}",
            filename=voice_note.filename or "note.webm",
            content=blob,
            content_type=voice_note.content_type or "audio/webm",
        )
        voice_note_url = stored.url

    upd = task_svc.apply_status_update(
        db,
        task=task,
        actor=user,
        target_status=status_update,
        message=message,
        voice_note_url=voice_note_url,
    )
    return TaskUpdateOut(
        id=upd.id,
        task_id=task.task_id,
        updated_by=upd.updated_by,
        status_update=upd.status_update,
        message=upd.message,
        voice_note_url=upd.voice_note_url,
        created_at=upd.created_at,
    )


@router.patch("/{task_pk}", response_model=TaskOut)
def edit_task(
    task_pk: str,
    payload: TaskEditIn,
    user: User = Depends(require_roles("dfo", "super_admin")),
    db: Session = Depends(get_db),
):
    task = task_svc.get_task_for(db, user, task_pk)
    updated = task_svc.edit_task(
        db,
        task=task,
        actor=user,
        payload=payload.model_dump(exclude_none=True),
    )
    return _task_to_out(updated, db)


@router.delete("/{task_pk}", response_model=TaskOut)
def cancel_task(
    task_pk: str,
    user: User = Depends(require_roles("dfo", "super_admin")),
    db: Session = Depends(get_db),
):
    task = task_svc.get_task_for(db, user, task_pk)
    if task.status == "completed":
        raise HTTPException(
            status_code=400,
            detail={"code": "already_completed", "message": "Cannot cancel completed task"},
        )
    task.status = "cancelled"
    task.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(task)
    return _task_to_out(task, db)


@router.post("/format-text", response_model=FormattedDraft)
def format_text(
    payload: TaskFormatTextIn,
    user: User = Depends(require_roles("dfo", "super_admin")),
):
    return extract_draft(text=payload.text, creator=user)


@router.post("/voice-create", response_model=FormattedDraft)
async def voice_create(
    audio: UploadFile = File(...),
    user: User = Depends(require_roles("dfo", "super_admin")),
):
    settings = get_settings()
    blob = await audio.read()
    if len(blob) > settings.voice_audio_max_bytes:
        raise HTTPException(
            status_code=413,
            detail={"code": "file_too_large", "message": "Audio exceeds size limit"},
        )

    if audio.content_type and not audio.content_type.startswith("audio/"):
        raise HTTPException(
            status_code=415,
            detail={"code": "unsupported_format", "message": "Audio format not supported"},
        )

    try:
        transcript = get_openai().transcribe(blob, audio.content_type or "audio/webm")
    except Exception as exc:  # noqa: BLE001
        log.exception("Whisper transcription failed")
        raise HTTPException(
            status_code=502,
            detail={"code": "transcription_failed", "message": str(exc)},
        )

    if not transcript.strip():
        raise HTTPException(
            status_code=502,
            detail={"code": "transcription_empty", "message": "Empty transcript"},
        )

    return extract_draft(text=transcript, creator=user, transcript=transcript)


@router.get("/{task_pk}/letter.pdf")
def export_pdf(
    task_pk: str,
    user: User = Depends(require_roles("dfo", "super_admin")),
    db: Session = Depends(get_db),
):
    task = task_svc.get_task_for(db, user, task_pk)
    creator = db.get(User, task.assigned_by)
    assignee = db.get(User, task.assigned_to)
    pdf = render_letter_pdf(
        LetterContext(
            task_id=task.task_id,
            title=task.title,
            description=task.description,
            deadline=task.deadline,
            priority=task.priority,
            assigned_to_name=assignee.name if assignee else "—",
            assigned_to_designation=(assignee.designation if assignee else "") or "—",
            assigned_by_name=creator.name if creator else "DFO",
            location=task.location,
            division_name=task.division_code,
            issuance_date=task.created_at,
            language=task.language or "hi",  # type: ignore[arg-type]
        )
    )
    headers = {"Content-Disposition": f'attachment; filename="{task.task_id}.pdf"'}
    return Response(content=pdf, media_type="application/pdf", headers=headers)


@router.get("/{task_pk}/timeline", response_model=list[TaskTimelineEntry])
def task_timeline(
    task_pk: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = task_svc.get_task_for(db, user, task_pk)
    users_by_id = {u.id: u for u in db.execute(select(User)).scalars()}

    def _name(uid: str | None) -> str | None:
        u = users_by_id.get(uid) if uid else None
        return u.name if u else None

    entries: list[TaskTimelineEntry] = [
        TaskTimelineEntry(
            kind="created",
            at=task.created_at,
            actor=_name(task.assigned_by),
            detail="Task created",
            status="pending",
        )
    ]
    for u in sorted(task.updates, key=lambda r: r.created_at):
        entries.append(
            TaskTimelineEntry(
                kind="update",
                at=u.created_at,
                actor=_name(u.updated_by),
                detail=u.message,
                status=u.status_update,
                voice_note_url=u.voice_note_url,
            )
        )
    for p in sorted(task.proofs, key=lambda r: r.uploaded_at):
        entries.append(
            TaskTimelineEntry(
                kind="proof",
                at=p.uploaded_at,
                actor=_name(p.uploaded_by),
                detail=p.caption,
                file_url=p.file_url,
                file_type=p.file_type,
            )
        )
    entries.sort(key=lambda e: e.at)
    return entries
