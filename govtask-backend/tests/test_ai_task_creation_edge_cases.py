"""Edge-case tests for the AI task-creation pipeline.

Covers:
  • Invalid / empty voice input
  • Missing required task details (title, description, deadline)
  • Unsupported languages and language fallback
  • Voice-create endpoint validation (size limit, MIME type, transcription failure)
  • Format-text endpoint validation
  • Stub OpenAI extraction heuristics
  • Priority coercion and deadline parsing helpers
"""

from __future__ import annotations

import io
from datetime import datetime, timedelta, timezone
from typing import Any
from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.integrations.openai_client import StubOpenAI
from app.models.user import User
from app.schemas.task import FormattedDraft, TaskFormatTextIn
from app.services.ai_extract import (
    _coerce_priority,
    _parse_deadline,
    extract_draft,
)
from app.services.language import detect_language


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_user(**overrides: Any) -> User:
    defaults = dict(
        id="u-dfo-1",
        name="Test DFO",
        designation="DFO",
        phone="+919999900000",
        email="dfo@test.gov.in",
        role="dfo",
        division_code="KWD",
        division_name="Kawardha",
        is_active=True,
        preferred_language="hi",
    )
    defaults.update(overrides)
    return User(**defaults)


# ---------------------------------------------------------------------------
# 1. Language detection edge cases
# ---------------------------------------------------------------------------


class TestLanguageDetectionEdgeCases:
    def test_empty_string(self):
        assert detect_language("") == "unknown"

    def test_whitespace_only(self):
        assert detect_language("   \t\n  ") == "unknown"

    def test_numeric_only(self):
        result = detect_language("1234567890")
        assert result in {"en", "unknown"}

    def test_special_characters_only(self):
        result = detect_language("!@#$%^&*()")
        assert result in {"en", "unknown"}

    def test_mixed_hindi_english(self):
        assert detect_language("ज़ोन 4 inspection tomorrow") == "hi"

    def test_devanagari_always_hindi(self):
        assert detect_language("क") == "hi"

    def test_unsupported_language_chinese(self):
        result = detect_language("请检查区域四的边界")
        assert result in {"en", "unknown"}

    def test_unsupported_language_arabic(self):
        result = detect_language("تفقد حدود المنطقة الرابعة")
        assert result in {"en", "unknown"}

    def test_unsupported_language_japanese(self):
        result = detect_language("ゾーン4の境界を確認してください")
        assert result in {"en", "unknown"}

    def test_unsupported_language_korean(self):
        result = detect_language("구역 4의 경계를 확인하세요")
        assert result in {"en", "unknown"}

    def test_unsupported_language_russian(self):
        result = detect_language("Проверьте границы зоны четыре")
        assert result in {"en", "unknown"}

    def test_single_emoji(self):
        result = detect_language("🌲")
        assert result in {"en", "unknown"}

    def test_very_long_english_text(self):
        text = "boundary survey " * 500
        assert detect_language(text) == "en"

    def test_very_long_hindi_text(self):
        text = "ज़ोन का निरीक्षण " * 500
        assert detect_language(text) == "hi"


# ---------------------------------------------------------------------------
# 2. Priority coercion edge cases
# ---------------------------------------------------------------------------


class TestPriorityCoercion:
    @pytest.mark.parametrize("value,expected", [
        ("low", "low"),
        ("medium", "medium"),
        ("high", "high"),
        ("urgent", "urgent"),
    ])
    def test_valid_priorities(self, value: str, expected: str):
        assert _coerce_priority(value) == expected

    @pytest.mark.parametrize("value,expected", [
        ("LOW", "low"),
        ("HIGH", "high"),
        ("  Medium  ", "medium"),
        ("URGENT", "urgent"),
    ])
    def test_case_insensitive(self, value: str, expected: str):
        assert _coerce_priority(value) == expected

    def test_none_defaults_to_medium(self):
        assert _coerce_priority(None) == "medium"

    def test_empty_string_defaults_to_medium(self):
        assert _coerce_priority("") == "medium"

    def test_garbage_defaults_to_medium(self):
        assert _coerce_priority("super-critical") == "medium"

    def test_numeric_string_defaults_to_medium(self):
        assert _coerce_priority("5") == "medium"


