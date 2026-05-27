"""R6 / R7 — Field extraction + formatted-letter draft."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from app.integrations.openai_client import get_openai
from app.models.user import User
from app.schemas.task import FormattedDraft
from app.services.language import detect_language
from app.services.letter import LetterContext, render_letter_text

REQUIRED_FIELDS = ("title", "description", "deadline")


def _coerce_priority(value: str | None) -> Literal["low", "medium", "high", "urgent"]:
    v = (value or "").strip().lower()
    if v in {"low", "medium", "high", "urgent"}:
        return v  # type: ignore[return-value]
    return "medium"


def _parse_deadline(value: object) -> datetime | None:
    if isinstance(value, datetime):
        return value
    if isinstance(value, str) and value:
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    return None


def extract_draft(
    *,
    text: str,
    creator: User,
    transcript: str | None = None,
) -> FormattedDraft:
    detected = detect_language(text)
    language: Literal["hi", "en"]
    language_fallback = False
    if detected == "unknown":
        language = "en"
        language_fallback = True
    else:
        language = detected  # type: ignore[assignment]

    raw = get_openai().extract_task(text, language)
    title = (raw.get("title") or "").strip() or None
    description = (raw.get("description") or text).strip() or None
    deadline = _parse_deadline(raw.get("deadline"))
    priority = _coerce_priority(raw.get("priority"))
    location = (raw.get("location") or "Division HQ").strip() or "Division HQ"
    employee_hint = raw.get("assigned_employee_hint")

    missing: list[str] = []
    if not title:
        missing.append("title")
    if not description:
        missing.append("description")
    if not deadline:
        missing.append("deadline")

    formatted_letter = ""
    if title and description and deadline:
        formatted_letter = render_letter_text(
            LetterContext(
                task_id="FD-{division}-{year}-#####",
                title=title,
                description=description,
                deadline=deadline,
                priority=priority,
                assigned_to_name="<assignee>",
                assigned_to_designation="<designation>",
                assigned_by_name=creator.name,
                location=location,
                division_name=creator.division_name,
                issuance_date=datetime.utcnow(),
                language=language,
            )
        )

    return FormattedDraft(
        title=title,
        description=description,
        deadline=deadline,
        priority=priority if not missing else None,
        assigned_employee_hint=employee_hint,
        location=location,
        language=language,
        formatted_letter=formatted_letter,
        missing_fields=missing,
        language_fallback=language_fallback,
        transcript=transcript or "",
    )
