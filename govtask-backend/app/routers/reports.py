from __future__ import annotations

from datetime import date, datetime
from io import BytesIO

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.lib import colors
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.task import Task
from app.models.user import User
from app.schemas.report import (
    DailySummaryOut,
    EmployeePerformance,
    StatCards,
    WeeklyPoint,
)
from app.security.deps import require_roles
from app.services import reports as report_svc

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/stats", response_model=StatCards)
def stats(
    user: User = Depends(require_roles("dfo", "super_admin")),
    db: Session = Depends(get_db),
):
    return report_svc.stat_cards_for_division(db, user.division_code)


@router.get("/weekly", response_model=list[WeeklyPoint])
def weekly(
    user: User = Depends(require_roles("dfo", "super_admin")),
    db: Session = Depends(get_db),
):
    return report_svc.weekly_points_for_division(db, user.division_code)


@router.get("/performance", response_model=list[EmployeePerformance])
def performance(
    user: User = Depends(require_roles("dfo", "super_admin")),
    db: Session = Depends(get_db),
):
    return report_svc.employee_performance(db, user.division_code)


@router.get("/daily-summary", response_model=DailySummaryOut)
def daily_summary(
    user: User = Depends(require_roles("dfo", "super_admin")),
    db: Session = Depends(get_db),
):
    summary = report_svc.latest_summary(db, user.division_code)
    if summary is None:
        summary = report_svc.generate_daily_summary(db, user.division_code)
    return DailySummaryOut(
        division_code=summary.division_code,
        summary_date=summary.summary_date,
        summary_text=summary.summary_text,
        is_fallback=summary.is_fallback,
        created_at=summary.created_at,
    )


@router.post("/daily-summary/generate", response_model=DailySummaryOut)
def regenerate_daily_summary(
    user: User = Depends(require_roles("dfo", "super_admin")),
    db: Session = Depends(get_db),
):
    summary = report_svc.generate_daily_summary(db, user.division_code)
    return DailySummaryOut(
        division_code=summary.division_code,
        summary_date=summary.summary_date,
        summary_text=summary.summary_text,
        is_fallback=summary.is_fallback,
        created_at=summary.created_at,
    )


@router.get("/export-pdf")
def export_pdf(
    user: User = Depends(require_roles("dfo", "super_admin")),
    db: Session = Depends(get_db),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    status_filter: str | None = Query(default=None),
):
    if start_date and end_date and end_date < start_date:
        raise HTTPException(status_code=400, detail={"code": "bad_date_range"})
    stmt = (
        select(Task)
        .where(Task.division_code == user.division_code)
        .order_by(Task.created_at.desc())
    )
    if start_date:
        stmt = stmt.where(Task.created_at >= datetime.combine(start_date, datetime.min.time()))
    if end_date:
        stmt = stmt.where(Task.created_at <= datetime.combine(end_date, datetime.max.time()))
    if status_filter:
        stmt = stmt.where(Task.status == status_filter)
    tasks = list(db.execute(stmt).scalars())

    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4)
    styles = getSampleStyleSheet()
    story = [
        Paragraph(f"<b>Forest Division Task Report — {user.division_name}</b>", styles["Title"]),
        Spacer(1, 12),
    ]
    if not tasks:
        story.append(Paragraph("No records found for the selected filters.", styles["Normal"]))
    else:
        rows = [["Task ID", "Title", "Assignee", "Priority", "Deadline", "Status"]]
        users_by_id = {u.id: u for u in db.execute(select(User)).scalars()}
        for t in tasks:
            assignee = users_by_id.get(t.assigned_to)
            rows.append(
                [
                    t.task_id,
                    t.title[:50],
                    assignee.name if assignee else "—",
                    t.priority,
                    t.deadline.strftime("%d-%m-%Y"),
                    t.status,
                ]
            )
        table = Table(rows, repeatRows=1)
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a4731")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ]
            )
        )
        story.append(table)
    doc.build(story)
    pdf = buf.getvalue()
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="govtask-report.pdf"'},
    )
