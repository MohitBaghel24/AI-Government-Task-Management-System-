from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


def _uuid() -> str:
    return str(uuid.uuid4())


def _now() -> datetime:
    return datetime.now(timezone.utc)


class Task(Base):
    """R8 — task persistence and identifier generation."""

    __tablename__ = "tasks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    task_id: Mapped[str] = mapped_column(String(40), unique=True, index=True)

    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)
    raw_voice_transcript: Mapped[str] = mapped_column(Text, default="")
    formatted_letter: Mapped[str] = mapped_column(Text, default="")

    priority: Mapped[str] = mapped_column(String(10))   # low / medium / high / urgent
    deadline: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(20), default="pending", index=True)

    assigned_by: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"))
    assigned_to: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), index=True)

    department: Mapped[str] = mapped_column(String(100), default="Forest Department")
    location: Mapped[str] = mapped_column(String(200))
    division_code: Mapped[str] = mapped_column(String(10), index=True)
    language: Mapped[str] = mapped_column(String(5), default="hi")

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_now, onupdate=_now
    )

    updates: Mapped[list["TaskUpdate"]] = relationship(
        back_populates="task", cascade="all, delete-orphan"
    )
    proofs: Mapped[list["TaskProof"]] = relationship(
        back_populates="task", cascade="all, delete-orphan"
    )


class TaskUpdate(Base):
    """R9 — employee status updates."""

    __tablename__ = "task_updates"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    task_id: Mapped[str] = mapped_column(String(36), ForeignKey("tasks.id"), index=True)
    updated_by: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"))

    status_update: Mapped[str] = mapped_column(String(20))
    message: Mapped[str] = mapped_column(Text)
    voice_note_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)

    task: Mapped[Task] = relationship(back_populates="updates")


class TaskProof(Base):
    """R10 — proof uploads."""

    __tablename__ = "task_proofs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    task_id: Mapped[str] = mapped_column(String(36), ForeignKey("tasks.id"), index=True)
    uploaded_by: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"))

    file_url: Mapped[str] = mapped_column(String(500))
    file_type: Mapped[str] = mapped_column(String(10))   # image / video / audio / pdf
    caption: Mapped[str] = mapped_column(String(500))

    uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)

    task: Mapped[Task] = relationship(back_populates="proofs")


class TaskIdCounter(Base):
    """R8 — monotonic per-(division, year) counter, with row locking."""

    __tablename__ = "task_id_counters"
    __table_args__ = (UniqueConstraint("division_code", "year", name="uq_division_year"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    division_code: Mapped[str] = mapped_column(String(10), index=True)
    year: Mapped[int] = mapped_column(Integer, index=True)
    last_value: Mapped[int] = mapped_column(Integer, default=0)
