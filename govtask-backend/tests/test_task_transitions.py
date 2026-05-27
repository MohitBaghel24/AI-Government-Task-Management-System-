from __future__ import annotations

from app.services.tasks import ALLOWED_TRANSITIONS, is_transition_allowed


def test_pending_to_in_progress_allowed():
    assert is_transition_allowed("pending", "in_progress")


def test_completed_terminal():
    for s in ("pending", "in_progress", "delayed", "cancelled"):
        assert not is_transition_allowed("completed", s)


def test_cancelled_terminal():
    for s in ("pending", "in_progress", "delayed", "completed"):
        assert not is_transition_allowed("cancelled", s)


def test_no_self_loops():
    for s in ALLOWED_TRANSITIONS:
        assert s not in ALLOWED_TRANSITIONS[s]


def test_invalid_pending_to_completed():
    assert not is_transition_allowed("pending", "completed")


def test_in_progress_paths():
    for target in ("completed", "delayed", "cancelled"):
        assert is_transition_allowed("in_progress", target)
