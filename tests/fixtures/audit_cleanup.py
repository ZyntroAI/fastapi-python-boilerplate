import asyncio
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
import logging

import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from tests.helpers.db_cleanup import delete_and_verify_no_audit_rows_remain

logger = logging.getLogger(__name__)

@dataclass
class TrackedGatherRun:
    active_tasks: set[asyncio.Task[None]] = field(default_factory=set)
    created_correlation_ids: list[str] = field(default_factory=list)

@pytest_asyncio.fixture
async def tracked_gather_run(
    db_engine: AsyncEngine,
) -> AsyncIterator[TrackedGatherRun]:
    session_factory: async_sessionmaker[AsyncSession] = async_sessionmaker(
        bind=db_engine, expire_on_commit=False
    )
    run_context = TrackedGatherRun()
    try:
        yield run_context
    finally:
        pending: list[asyncio.Task[None]] = list(run_context.active_tasks)
        gather_errors: list[BaseException] = []
        if pending:
            results: list[None | BaseException] = await asyncio.gather(
                *pending, return_exceptions=True
            )
            for idx, item in enumerate(results):
                if isinstance(item, BaseException):
                    gather_errors.append(item)
                    logger.warning("Background task %d raised %s: %s", idx, type(item).__name__, item)
        deleted: int = await delete_and_verify_no_audit_rows_remain(
            session_factory=session_factory,
            correlation_ids=run_context.created_correlation_ids,
        )
        assert deleted == len(run_context.created_correlation_ids)
        if gather_errors:
            msg = f"Background tasks raised {len(gather_errors)} error(s) during teardown"
            raise ExceptionGroup(msg, gather_errors)
