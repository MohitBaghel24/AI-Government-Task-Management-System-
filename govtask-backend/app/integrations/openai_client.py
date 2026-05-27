"""OpenAI adapter for Whisper transcription and GPT-4o extraction.

Falls back to deterministic stubs when ``OPENAI_API_KEY`` is unset so the
voice/text creation flows remain functional in local development.
"""

from __future__ import annotations

import json
import logging
import re
from datetime import datetime, timedelta, timezone
from typing import Protocol

from app.config import get_settings

log = logging.getLogger(__name__)


class OpenAIAdapter(Protocol):
    def transcribe(self, audio_bytes: bytes, content_type: str) -> str: ...
    def extract_task(self, transcript: str, language: str) -> dict: ...
    def daily_summary(self, stats: dict) -> str | None: ...


# ---------------------------------------------------------------------------
# Stub implementation — works without any API key.
# ---------------------------------------------------------------------------


_PRIORITY_HI = {"उच्च": "high", "अत्यावश्यक": "urgent", "मध्यम": "medium", "कम": "low"}
_PRIORITY_EN = {"urgent": "urgent", "high": "high", "medium": "medium", "low": "low"}


class StubOpenAI:
    """Heuristic stand-in for GPT-4o. Good enough for demos and tests."""

    def transcribe(self, audio_bytes: bytes, content_type: str) -> str:
        # Without real Whisper we fabricate a plausible Hindi transcript that
        # the heuristics below can parse. The actual content is not important.
        return "ज़ोन 4 का निरीक्षण कल शाम 5 बजे तक करें। प्राथमिकता उच्च। स्थान: ज़ोन 4।"

    def extract_task(self, transcript: str, language: str) -> dict:
        priority = "medium"
        for word, p in {**_PRIORITY_HI, **_PRIORITY_EN}.items():
            if word.lower() in transcript.lower():
                priority = p
                break

        # Title = first sentence or first 60 chars
        title = re.split(r"[।.!?]", transcript, maxsplit=1)[0].strip()[:60] or "Forest task"

        # Naive deadline: tomorrow 5pm
        deadline = (datetime.now(timezone.utc) + timedelta(days=1)).replace(
            hour=11, minute=30, second=0, microsecond=0
        )  # 17:00 IST

        # Location heuristic
        loc_match = re.search(r"(zone\s*\d+|ज़ोन\s*\d+|Beat[-\s]?\d+|Compartment\s*\d+)", transcript, re.IGNORECASE)
        location = loc_match.group(0) if loc_match else "Division HQ"

        return {
            "title": title,
            "description": transcript,
            "deadline": deadline.isoformat(),
            "priority": priority,
            "assigned_employee_hint": None,
            "location": location,
        }

    def daily_summary(self, stats: dict) -> str | None:
        # Returning None makes Report_Service produce a deterministic Hindi
        # fallback summary using the raw counts (matches R16 fallback).
        return None


# ---------------------------------------------------------------------------
# Real implementation — used when OPENAI_API_KEY is configured.
# ---------------------------------------------------------------------------


class RealOpenAI:
    def __init__(self, api_key: str) -> None:
        from openai import OpenAI

        self._client = OpenAI(api_key=api_key)

    def transcribe(self, audio_bytes: bytes, content_type: str) -> str:
        import io

        f = io.BytesIO(audio_bytes)
        f.name = "audio.webm" if "webm" in content_type else "audio.mp3"
        resp = self._client.audio.transcriptions.create(
            model="whisper-1",
            file=f,
            response_format="verbose_json",
        )
        return getattr(resp, "text", "") or ""

    def extract_task(self, transcript: str, language: str) -> dict:
        prompt = (
            "You are an official government task management assistant for the "
            "Forest Department of Chhattisgarh, India. Extract structured task "
            "fields from the transcript and return JSON with keys: "
            "task_title, description, deadline (ISO 8601), priority "
            "(low|medium|high|urgent), assigned_employee_hint, location. "
            "Reply ONLY with JSON.\n\n"
            f"Transcript: {transcript!r}\nLanguage: {language}\n"
        )
        resp = self._client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
        )
        try:
            data = json.loads(resp.choices[0].message.content or "{}")
        except json.JSONDecodeError:
            log.warning("GPT-4o returned non-JSON content")
            return StubOpenAI().extract_task(transcript, language)
        return {
            "title": data.get("task_title") or data.get("title"),
            "description": data.get("description"),
            "deadline": data.get("deadline"),
            "priority": data.get("priority"),
            "assigned_employee_hint": data.get("assigned_employee_hint"),
            "location": data.get("location"),
        }

    def daily_summary(self, stats: dict) -> str | None:
        prompt = (
            "Generate a 3-4 line professional Hindi briefing for a DFO. Start "
            f"with 'अधिकारी महोदय,'. Stats: {json.dumps(stats, ensure_ascii=False)}"
        )
        try:
            resp = self._client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=300,
            )
            return resp.choices[0].message.content
        except Exception:  # noqa: BLE001 — we surface a fallback summary
            log.exception("daily_summary failed; falling back")
            return None


def get_openai() -> OpenAIAdapter:
    settings = get_settings()
    if not settings.openai_api_key:
        return StubOpenAI()
    try:
        return RealOpenAI(settings.openai_api_key)
    except Exception:  # noqa: BLE001
        log.exception("Failed to initialize OpenAI client; using stub")
        return StubOpenAI()
