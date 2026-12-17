from app.runtime.task_repository import TaskRepository
from app.runtime.state_machine import is_valid_transition, TaskStatus


def test_create_and_get_task():
    repo = TaskRepository(":memory:")
    task_id = repo.create("demo-key-001", {"work": "test"})
    task = repo.get(task_id)
    assert task is not None
    assert task["status"] == "queued"


def test_idempotency():
    repo = TaskRepository(":memory:")
    first = repo.create("idem-001", {})
    second = repo.create("idem-001", {})
    assert first == second


def test_valid_transition():
    assert is_valid_transition(TaskStatus.QUEUED, TaskStatus.RUNNING)
    assert not is_valid_transition(TaskStatus.SUCCEEDED, TaskStatus.RUNNING)
