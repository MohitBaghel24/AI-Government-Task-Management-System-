from __future__ import annotations

from datetime import datetime, timezone

import pytest
from fastapi import HTTPException

from app.models.task import TaskIdCounter
from app.services.task_id_generator import (
    COUNTER_LIMIT,
    TASK_ID_PATTERN,
    format_task_id,
    next_task_id,
)


def test_format_task_id_matches_pattern():
    tid = format_task_id("KWD", 2026, 124)
    assert tid == "FD-KWD-2026-00124"
    assert TASK_ID_PATTERN.match(tid)


def test_format_uppercases_division_code():
    assert format_task_id("kwd", 2026, 1) == "FD-KWD-2026-00001"


def test_counter_monotonic_per_division(db_session):
    a = next_task_id(db_session, "KWD")
    b = next_task_id(db_session, "KWD")
    c = next_task_id(db_session, "BSP")
    db_session.commit()

    assert a.endswith("00001")
    assert b.endswith("00002")
    assert c.endswith("00001")
    assert TASK_ID_PATTERN.match(a)
    assert TASK_ID_PATTERN.match(b)
    assert TASK_ID_PATTERN.match(c)


def test_counter_overflow_raises(db_session):
    year = datetime.now(timezone.utc).year
    db_session.add(
        TaskIdCounter(division_code="KWD", year=year, last_value=COUNTER_LIMIT)
    )
    db_session.flush()

    with pytest.raises(HTTPException) as exc:
        next_task_id(db_session, "KWD")
    assert exc.value.detail["code"] == "task_id_overflow"
