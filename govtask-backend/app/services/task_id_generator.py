"""R8 — Task_ID generation.

Format: ``FD-{DIVISION_CODE}-{YEAR}-{NNNNN}``

Counter increments are serialised through a unique row in
``task_id_counters`` with ``SELECT ... FOR UPDATE`` semantics. On SQLite
(used by the test suite) we fall back to plain re-reads inside a
transaction, which is correct because tests run single-threaded.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task import TaskIdCounter

TASK_ID_PATTERN = re.compile(r"^FD-[A-Z0-9]{2,10}-\d{4}-\d{5}$")
COUNTER_LIMIT = 99_999


def format_task_id(division_code: str, year: int, counter: int) -> str:
    return f"FD-{division_code.upper()}-{year:04d}-{counter:05d}"


def next_task_id(db: Session, division_code: str) -> str:
    year = datetime.now(timezone.utc).year
    division_code = division_code.upper()

    stmt = select(TaskIdCounter).where(
        TaskIdCounter.division_code == division_code,
        TaskIdCounter.year == year,
    )
    # Use SELECT...FOR UPDATE on dialects that support it.
    if db.bind and db.bind.dialect.name in {"postgresql", "mysql"}:
        stmt = stmt.with_for_update()

    counter = db.execute(stmt).scalar_one_or_none()
    if counter is None:
        counter = TaskIdCounter(division_code=division_code, year=year, last_value=0)
        db.add(counter)
        db.flush()  # surface unique-constraint conflicts early

    if counter.last_value >= COUNTER_LIMIT:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "code": "task_id_overflow",
                "message": f"Annual task identifier limit reached for {division_code}",
            },
        )

    counter.last_value += 1
    db.flush()
    return format_task_id(division_code, year, counter.last_value)
