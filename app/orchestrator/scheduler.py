import asyncio
from collections.abc import Awaitable, Callable
from typing import TypeVar, Generic

T = TypeVar("T")

class TaskScheduler:
    def __init__(self, max_concurrency: int = 4):
        if max_concurrency < 1:
            raise ValueError("Concurrency must be ≥ 1")
        self.semaphore = asyncio.Semaphore(max_concurrency)

    async def run(self, tasks: list[T], execute: Callable[[T], Awaitable]) -> list:
        async def limited(task: T):
            async with self.semaphore:
                return await execute(task)
        
        return await asyncio.gather(
            *(limited(t) for t in tasks),
            return_exceptions=True
        )
