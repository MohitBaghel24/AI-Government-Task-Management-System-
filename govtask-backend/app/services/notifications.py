"""R13 / R21 — Notification dispatch + audit log.

For local development we send synchronously through the Twilio adapter.
``schedule_assignment_notifications`` is invoked from Task_Service after a
task is persisted (R13.1). A separate background job retries records
that are still in ``failed`` state (R13.6).
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.integrations.twilio_client import TwilioAdapter, get_twilio
from app.models.notification import Notification
from app.models.task import Task
from app.models.user import User

log = logging.getLogger(__name__)

MAX_RETRIES = 3
BACKOFF_SECONDS = (30, 60, 120)


def _render_assignment(task: Task, employee: User) -> str:
    if (employee.preferred_language or "en") == "hi":
        return (
            f"नमस्ते {employee.name} जी, आपको एक नया कार्य सौंपा गया है।\n"
            f"कार्य क्र.: {task.task_id}\n"
            f"कार्य: {task.title}\n"
            f"अंतिम तिथि: {task.deadline.strftime('%d-%m-%Y')}\n"
            f"प्राथमिकता: {task.priority}\n"
            "कार्य पूर्ण होने पर GovTask ऐप में स्थिति अपडेट करें।\n"
            "- DFO कार्यालय"
        )
    return (
        f"Hello {employee.name},\n"
        f"You have been assigned a new task.\n"
        f"Task No.: {task.task_id}\n"
        f"Title: {task.title}\n"
        f"Deadline: {task.deadline.strftime('%d-%m-%Y')}\n"
        f"Priority: {task.priority}\n"
        "Update the task status in the GovTask app once it is completed.\n"
        "- DFO Office"
    )


def _render_reminder(task: Task, employee: User) -> str:
    if (employee.preferred_language or "en") == "hi":
        return (
            f"⚠️ अनुस्मारक: कार्य क्र. {task.task_id} की अंतिम तिथि कल है।\n"
            f"कार्य: {task.title}\n"
            "कृपया समय पर पूर्ण करें।"
        )
    return (
        f"Reminder: Task {task.task_id} is due tomorrow.\n"
        f"Title: {task.title}\n"
        "Please complete it on time."
    )


def _send_one(
    db: Session,
    *,
    employee: User,
    task: Task,
    channel: str,
    kind: str,
    body: str,
    twilio: TwilioAdapter,
) -> Notification:
    notif = Notification(
        user_id=employee.id,
        task_id=task.id,
        channel=channel,
        kind=kind,
        message=body,
        status="pending",
        attempt_count=0,
        sent_at=datetime.now(timezone.utc),
    )
    db.add(notif)
    db.flush()

    if not employee.phone:
        notif.status = "failed"
        notif.failure_reason = "missing_phone_number"
        notif.finalized_at = datetime.now(timezone.utc)
        return notif

    sender = twilio.send_sms if channel == "sms" else twilio.send_whatsapp
    notif.attempt_count = 1
    try:
        ok = sender(employee.phone, body)
    except Exception as exc:  # noqa: BLE001
        ok = False
        notif.failure_reason = f"exception:{exc}"

    if ok:
        notif.status = "sent"
        notif.finalized_at = datetime.now(timezone.utc)
    else:
        notif.status = "failed"
        if not notif.failure_reason:
            notif.failure_reason = "twilio_failure"
        notif.finalized_at = datetime.now(timezone.utc)
    return notif


def schedule_assignment_notifications(
    db: Session, *, task: Task, employee: User
) -> list[Notification]:
    """Synchronously send SMS + WhatsApp assignment notifications."""

    twilio = get_twilio()
    body = _render_assignment(task, employee)
    notifications = []
    for channel in ("sms", "whatsapp"):
        notifications.append(
            _send_one(
                db,
                employee=employee,
                task=task,
                channel=channel,
                kind="assignment",
                body=body,
                twilio=twilio,
            )
        )
    db.flush()
    return notifications


def schedule_deadline_reminder(
    db: Session, *, task: Task, employee: User
) -> list[Notification]:
    twilio = get_twilio()
    body = _render_reminder(task, employee)
    notifications = []
    for channel in ("sms", "whatsapp"):
        notifications.append(
            _send_one(
                db,
                employee=employee,
                task=task,
                channel=channel,
                kind="deadline_reminder",
                body=body,
                twilio=twilio,
            )
        )
    db.flush()
    return notifications



def retry_failed_notifications(db: Session) -> int:
    """Background-worker step: retry recently-failed notifications.

    Returns the number of notifications updated.
    """

    twilio = get_twilio()
    cutoff = datetime.now(timezone.utc) - timedelta(seconds=BACKOFF_SECONDS[-1] * 4)
    rows = list(
        db.execute(
            select(Notification).where(
                Notification.status == "failed",
                Notification.attempt_count < MAX_RETRIES + 1,
                Notification.sent_at >= cutoff,
            )
        ).scalars()
    )
    n = 0
    for notif in rows:
        attempt = notif.attempt_count
        if attempt >= MAX_RETRIES + 1:
            continue
        # Backoff: wait at least BACKOFF_SECONDS[attempt-1] since last attempt.
        if notif.finalized_at and (
            datetime.now(timezone.utc) - notif.finalized_at
        ).total_seconds() < BACKOFF_SECONDS[min(attempt - 1, len(BACKOFF_SECONDS) - 1)]:
            continue

        user = db.get(User, notif.user_id)
        if user is None or not user.phone:
            continue

        sender = twilio.send_sms if notif.channel == "sms" else twilio.send_whatsapp
        try:
            ok = sender(user.phone, notif.message)
        except Exception as exc:  # noqa: BLE001
            ok = False
            notif.failure_reason = f"exception:{exc}"

        notif.attempt_count += 1
        notif.finalized_at = datetime.now(timezone.utc)
        if ok:
            notif.status = "sent"
            notif.failure_reason = None
            n += 1
    db.commit()
    return n
