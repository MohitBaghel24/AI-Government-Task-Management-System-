from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_db
from app.integrations.storage import get_storage
from app.models.task import TaskProof
from app.models.user import User
from app.schemas.task import ProofOut
from app.security.deps import get_current_user, require_roles
from app.services import tasks as task_svc

router = APIRouter(prefix="/uploads", tags=["uploads"])

_TYPE_MAP = {
    "image/jpeg": "image",
    "image/png": "image",
    "image/webp": "image",
    "image/gif": "image",
    "video/mp4": "video",
    "video/webm": "video",
    "video/quicktime": "video",
    "audio/mpeg": "audio",
    "audio/mp3": "audio",
    "audio/wav": "audio",
    "audio/x-wav": "audio",
    "audio/m4a": "audio",
    "audio/x-m4a": "audio",
    "audio/webm": "audio",
    "application/pdf": "pdf",
}


@router.post("/proof", response_model=ProofOut, status_code=status.HTTP_201_CREATED)
async def upload_proof(
    task_id: str = Form(...),
    caption: str = Form(..., min_length=1, max_length=500),
    file: UploadFile = File(...),
    user: User = Depends(require_roles("employee")),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    blob = await file.read()
    if len(blob) > settings.proof_max_bytes:
        raise HTTPException(
            status_code=413,
            detail={"code": "file_size_exceeds_limit", "message": "Max 50 MB"},
        )

    declared = _TYPE_MAP.get(file.content_type or "")
    if declared is None:
        raise HTTPException(
            status_code=415,
            detail={"code": "file_type_not_allowed", "message": f"Type {file.content_type}"},
        )

    task = task_svc.get_task_for(db, user, task_id)
    storage = get_storage()
    stored = storage.upload(
        prefix=f"proofs/{task.task_id}",
        filename=file.filename or "upload",
        content=blob,
        content_type=file.content_type or "application/octet-stream",
    )

    try:
        proof = TaskProof(
            task_id=task.id,
            uploaded_by=user.id,
            file_url=stored.url,
            file_type=declared,
            caption=caption,
        )
        db.add(proof)
        db.commit()
        db.refresh(proof)
    except Exception:
        # R10.7 — orphan cleanup on DB failure
        storage.delete(stored.key)
        raise
    return ProofOut(
        id=proof.id,
        task_id=task.task_id,
        uploaded_by=proof.uploaded_by,
        file_url=proof.file_url,
        file_type=proof.file_type,
        caption=proof.caption,
        uploaded_at=proof.uploaded_at,
    )


@router.get("/{task_id}", response_model=list[ProofOut])
def list_proofs(
    task_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = task_svc.get_task_for(db, user, task_id)
    rows = list(
        db.execute(select(TaskProof).where(TaskProof.task_id == task.id)).scalars()
    )
    return [
        ProofOut(
            id=r.id,
            task_id=task.task_id,
            uploaded_by=r.uploaded_by,
            file_url=r.file_url,
            file_type=r.file_type,
            caption=r.caption,
            uploaded_at=r.uploaded_at,
        )
        for r in rows
    ]
