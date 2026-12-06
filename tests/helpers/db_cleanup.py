from collections.abc import Sequence

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.models.job_audit import JobAuditLog

async def delete_and_verify_no_audit_rows_remain(
    *,
    session_factory: async_sessionmaker[AsyncSession],
    correlation_ids: Sequence[str],
) -> int:
    if not correlation_ids:
        return 0
    id_list: list[str] = list(correlation_ids)
    async with session_factory() as session:
        before: int = int((await session.execute(
            select(func.count()).select_from(JobAuditLog).where(
                JobAuditLog.task_correlation_id.in_(id_list)
            )
        )).scalar_one())
        await session.execute(delete(JobAuditLog).where(
            JobAuditLog.task_correlation_id.in_(id_list)
        ))
        await session.commit()
        remaining: list[JobAuditLog] = list(
            (await session.execute(select(JobAuditLog).where(
                JobAuditLog.task_correlation_id.in_(id_list)
            ))).scalars().all()
        )
        if len(remaining) != 0:
            msg = f"Expected 0 remaining rows for {id_list}, but found {len(remaining)}"
            raise AssertionError(msg)
        return before
