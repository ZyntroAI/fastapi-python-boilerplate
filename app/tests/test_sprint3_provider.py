from app.providers.base import BaseProviderAdapter
from app.runtime.task_repository import TaskRepository


def test_task_stores_provider_id():
    repo = TaskRepository(":memory:")
    task_id = repo.create("manus-demo-001", {"prompt": "Hello agent"})
    repo.set_provider_task_id(task_id, "manus-1001", "lease-abc")
    loaded = repo.get(task_id)
    assert loaded["provider_task_id"] == "manus-1001"
