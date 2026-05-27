"""langdetect-backed classification with deterministic fallback."""

from __future__ import annotations

import re
from typing import Literal

Lang = Literal["hi", "en", "unknown"]

_DEVANAGARI = re.compile(r"[\u0900-\u097F]")


def detect_language(text: str) -> Lang:
    if not text or not text.strip():
        return "unknown"

    # Heuristic: any Devanagari character → Hindi; all-ASCII letters → English.
    if _DEVANAGARI.search(text):
        return "hi"

    # Use langdetect when available for ambiguous cases.
    try:
        from langdetect import DetectorFactory, detect

        DetectorFactory.seed = 0  # deterministic
        code = detect(text)
        if code.startswith("hi"):
            return "hi"
        if code.startswith("en"):
            return "en"
        return "unknown"
    except Exception:  # noqa: BLE001
        return "en" if re.search(r"[A-Za-z]", text) else "unknown"
