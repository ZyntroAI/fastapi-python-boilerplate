import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
import logging
from typing import TypeVar

logger = logging.getLogger(__name__)
T = TypeVar("T")


@dataclass(frozen=True)
class WorkerSettings:
    worker_id: str = "worker-local"
    worker_concurrency: int = 4
    lease_seconds: int = 60
    heartbeat_seconds: int = 15
    retry_base_seconds: float = 2.0
    retry_max_seconds: float = 300.0
    task_timeout_seconds: float = 120.0

    def __post_init__(self) -> None:
        if self.heartbeat_seconds >= self.lease_seconds:
            raise ValueError("HEARTBEAT_SECONDS must be strictly less than LEASE_SECONDS")


def compute_backoff_seconds(attempt: int, base: float, max_delay: float) -> float:
    return min(max_delay, base * (2 ** max(0, attempt - 1)))


async def maintain_lease_heartbeat(
    task_id: str,
    worker_id: str,
    interval_seconds: float,
    renew_fn: Callable[[str, str], Awaitable[bool]],
    stop_event: asyncio.Event,
) -> None:
    while not stop_event.is_set():
        try:
            await asyncio.wait_for(stop_event.wait(), timeout=interval_seconds)
            break
        except asyncio.TimeoutError:
            still_owned = await renew_fn(task_id, worker_id)
            if not still_owned:
                logger.warning("Lost lease for task=%s worker=%s", task_id, worker_id)
                return


async def run_with_lease_and_timeout(
    task_id: str,
    settings: WorkerSettings,
    coro: Callable[[], Awaitable[T]],
    renew_fn: Callable[[str, str], Awaitable[bool]],
) -> T:
    stop_event = asyncio.Event()
    heartbeat_task = asyncio.create_task(
        maintain_lease_heartbeat(
            task_id=task_id,
            worker_id=settings.worker_id,
            interval_seconds=settings.heartbeat_seconds,
            renew_fn=renew_fn,
            stop_event=stop_event,
        )
    )
    try:
        return await asyncio.wait_for(coro(), timeout=settings.task_timeout_seconds)
    finally:
        stop_event.set()
        await heartbeat_task
