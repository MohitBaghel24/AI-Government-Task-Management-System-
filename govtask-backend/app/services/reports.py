"""R14 / R16 / R17 — dashboards, daily summary, performance."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from typing import List

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.integrations.openai_client import get_openai
from app.models.daily_summary import DailySummary
from app.models.task import Task
from app.models.user import User
from app.schemas.report import EmployeePerformance, StatCards, WeeklyPoint


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _aware(dt: datetime | None) -> datetime | None:
    """Coerce naive datetimes to UTC (SQLite drops tzinfo on read)."""
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _is_overdue(task: Task, now: datetime) -> bool:
    deadline = _aware(task.deadline)
    return task.status != "completed" and deadline is not None and deadline < now


def stat_cards_for_division(db: Session, division_code: str) -> StatCards:
    tasks = list(
        db.execute(
            select(Task).where(Task.division_code == division_code)
        ).scalars()
    )
    now = _utcnow()
    return StatCards(
        total=len(tasks),
        pending=sum(1 for t in tasks if t.status == "pending"),
        in_progress=sum(1 for t in tasks if t.status == "in_progress"),
        completed=sum(1 for t in tasks if t.status == "completed"),
        delayed=sum(1 for t in tasks if _is_overdue(t, now)),
        urgent=sum(1 for t in tasks if t.priority == "urgent"),
    )


def weekly_points_for_division(db: Session, division_code: str) -> List[WeeklyPoint]:
    now = _utcnow()
    points: List[WeeklyPoint] = []
    by_day: dict[date, dict[str, int]] = {}
    tasks = list(
        db.execute(
            select(Task).where(Task.division_code == division_code)
        ).scalars()
    )

    for offset in range(6, -1, -1):
        d = (now - timedelta(days=offset)).date()
        by_day[d] = {"completed": 0, "created": 0}

    for t in tasks:
        created = _aware(t.created_at)
        if created and created.date() in by_day:
            by_day[created.date()]["created"] += 1
        if t.status == "completed":
            updated = _aware(t.updated_at)
            if updated and updated.date() in by_day:
                by_day[updated.date()]["completed"] += 1

    for d in sorted(by_day):
        points.append(
            WeeklyPoint(
                day=d,
                completed=by_day[d]["completed"],
                created=by_day[d]["created"],
            )
        )
    return points


def employee_performance(db: Session, division_code: str) -> List[EmployeePerformance]:
    employees = list(
        db.execute(
            select(User).where(
                User.division_code == division_code, User.role == "employee"
            )
        ).scalars()
    )
    now = _utcnow()
    out: List[EmployeePerformance] = []
    for emp in employees:
        tasks = list(
            db.execute(select(Task).where(Task.assigned_to == emp.id)).scalars()
        )
        out.append(
            EmployeePerformance(
                user_id=emp.id,
                name=emp.name,
                assigned=len(tasks),
                completed=sum(1 for t in tasks if t.status == "completed"),
                delayed=sum(1 for t in tasks if _is_overdue(t, now)),
                pending=sum(1 for t in tasks if t.status in {"pending", "in_progress"}),
            )
        )
    return out


def fallback_summary_text(stats: StatCards) -> str:
    return (
        "अधिकारी महोदय,\n"
        f"आज कुल {stats.total} कार्य, "
        f"लंबित {stats.pending}, प्रगति में {stats.in_progress}, "
        f"पूर्ण {stats.completed}, विलंबित {stats.delayed}, "
        f"अत्यावश्यक {stats.urgent}।\n"
        "कृपया विलंबित कार्यों पर ध्यान दें।"
    )


def generate_daily_summary(db: Session, division_code: str) -> DailySummary:
    stats = stat_cards_for_division(db, division_code)
    today = date.today()
    text = get_openai().daily_summary(stats.model_dump())
    fallback = text is None
    if fallback:
        text = fallback_summary_text(stats)

    existing = db.execute(
        select(DailySummary).where(
            DailySummary.division_code == division_code,
            DailySummary.summary_date == today,
        )
    ).scalar_one_or_none()
    if existing:
        existing.summary_text = text
        existing.is_fallback = fallback
        db.commit()
        db.refresh(existing)
        return existing

    row = DailySummary(
        division_code=division_code,
        summary_date=today,
        summary_text=text,
        is_fallback=fallback,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def latest_summary(db: Session, division_code: str) -> DailySummary | None:
    return db.execute(
        select(DailySummary)
        .where(DailySummary.division_code == division_code)
        .order_by(DailySummary.summary_date.desc())
    ).scalar_one_or_none()
