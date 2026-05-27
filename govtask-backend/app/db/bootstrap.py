"""Create schema and seed demo data.

Run with::

    python -m app.db.bootstrap
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

# noqa: F401 — importing models registers them with the metadata
from app import models  # noqa: F401
from app.db import Base, SessionLocal, engine
from app.models.task import Task
from app.models.user import User
from app.security.passwords import hash_password
from app.services import notifications as notif_svc
from app.services.task_id_generator import next_task_id

DIVISION_CODE = "KWD"
DIVISION_NAME = "Kawardha"


def _seed(session) -> None:
    if session.query(User).count() > 0:
        return

    dfo = User(
        name="Anita Sharma",
        designation="Divisional Forest Officer",
        email="dfo@kawardha.gov.in",
        phone="+919999900100",
        role="dfo",
        division_code=DIVISION_CODE,
        division_name=DIVISION_NAME,
        password_hash=hash_password("dfo-demo!"),
        preferred_language="hi",
    )
    fg = User(
        name="Ramesh Kumar",
        designation="Forest Guard",
        phone="+919999900001",
        role="employee",
        division_code=DIVISION_CODE,
        division_name=DIVISION_NAME,
        preferred_language="hi",
    )
    bo = User(
        name="Suresh Yadav",
        designation="Beat Officer",
        phone="+919999900002",
        role="employee",
        division_code=DIVISION_CODE,
        division_name=DIVISION_NAME,
        preferred_language="hi",
    )
    ranger = User(
        name="Pooja Verma",
        designation="Range Officer",
        phone="+919999900003",
        role="employee",
        division_code=DIVISION_CODE,
        division_name=DIVISION_NAME,
        preferred_language="en",
    )
    session.add_all([dfo, fg, bo, ranger])
    session.flush()

    seeds = [
        {
            "title": "ज़ोन 4 निरीक्षण",
            "description": "ज़ोन 4 का दैनिक निरीक्षण करें और रिपोर्ट प्रस्तुत करें।",
            "priority": "urgent",
            "deadline": datetime.now(timezone.utc) + timedelta(days=1, hours=11, minutes=30),
            "assignee": fg,
            "location": "Zone 4",
            "language": "hi",
        },
        {
            "title": "वृक्षारोपण गणना",
            "description": "बीट-3 में वृक्षारोपण की पुष्टि और संख्या दर्ज करें।",
            "priority": "medium",
            "deadline": datetime.now(timezone.utc) + timedelta(days=5),
            "assignee": bo,
            "location": "Beat-3",
            "language": "hi",
        },
        {
            "title": "Compartment 12 boundary survey",
            "description": "Conduct boundary survey for compartment 12 and submit map updates.",
            "priority": "high",
            "deadline": datetime.now(timezone.utc) + timedelta(days=3),
            "assignee": ranger,
            "location": "Compartment 12",
            "language": "en",
        },
    ]

    for data in seeds:
        tid = next_task_id(session, DIVISION_CODE)
        task = Task(
            task_id=tid,
            title=data["title"],
            description=data["description"],
            priority=data["priority"],
            deadline=data["deadline"],
            status="pending",
            assigned_by=dfo.id,
            assigned_to=data["assignee"].id,
            location=data["location"],
            division_code=DIVISION_CODE,
            language=data["language"],
        )
        session.add(task)
        session.flush()
        notif_svc.schedule_assignment_notifications(session, task=task, employee=data["assignee"])

    session.commit()


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        _seed(db)
    finally:
        db.close()
    print("Bootstrap complete.")


if __name__ == "__main__":
    main()
