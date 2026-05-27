from __future__ import annotations

from app.services.language import detect_language


def test_detect_hindi():
    assert detect_language("ज़ोन 4 का निरीक्षण कल शाम 5 बजे तक करें") == "hi"


def test_detect_english():
    assert detect_language("Conduct a boundary survey for compartment twelve") == "en"


def test_unknown_for_empty():
    assert detect_language("") == "unknown"
    assert detect_language("   ") == "unknown"
