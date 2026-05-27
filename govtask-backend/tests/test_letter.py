from __future__ import annotations

from datetime import datetime, timezone

from app.services.letter import LetterContext, render_letter_text


def _ctx(language: str) -> LetterContext:
    return LetterContext(
        task_id="FD-KWD-2026-00001",
        title="Inspection",
        description="Inspect zone 4",
        deadline=datetime(2026, 5, 30, tzinfo=timezone.utc),
        priority="urgent",
        assigned_to_name="Ramesh Kumar",
        assigned_to_designation="Forest Guard",
        assigned_by_name="Anita Sharma",
        location="Zone 4",
        division_name="Kawardha",
        issuance_date=datetime(2026, 5, 1, tzinfo=timezone.utc),
        language=language,  # type: ignore[arg-type]
    )


def test_hindi_template_contains_required_headings():
    body = render_letter_text(_ctx("hi"))
    assert "वन विभाग" in body
    assert "छत्तीसगढ़ शासन" in body
    assert "FD-KWD-2026-00001" in body
    assert "01-05-2026" in body
    assert "30-05-2026" in body


def test_english_template_contains_required_headings():
    body = render_letter_text(_ctx("en"))
    assert "Forest Department" in body
    assert "Government of Chhattisgarh" in body
    assert "Task No.: FD-KWD-2026-00001" in body
