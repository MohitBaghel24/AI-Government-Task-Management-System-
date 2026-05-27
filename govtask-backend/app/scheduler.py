"""APScheduler hooks for daily summaries (R16), deadline reminders (R13.4),
and notification retry worker (R13.6 / R13.7)."""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy import select

from app.config import get_settings
from app.db import SessionLocal
from app.models.notification import Notification
from app.models.task import Task
from app.models.user import User
from app.services import notifications as notif_svc
from app.services import reports as report_svc

log = logging.getLogger(__name__)

scheduler = BackgroundScheduler(timezone="Asia/Kolkata")


def _generate_all_summaries():
    db = SessionLocal()
    try:
        divisions = list({u.division_code for u in db.execute(select(User)).scalars()})
        for code in divisions:
            try:
                report_svc.generate_daily_summary(db, code)
            except Exception:  # noqa: BLE001
                log.exception("daily summary failed for %s", code)
    finally:
        db.close()


def _send_due_reminders():
    db = SessionLocal()
    try:
        now = datetime.now(timezone.utc)
        lower = now + timedelta(hours=23, minutes=55)
        upper = now + timedelta(hours=24, minutes=5)
        tasks = list(
            db.execute(
                select(Task).where(
                    Task.deadline >= lower,
                    Task.deadline <= upper,
                    Task.status.notin_(["completed", "cancelled"]),
                )
            ).scalars()
        )
        for t in tasks:
            already = db.execute(
                select(Notification).where(
                    Notification.task_id == t.id,
                    Notification.kind == "deadline_reminder",
                )
            ).scalar_one_or_none()
            if already:
                continue
            employee = db.get(User, t.assigned_to)
            if employee is None or not employee.phone:
                continue
            notif_svc.schedule_deadline_reminder(db, task=t, employee=employee)
        db.commit()
    finally:
        db.close()


def _retry_notifications():
    db = SessionLocal()
    try:
        notif_svc.retry_failed_notifications(db)
    finally:
        db.close()


def start_scheduler() -> None:
    if scheduler.running:
        return
    settings = get_settings()
    scheduler.add_job(
        _generate_all_summaries,
        CronTrigger(
            hour=settings.daily_summary_hour_ist,
            minute=settings.daily_summary_minute_ist,
        ),
        id="daily_summary",
        replace_existing=True,
    )
    scheduler.add_job(
        _send_due_reminders,
        CronTrigger(minute="*/5"),
        id="deadline_reminders",
        replace_existing=True,
    )
    scheduler.add_job(
        _retry_notifications,
        CronTrigger(minute="*/2"),
        id="notification_retry",
        replace_existing=True,
    )
    scheduler.start()


def stop_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
