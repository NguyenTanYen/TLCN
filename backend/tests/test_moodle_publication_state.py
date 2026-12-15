from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.services import lms


def test_failed_publication_retains_intent_and_can_be_retried(monkeypatch):
    db = Mock()
    exam = SimpleNamespace(publish_flag=False, moodle_results_state=None)
    send = Mock(side_effect=[lms.MoodleWSError("Moodle unavailable"),
                             {"saved": 2, "sent": 2, "notfound": []}])
    monkeypatch.setattr(lms, "_send_results", send)

    with pytest.raises(lms.MoodleWSError):
        lms.push_results(db, exam, publish=True)

    assert exam.publish_flag is True
    assert exam.moodle_results_state == "failed"
    db.refresh.assert_called_once_with(exam, with_for_update=True)
    db.commit.assert_called_once()

    result = lms.push_results(db, exam)

    assert exam.publish_flag is True
    assert result["moodle_results_state"] == exam.moodle_results_state == "synced"
    assert db.commit.call_count == 2


def test_partial_publication_and_acknowledged_withdrawal(monkeypatch):
    db = Mock()
    exam = SimpleNamespace(publish_flag=True, moodle_results_state=None)
    monkeypatch.setattr(lms, "_send_results", Mock(return_value={"saved": 1, "sent": 2, "notfound": ["SV002"]}))

    assert lms.push_results(db, exam)["moodle_results_state"] == "partial"
    assert lms.push_results(db, exam, publish=False)["moodle_results_state"] == "synced"
    assert exam.publish_flag is False


def test_failed_withdrawal_can_be_retried_without_republishing(monkeypatch):
    db = Mock()
    exam = SimpleNamespace(publish_flag=True, moodle_results_state="synced")
    send = Mock(side_effect=[lms.MoodleWSError("timeout"), {"saved": 1, "sent": 1, "notfound": []}])
    monkeypatch.setattr(lms, "_send_results", send)

    with pytest.raises(lms.MoodleWSError):
        lms.push_results(db, exam, publish=False)

    assert exam.publish_flag is False
    assert exam.moodle_results_state == "failed"
    assert lms.push_results(db, exam)["moodle_results_state"] == "synced"
    assert exam.publish_flag is False
