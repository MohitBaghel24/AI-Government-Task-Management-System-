"""R11 / R12 — Letter generator (text + PDF).

Both renderers consume the same ``LetterContext`` so they stay in sync.
"""

from __future__ import annotations

import io
from dataclasses import dataclass
from datetime import datetime
from typing import Literal

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

Language = Literal["hi", "en"]


@dataclass
class LetterContext:
    task_id: str
    title: str
    description: str
    deadline: datetime
    priority: str
    assigned_to_name: str
    assigned_to_designation: str
    assigned_by_name: str
    location: str
    division_name: str
    issuance_date: datetime
    language: Language


def _fmt_date(dt: datetime) -> str:
    return dt.strftime("%d-%m-%Y")


def render_letter_text(ctx: LetterContext) -> str:
    """Plain-text Hindi/English government letter body."""

    if ctx.language == "hi":
        return (
            "वन विभाग, छत्तीसगढ़ शासन\n"
            f"{ctx.division_name} वन मंडल\n\n"
            "कार्य आदेश\n"
            f"कार्य क्र.: {ctx.task_id}\n"
            f"दिनांक: {_fmt_date(ctx.issuance_date)}\n\n"
            f"प्रति,\n{ctx.assigned_to_name}\n{ctx.assigned_to_designation}\n\n"
            f"विषय: {ctx.title}\n\n"
            "महोदय,\n\n"
            f"आपको निम्नलिखित कार्य सौंपा जाता है:\n\n{ctx.description}\n\n"
            f"कार्य की अंतिम तिथि: {_fmt_date(ctx.deadline)}\n"
            f"प्राथमिकता स्तर: {ctx.priority}\n"
            f"कार्य स्थान: {ctx.location}\n\n"
            "कृपया निर्धारित समय सीमा में कार्य पूर्ण कर प्रतिवेदन प्रस्तुत करें।\n\n"
            f"भवदीय,\nDFO {ctx.assigned_by_name}\n{ctx.division_name} वन मंडल"
        )

    return (
        "Forest Department, Government of Chhattisgarh\n"
        f"{ctx.division_name} Forest Division\n\n"
        "Work Order\n"
        f"Task No.: {ctx.task_id}\n"
        f"Date: {_fmt_date(ctx.issuance_date)}\n\n"
        f"To,\n{ctx.assigned_to_name}\n{ctx.assigned_to_designation}\n\n"
        f"Subject: {ctx.title}\n\n"
        "Sir/Madam,\n\n"
        f"You are assigned the following task:\n\n{ctx.description}\n\n"
        f"Deadline: {_fmt_date(ctx.deadline)}\n"
        f"Priority: {ctx.priority}\n"
        f"Location: {ctx.location}\n\n"
        "Please complete the assignment within the stipulated time and submit your report.\n\n"
        f"Yours faithfully,\nDFO {ctx.assigned_by_name}\n{ctx.division_name} Forest Division"
    )


# ---------------------------------------------------------------------------
# PDF generation — Devanagari embedding when available
# ---------------------------------------------------------------------------


_DEVA_FONT_NAME = "Helvetica"
_FONT_CANDIDATES = (
    "/Library/Fonts/Tiro Devanagari Hindi.ttf",
    "/System/Library/Fonts/Supplemental/DevanagariSangamMN.ttc",
    "/usr/share/fonts/truetype/lohit-devanagari/Lohit-Devanagari.ttf",
)
_FONT_REGISTERED = False


def _register_devanagari_font() -> str:
    """Best-effort font registration; falls back to Helvetica."""

    global _FONT_REGISTERED, _DEVA_FONT_NAME
    if _FONT_REGISTERED:
        return _DEVA_FONT_NAME

    for path in _FONT_CANDIDATES:
        try:
            pdfmetrics.registerFont(TTFont("Devanagari", path))
            _DEVA_FONT_NAME = "Devanagari"
            _FONT_REGISTERED = True
            return _DEVA_FONT_NAME
        except Exception:  # noqa: BLE001
            continue
    _FONT_REGISTERED = True
    return _DEVA_FONT_NAME


def render_letter_pdf(ctx: LetterContext) -> bytes:
    body = render_letter_text(ctx)
    font = _register_devanagari_font() if ctx.language == "hi" else "Helvetica"

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="GovBody",
            parent=styles["Normal"],
            fontName=font,
            fontSize=11,
            leading=16,
        )
    )

    story = []
    for para in body.split("\n"):
        story.append(Paragraph(para if para else "&nbsp;", styles["GovBody"]))
        story.append(Spacer(1, 4))
    doc.build(story)
    return buf.getvalue()
