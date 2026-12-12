from app.runtime.task_repository import TaskRepository


def test_expired_lease_recovery():
    repo = TaskRepository(":memory:")
    task_id = repo.create("recovery-key-001", {"work": "recovery test"})

    # First worker claims it
    task1 = repo.claim_next(lease_seconds=1)
    assert task1 is not None
    assert task1["id"] == task_id

    # Simulate crash: first worker never completes
    import time
    time.sleep(1.2)

    # Second worker can now reclaim it
    task2 = repo.claim_next(lease_seconds=10)
    assert task2 is not None
    assert task2["id"] == task_id
