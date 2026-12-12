import json
import pytest
from pathlib import Path

from app.runtime.replay import replay, reduce_event


def test_replay_rejects_sequence_gap():
    events = [
        {"sequence": 1, "event_type": "task.created", "payload": {}},
        {"sequence": 3, "event_type": "task.succeeded", "payload": {}},
    ]
    with pytest.raises(ValueError, match="sequence gap"):
        replay(events)


def test_replay_rejects_duplicate_sequence():
    events = [
        {"sequence": 1, "event_type": "task.created", "payload": {}},
        {"sequence": 1, "event_type": "task.claimed", "payload": {}},
    ]
    with pytest.raises(ValueError, match="Duplicate or out-of-order"):
        replay(events)


def test_replay_reconstructs_success():
    events = [
        {"sequence": 1, "event_type": "task.created", "payload": {}},
        {"sequence": 2, "event_type": "task.claimed", "payload": {}},
        {"sequence": 3, "event_type": "task.succeeded", "payload": {}},
    ]
    state = replay(events)
    assert state["status"] == "succeeded"
    assert state["last_sequence"] == 3


def test_replay_captures_provider_mapping():
    events = [
        {"sequence": 1, "event_type": "task.created", "payload": {}},
        {
            "sequence": 2,
            "event_type": "provider.task.submitted",
            "payload": {"provider_task_id": "manus-123"},
        },
    ]
    state = replay(events)
    assert state["provider_task_id"] == "manus-123"
    assert state["status"] == "queued"


def test_replay_does_not_mutate_input():
    events = [
        {"sequence": 1, "event_type": "task.created", "payload": {"x": 1}},
    ]
    original = json.dumps(events[0]["payload"])
    replay(events)
    assert json.dumps(events[0]["payload"]) == original
