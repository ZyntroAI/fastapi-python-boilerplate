import asyncio
import pytest


@pytest.mark.asyncio
async def test_backoff_caps_at_max_delay() -> None:
    from worker_snippet import WorkerSettings, compute_backoff_seconds

    settings = WorkerSettings(retry_base_seconds=2.0, retry_max_seconds=30.0)
    assert compute_backoff_seconds(1, settings.retry_base_seconds, settings.retry_max_seconds) == 2.0
    assert compute_backoff_seconds(3, settings.retry_base_seconds, settings.retry_max_seconds) == 8.0
    assert compute_backoff_seconds(10, settings.retry_base_seconds, settings.retry_max_seconds) == 30.0


@pytest.mark.asyncio
async def test_lease_timeout_triggers_timeout_error() -> None:
    from worker_snippet import WorkerSettings, run_with_lease_and_timeout

    settings = WorkerSettings(
        lease_seconds=5,
        heartbeat_seconds=1,
        task_timeout_seconds=0.05,
    )
    renewals = 0

    async def renew(_task_id: str, _worker_id: str) -> bool:
        nonlocal renewals
        renewals += 1
        return True

    async def slow_tool() -> str:
        await asyncio.sleep(1.0)
        return "done"

    with pytest.raises(asyncio.TimeoutError):
        await run_with_lease_and_timeout("task-1", settings, slow_tool, renew)