# ---------------------------------------------------------------------------
# 3. Deadline parsing edge cases
# ---------------------------------------------------------------------------


class TestDeadlineParsing:
    def test_valid_iso_string(self):
        result = _parse_deadline("2025-06-15T17:00:00+05:30")
        assert isinstance(result, datetime)

    def test_zulu_string(self):
        result = _parse_deadline("2025-06-15T11:30:00Z")
        assert isinstance(result, datetime)

    def test_datetime_passthrough(self):
        dt = datetime(2025, 6, 15, 17, 0)
        assert _parse_deadline(dt) is dt

    def test_empty_string_returns_none(self):
        assert _parse_deadline("") is None

    def test_none_returns_none(self):
        assert _parse_deadline(None) is None

    def test_invalid_date_string(self):
        assert _parse_deadline("not-a-date") is None

    def test_integer_returns_none(self):
        assert _parse_deadline(12345) is None

    def test_partial_date(self):
        assert _parse_deadline("2025-13-45") is None

    def test_unix_timestamp_string(self):
        assert _parse_deadline("1718400000") is None


# ---------------------------------------------------------------------------
# 4. Stub OpenAI extraction heuristics
# ---------------------------------------------------------------------------


class TestStubOpenAIExtraction:
    def setup_method(self):
        self.stub = StubOpenAI()

    def test_extract_with_hindi_priority_keyword(self):
        transcript = "ज़ोन 4 का निरीक्षण कल शाम 5 बजे तक करें। प्राथमिकता उच्च।"
        result = self.stub.extract_task(transcript, "hi")
        assert result["priority"] == "high"
        assert result["title"]
        assert result["description"] == transcript

    def test_extract_with_english_priority_keyword(self):
        result = self.stub.extract_task("Complete the urgent survey of zone 3", "en")
        assert result["priority"] == "urgent"

    def test_extract_no_priority_keyword_defaults_medium(self):
        result = self.stub.extract_task("Do the boundary check", "en")
        assert result["priority"] == "medium"

    def test_extract_no_location_defaults_division_hq(self):
        result = self.stub.extract_task("Complete the annual report", "en")
        assert result["location"] == "Division HQ"

    def test_extract_location_from_zone_reference(self):
        result = self.stub.extract_task("Inspect zone 5 immediately", "en")
        assert "zone 5" in result["location"].lower()

    def test_extract_deadline_always_future(self):
        result = self.stub.extract_task("Complete any task", "en")
        deadline = datetime.fromisoformat(result["deadline"])
        assert deadline > datetime.now(timezone.utc)

    def test_extract_title_truncated_at_60_chars(self):
        long_text = "A" * 200
        result = self.stub.extract_task(long_text, "en")
        assert len(result["title"]) <= 60

    def test_extract_empty_transcript_gives_fallback_title(self):
        result = self.stub.extract_task("", "en")
        assert result["title"] == "Forest task"

    def test_stub_transcribe_returns_hindi_text(self):
        transcript = self.stub.transcribe(b"fake-audio-bytes", "audio/webm")
        assert isinstance(transcript, str)
        assert len(transcript) > 0
        assert detect_language(transcript) == "hi"

    def test_stub_daily_summary_returns_none(self):
        assert self.stub.daily_summary({"total": 5}) is None


# ---------------------------------------------------------------------------
# 5. extract_draft — missing fields and language fallback
# ---------------------------------------------------------------------------


