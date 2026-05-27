from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class NotificationOut(BaseModel):
    id: str
    user_id: str
    task_id: str
    channel: str
    kind: str
    message: str
    status: str
    failure_reason: str | None
    attempt_count: int
    sent_at: datetime
    finalized_at: datetime | None
