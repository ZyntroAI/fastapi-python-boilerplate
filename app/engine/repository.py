from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import and_, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.engine.models import AgentTask, OutboxEntry, OutboxStatus, TaskStatus


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class RuntimeRepository:
    """Async repository implementing lease-guarded task claims, heartbeats, and outbox batching."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def claim_next_tasks(
        self,
        *,
        worker_id: str,
        limit: int = 4,
        lease_seconds: int = 60,
        now: datetime | None = None,
    ) -> list[AgentTask]:
        """Atomically claim runnable or expired-lease tasks using SKIP LOCKED."""
        if limit < 1:
            return []

        current_time = now or _utc_now()
        lease_until = current_time + timedelta(seconds=lease_seconds)

        runnable_filter = or_(
            and_(
                AgentTask.status.in_([TaskStatus.QUEUED, TaskStatus.RETRY_SCHEDULED]),
                AgentTask.next_run_at <= current_time,
            ),
            and_(
                AgentTask.status == TaskStatus.RUNNING,
                AgentTask.lease_expires_at.is_not(None),
                AgentTask.lease_expires_at <= current_time,
            ),
        )

        candidate_ids_stmt = (
            select(AgentTask.id)
            .where(runnable_filter)
            .order_by(AgentTask.next_run_at.asc(), AgentTask.created_at.asc())
            .limit(limit)
            .with_for_update(skip_locked=True)
        )
        candidate_ids = list((await self._session.execute(candidate_ids_stmt)).scalars().all())
        if not candidate_ids:
            return []

        claim_stmt = (
            update(AgentTask)
            .where(
                and_(
                    AgentTask.id.in_(candidate_ids),
                    runnable_filter,
                )
            )
            .values(
                status=TaskStatus.RUNNING,
                lease_owner=worker_id,
                lease_expires_at=lease_until,
                attempts=AgentTask.attempts + 1,
                updated_at=current_time,
            )
            .returning(AgentTask)
        )
        claimed = list((await self._session.execute(claim_stmt)).scalars().all())
        return claimed

    async def renew_task_lease(
        self,
        *,
        task_id: UUID,
        worker_id: str,
        lease_seconds: int = 60,
        now: datetime | None = None,
    ) -> bool:
        """Renew an active lease only if this worker still owns it and it has not expired."""
        current_time = now or _utc_now()
        new_lease_expires_at = current_time + timedelta(seconds=lease_seconds)

        stmt = (
            update(AgentTask)
            .where(
                and_(
                    AgentTask.id == task_id,
                    AgentTask.status == TaskStatus.RUNNING,
                    AgentTask.lease_owner == worker_id,
                    AgentTask.lease_expires_at.is_not(None),
                    AgentTask.lease_expires_at > current_time,
                )
            )
            .values(
                lease_expires_at=new_lease_expires_at,
                updated_at=current_time,
            )
            .returning(AgentTask.id)
        )
        renewed_id = (await self._session.execute(stmt)).scalar_one_or_none()
        return renewed_id is not None

    async def complete_task_if_leased(
        self,
        *,
        task_id: UUID,
        worker_id: str,
        result_payload: dict[str, object] | None = None,
        now: datetime | None = None,
    ) -> bool:
        """Finalize a task only if worker_id still holds an unexpired lease."""
        current_time = now or _utc_now()

        stmt = (
            update(AgentTask)
            .where(
                and_(
                    AgentTask.id == task_id,
                    AgentTask.status == TaskStatus.RUNNING,
                    AgentTask.lease_owner == worker_id,
                    AgentTask.lease_expires_at.is_not(None),
                    AgentTask.lease_expires_at > current_time,
                )
            )
            .values(
                status=TaskStatus.COMPLETED,
                result_payload=result_payload,
                lease_owner=None,
                lease_expires_at=None,
                last_error=None,
                updated_at=current_time,
            )
            .returning(AgentTask.id)
        )
        completed_id = (await self._session.execute(stmt)).scalar_one_or_none()
        return completed_id is not None

    async def claim_outbox_batch(
        self,
        *,
        batch_size: int = 20,
        now: datetime | None = None,
    ) -> list[OutboxEntry]:
        """Claim a batch of due outbox entries using SKIP LOCKED."""
        if batch_size < 1:
            return []

        current_time = now or _utc_now()

        outbox_filter = and_(
            OutboxEntry.status.in_([OutboxStatus.PENDING, OutboxStatus.FAILED]),
            OutboxEntry.available_at <= current_time,
            OutboxEntry.attempts < OutboxEntry.max_attempts,
        )

        stmt = (
            select(OutboxEntry)
            .where(outbox_filter)
            .order_by(OutboxEntry.available_at.asc(), OutboxEntry.created_at.asc())
            .limit(batch_size)
            .with_for_update(skip_locked=True)
        )
        entries = list((await self._session.execute(stmt)).scalars().all())
        for entry in entries:
            entry.attempts += 1
        return entries