class TestExtractDraftEdgeCases:
    @patch("app.services.ai_extract.get_openai")
    def test_missing_title_in_extraction(self, mock_openai: MagicMock):
        adapter = MagicMock()
        adapter.extract_task.return_value = {
            "title": "",
            "description": "Do something",
            "deadline": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
            "priority": "medium",
            "location": "Zone 1",
        }
        mock_openai.return_value = adapter

        draft = extract_draft(text="Do something", creator=_make_user())
        assert "title" in draft.missing_fields
        assert draft.title is None
        assert draft.formatted_letter == ""

    @patch("app.services.ai_extract.get_openai")
    def test_missing_description_in_extraction(self, mock_openai: MagicMock):
        adapter = MagicMock()
        adapter.extract_task.return_value = {
            "title": "Survey",
            "description": "",
            "deadline": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
            "priority": "high",
            "location": "Zone 2",
        }
        mock_openai.return_value = adapter

        draft = extract_draft(text="", creator=_make_user())
        assert "description" in draft.missing_fields

    @patch("app.services.ai_extract.get_openai")
    def test_missing_deadline_in_extraction(self, mock_openai: MagicMock):
        adapter = MagicMock()
        adapter.extract_task.return_value = {
            "title": "Survey",
            "description": "Survey description",
            "deadline": "not-a-date",
            "priority": "medium",
            "location": "Zone 3",
        }
        mock_openai.return_value = adapter

        draft = extract_draft(text="Survey description", creator=_make_user())
        assert "deadline" in draft.missing_fields
        assert draft.deadline is None
        assert draft.formatted_letter == ""

    @patch("app.services.ai_extract.get_openai")
    def test_all_fields_missing(self, mock_openai: MagicMock):
        adapter = MagicMock()
        adapter.extract_task.return_value = {
            "title": "",
            "description": "",
            "deadline": "",
            "priority": None,
            "location": "",
        }
        mock_openai.return_value = adapter

        draft = extract_draft(text="", creator=_make_user())
        assert set(draft.missing_fields) == {"title", "description", "deadline"}
        assert draft.priority is None
        assert draft.formatted_letter == ""

    @patch("app.services.ai_extract.get_openai")
    def test_all_fields_present_generates_letter(self, mock_openai: MagicMock):
        adapter = MagicMock()
        deadline_str = (datetime.now(timezone.utc) + timedelta(days=2)).isoformat()
        adapter.extract_task.return_value = {
            "title": "Boundary Survey",
            "description": "Complete the boundary survey for zone 5",
            "deadline": deadline_str,
            "priority": "high",
            "location": "Zone 5",
        }
        mock_openai.return_value = adapter

        draft = extract_draft(
            text="Complete the boundary survey for zone 5",
            creator=_make_user(),
        )
        assert draft.missing_fields == []
        assert draft.formatted_letter != ""
        assert "Boundary Survey" in draft.formatted_letter

    @patch("app.services.ai_extract.get_openai")
    def test_unsupported_language_falls_back_to_english(self, mock_openai: MagicMock):
        adapter = MagicMock()
        deadline_str = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
        adapter.extract_task.return_value = {
            "title": "Task",
            "description": "Desc",
            "deadline": deadline_str,
            "priority": "low",
            "location": "HQ",
        }
        mock_openai.return_value = adapter

        draft = extract_draft(text="请检查区域四的边界", creator=_make_user())
        assert draft.language == "en"
        assert draft.language_fallback is True

    @patch("app.services.ai_extract.get_openai")
    def test_hindi_text_detected_no_fallback(self, mock_openai: MagicMock):
        adapter = MagicMock()
        deadline_str = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
        adapter.extract_task.return_value = {
            "title": "निरीक्षण",
            "description": "ज़ोन 4 का निरीक्षण करें",
            "deadline": deadline_str,
            "priority": "high",
            "location": "ज़ोन 4",
        }
        mock_openai.return_value = adapter

        draft = extract_draft(
            text="ज़ोन 4 का निरीक्षण करें",
            creator=_make_user(),
        )
        assert draft.language == "hi"
        assert draft.language_fallback is False

    @patch("app.services.ai_extract.get_openai")
    def test_transcript_stored_on_draft(self, mock_openai: MagicMock):
        adapter = MagicMock()
        adapter.extract_task.return_value = {
            "title": "T",
            "description": "D",
            "deadline": "",
            "priority": "medium",
            "location": "L",
        }
        mock_openai.return_value = adapter

        draft = extract_draft(
            text="voice input",
            creator=_make_user(),
            transcript="raw voice transcript",
        )
        assert draft.transcript == "raw voice transcript"

    @patch("app.services.ai_extract.get_openai")
    def test_no_transcript_defaults_to_empty(self, mock_openai: MagicMock):
        adapter = MagicMock()
        adapter.extract_task.return_value = {
            "title": "T",
            "description": "D",
            "deadline": "",
            "priority": "medium",
            "location": "L",
        }
        mock_openai.return_value = adapter

        draft = extract_draft(text="typed text", creator=_make_user())
        assert draft.transcript == ""

    @patch("app.services.ai_extract.get_openai")
    def test_none_fields_in_extraction_response(self, mock_openai: MagicMock):
        adapter = MagicMock()
        adapter.extract_task.return_value = {
            "title": None,
            "description": None,
            "deadline": None,
            "priority": None,
            "location": None,
        }
        mock_openai.return_value = adapter

        draft = extract_draft(text="something", creator=_make_user())
        assert draft.title is None
        assert "title" in draft.missing_fields
        assert draft.location == "Division HQ"

    @patch("app.services.ai_extract.get_openai")
    def test_employee_hint_forwarded(self, mock_openai: MagicMock):
        adapter = MagicMock()
        adapter.extract_task.return_value = {
            "title": "T",
            "description": "D",
            "deadline": "",
            "priority": "medium",
            "location": "L",
            "assigned_employee_hint": "Ramesh",
        }
        mock_openai.return_value = adapter

        draft = extract_draft(text="assign to Ramesh", creator=_make_user())
        assert draft.assigned_employee_hint == "Ramesh"


