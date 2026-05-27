from __future__ import annotations

import uuid
from datetime import date, datetime, timezone

from sqlalchemy import Boolean, Date, DateTime, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


def _uuid() -> str:
    return str(uuid.uuid4())


def _now() -> datetime:
    return datetime.now(timezone.utc)


class DailySummary(Base):
    """R16 — AI Hindi briefing per division per day."""

    __tablename__ = "daily_summaries"
    __table_args__ = (UniqueConstraint("division_code", "summary_date", name="uq_division_date"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    division_code: Mapped[str] = mapped_column(String(10), index=True)
    summary_date: Mapped[date] = mapped_column(Date, index=True)
    summary_text: Mapped[str] = mapped_column(Text)
    is_fallback: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
