from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


Priority = Literal["low", "medium", "high", "urgent"]
Status = Literal["pending", "in_progress", "completed", "delayed", "cancelled"]


class TaskCreateIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1)
    priority: Priority
    deadline: datetime
    assigned_to: str
    location: str = Field(min_length=1, max_length=200)
    language: Literal["hi", "en"] = "hi"
    raw_voice_transcript: str = ""
    formatted_letter: str = ""


class TaskOut(BaseModel):
    id: str
    task_id: str
    title: str
    description: str
    priority: Priority
    deadline: datetime
    status: Status
    assigned_by: str
    assigned_to: str
    assigned_to_name: str | None = None
    location: str
    division_code: str
    language: str
    formatted_letter: str
    created_at: datetime
    updated_at: datetime


class TaskFormatTextIn(BaseModel):
    text: str = Field(min_length=1, max_length=5000)


class FormattedDraft(BaseModel):
    title: str | None
    description: str | None
    deadline: datetime | None
    priority: Priority | None
    assigned_employee_hint: str | None
    location: str | None
    language: Literal["hi", "en"]
    formatted_letter: str
    missing_fields: list[str] = []
    language_fallback: bool = False
    transcript: str = ""


class TaskStatusUpdateIn(BaseModel):
    status_update: Status
    message: str = Field(min_length=1, max_length=1000)


class TaskUpdateOut(BaseModel):
    id: str
    task_id: str
    updated_by: str
    status_update: str
    message: str
    voice_note_url: str | None
    created_at: datetime


class ProofOut(BaseModel):
    id: str
    task_id: str
    uploaded_by: str
    file_url: str
    file_type: str
    caption: str
    uploaded_at: datetime



class TaskEditIn(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, min_length=1)
    priority: Priority | None = None
    deadline: datetime | None = None
    location: str | None = Field(default=None, min_length=1, max_length=200)
    assigned_to: str | None = None


class ProfileUpdateIn(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    preferred_language: Literal["hi", "en"] | None = None


class TaskTimelineEntry(BaseModel):
    kind: Literal["created", "update", "proof"]
    at: datetime
    actor: str | None = None
    detail: str
    status: str | None = None
    file_url: str | None = None
    file_type: str | None = None
    voice_note_url: str | None = None