# ---------------------------------------------------------------------------
# 6. Voice-create and format-text endpoint edge cases (via TestClient)
# ---------------------------------------------------------------------------


@pytest.fixture()
def client():
    """TestClient with auth and DB dependencies overridden."""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    from app.db import Base, get_db
    from app.security.deps import get_current_user

    # Build a minimal FastAPI app using only the tasks router to avoid heavy
    # startup (scheduler, Firebase, etc.).
    from fastapi import FastAPI
    from app.routers.tasks import router as tasks_router

    app = FastAPI()
    app.include_router(tasks_router)

    dfo = _make_user()

    test_engine = create_engine(
        "sqlite:///:memory:", connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(bind=test_engine)
    TestSession = sessionmaker(
        bind=test_engine, autoflush=False, autocommit=False
    )

    def override_get_current_user():
        return dfo

    def override_get_db():
        db = TestSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_current_user] = override_get_current_user
    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app, raise_server_exceptions=False) as c:
        yield c


class TestVoiceCreateEndpoint:
    def test_no_audio_file(self, client: TestClient):
        resp = client.post("/tasks/voice-create")
        assert resp.status_code == 422

    def test_oversized_audio_rejected(self, client: TestClient):
        blob = b"\x00" * (26 * 1024 * 1024)
        resp = client.post(
            "/tasks/voice-create",
            files={"audio": ("big.webm", io.BytesIO(blob), "audio/webm")},
        )
        assert resp.status_code == 413
        assert resp.json()["detail"]["code"] == "file_too_large"

    def test_non_audio_mime_rejected(self, client: TestClient):
        resp = client.post(
            "/tasks/voice-create",
            files={"audio": ("doc.pdf", io.BytesIO(b"fake"), "application/pdf")},
        )
        assert resp.status_code == 415
        assert resp.json()["detail"]["code"] == "unsupported_format"

    @patch("app.routers.tasks.get_openai")
    def test_transcription_failure_returns_502(
        self, mock_openai: MagicMock, client: TestClient
    ):
        adapter = MagicMock()
        adapter.transcribe.side_effect = RuntimeError("Whisper unavailable")
        mock_openai.return_value = adapter

        resp = client.post(
            "/tasks/voice-create",
            files={"audio": ("note.webm", io.BytesIO(b"\x00" * 100), "audio/webm")},
        )
        assert resp.status_code == 502
        assert resp.json()["detail"]["code"] == "transcription_failed"

    @patch("app.routers.tasks.get_openai")
    def test_empty_transcript_returns_502(
        self, mock_openai: MagicMock, client: TestClient
    ):
        adapter = MagicMock()
        adapter.transcribe.return_value = "   "
        mock_openai.return_value = adapter

        resp = client.post(
            "/tasks/voice-create",
            files={"audio": ("note.webm", io.BytesIO(b"\x00" * 100), "audio/webm")},
        )
        assert resp.status_code == 502
        assert resp.json()["detail"]["code"] == "transcription_empty"

    def test_valid_small_audio_succeeds(self, client: TestClient):
        resp = client.post(
            "/tasks/voice-create",
            files={"audio": ("note.webm", io.BytesIO(b"\x00" * 50), "audio/webm")},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "title" in data
        assert "language" in data

    def test_audio_without_content_type_rejected(self, client: TestClient):
        resp = client.post(
            "/tasks/voice-create",
            files={"audio": ("note.webm", io.BytesIO(b"\x00" * 50), None)},
        )
        # Default content-type is application/octet-stream which is not audio/*
        assert resp.status_code == 415


class TestFormatTextEndpoint:
    def test_empty_text_rejected(self, client: TestClient):
        resp = client.post("/tasks/format-text", json={"text": ""})
        assert resp.status_code == 422

    def test_text_exceeding_max_length_rejected(self, client: TestClient):
        resp = client.post("/tasks/format-text", json={"text": "A" * 5001})
        assert resp.status_code == 422

    def test_valid_english_text(self, client: TestClient):
        resp = client.post(
            "/tasks/format-text",
            json={"text": "Conduct boundary survey for compartment 12"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["language"] == "en"
        assert data["language_fallback"] is False

    def test_valid_hindi_text(self, client: TestClient):
        resp = client.post(
            "/tasks/format-text",
            json={"text": "ज़ोन 4 का निरीक्षण कल शाम 5 बजे तक करें"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["language"] == "hi"

    def test_unsupported_language_text(self, client: TestClient):
        resp = client.post(
            "/tasks/format-text",
            json={"text": "请检查区域四的边界调查结果"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["language"] == "en"
        assert data["language_fallback"] is True

    def test_whitespace_only_text_accepted_with_fallback(self, client: TestClient):
        resp = client.post("/tasks/format-text", json={"text": "   "})
        # Whitespace passes Pydantic min_length (3 chars) but detect_language
        # returns "unknown", triggering English fallback.
        assert resp.status_code == 200
        data = resp.json()
        assert data["language"] == "en"
        assert data["language_fallback"] is True

    def test_minimal_text_input(self, client: TestClient):
        resp = client.post("/tasks/format-text", json={"text": "x"})
        assert resp.status_code == 200

    def test_missing_text_field(self, client: TestClient):
        resp = client.post("/tasks/format-text", json={})
        assert resp.status_code == 422


# ---------------------------------------------------------------------------
# 7. Pydantic schema validation edge cases
# ---------------------------------------------------------------------------


class TestSchemaValidation:
    def test_task_format_text_in_min_length(self):
        with pytest.raises(Exception):
            TaskFormatTextIn(text="")

    def test_task_format_text_in_max_length(self):
        with pytest.raises(Exception):
            TaskFormatTextIn(text="A" * 5001)

    def test_task_format_text_in_valid(self):
        model = TaskFormatTextIn(text="Hello")
        assert model.text == "Hello"

    def test_formatted_draft_defaults(self):
        draft = FormattedDraft(
            title=None,
            description=None,
            deadline=None,
            priority=None,
            assigned_employee_hint=None,
            location=None,
            language="en",
            formatted_letter="",
        )
        assert draft.missing_fields == []
        assert draft.language_fallback is False
        assert draft.transcript == ""
