"""Tests for the starter Agent Control Layer runtime."""

import json
from pathlib import Path
import sys

AGENT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AGENT_DIR))

import pytest  # noqa: E402
from executor import Executor, ExecutionError  # noqa: E402
from journal import Journal  # noqa: E402
from planner import create_task  # noqa: E402
from report_generator import generate_report, write_report  # noqa: E402
from validator import validate_task  # noqa: E402


def test_planner_creates_valid_task():
    task = create_task("summarize_text", {"text": "Hello   world"})
    assert validate_task(task)["valid"] is True
    assert task["task_type"] == "text_processing"


def test_unknown_action_is_rejected_by_planner():
    with pytest.raises(ValueError):
        create_task("run_shell", {"command": "echo unsafe"})


def test_executor_runs_allowlisted_action():
    task = create_task("summarize_text", {"text": "hello   world"})
    result = Executor().execute(task)
    assert result["status"] == "PASS"
    assert result["result"]["excerpt"] == "hello world"


def test_executor_rejects_unknown_action():
    task = create_task("summarize_text", {"text": "hello"})
    task["action"] = "run_shell"
    with pytest.raises(ExecutionError):
        Executor().execute(task)


def test_required_keys_validation():
    task = create_task(
        "validate_payload",
        {"name": "ZyntroAI"},
        required_keys=["name", "email"],
    )
    result = Executor().execute(task)
    assert result["result"]["valid"] is False
    assert result["result"]["missing_keys"] == ["email"]


def test_policy_timeout_limit_is_enforced():
    task = create_task("summarize_text", {"text": "hello"}, timeout_seconds=121)
    assert validate_task(task)["valid"] is False


def test_journal_round_trip(tmp_path):
    journal = Journal(tmp_path / "logs" / "events.jsonl")
    journal.record("task.started", "task-123", {"action": "summarize_text"})
    events = journal.read_all()
    assert len(events) == 1
    assert events[0]["task_id"] == "task-123"


def test_report_status_and_write(tmp_path):
    report = generate_report([{"task_id": "task-1", "status": "PASS"}])
    assert report["status"] == "PASS"
    target = write_report(report, tmp_path / "reports" / "run.json")
    assert json.loads(target.read_text(encoding="utf-8"))["summary"]["passed"] == 1


def test_empty_report_is_pending():
    assert generate_report([])["status"] == "PENDING"


def test_invalid_task_shape_is_rejected():
    assert validate_task({"task_id": "bad"})["valid"] is False
