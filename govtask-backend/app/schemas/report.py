from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel


class StatCards(BaseModel):
    total: int
    pending: int
    in_progress: int
    completed: int
    delayed: int
    urgent: int


class WeeklyPoint(BaseModel):
    day: date
    completed: int
    created: int


class EmployeePerformance(BaseModel):
    user_id: str
    name: str
    assigned: int
    completed: int
    delayed: int
    pending: int


class DailySummaryOut(BaseModel):
    division_code: str
    summary_date: date
    summary_text: str
    is_fallback: bool
    created_at: datetime
