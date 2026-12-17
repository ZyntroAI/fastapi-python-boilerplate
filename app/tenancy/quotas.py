# app/tenancy/quotas.py
"""
Atomic concurrency slot management — serialize per-tenant allocation.
Never exceed quota, never leak slots across tenants.
"""
from __future__ import annotations
from contextlib import asynccontextmanager
from datetime import datetime, timezone, timedelta
from uuid import UUID
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

@asynccontextmanager
async def execution_slot(
    session_factory: async_sessionmaker[AsyncSession],
    tenant_id: UUID,
    task_id: UUID,
    lease_duration: timedelta = timedelta(seconds=60),
) -> AsyncIterator[UUID | None]:
    """
    Acquire a concurrency slot for the tenant.
    Yields the lease token if acquired; None if quota exceeded.
    Automatically releases when the context exits.
    """
    lease_token = UUID()
    async with session_factory() as session:
        async with session.begin():
            # Clean up expired slots FIRST
            await session.execute(
                text("""
                    DELETE FROM tenant_execution_slots
                    WHERE tenant_id = :tenant_id AND expires_at <= NOW()
                """),
                {"tenant_id": str(tenant_id)},
            )

            # Get quota with row lock — serializes allocation per tenant
            result = await session.execute(
                text("""
                    SELECT max_concurrent_tasks
                    FROM tenant_quotas
                    WHERE tenant_id = :tenant_id
                    FOR UPDATE
                """),
                {"tenant_id": str(tenant_id)},
            )
            row = result.fetchone()
            if not row:
                yield None
                return
            max_slots = row[0]

            # Count active slots
            result = await session.execute(
                text("""
                    SELECT COUNT(*) FROM tenant_execution_slots
                    WHERE tenant_id = :tenant_id
                """),
                {"tenant_id": str(tenant_id)},
            )
            active = result.scalar_one()

            if active >= max_slots:
                yield None
                return

            # Acquire slot
            expires_at = datetime.now(timezone.utc) + lease_duration
            await session.execute(
                text("""
                    INSERT INTO tenant_execution_slots
                    (tenant_id, task_id, lease_token, expires_at)
                    VALUES (:tenant_id, :task_id, :lease_token, :expires_at)
                """),
                {
                    "tenant_id": str(tenant_id),
                    "task_id": str(task_id),
                    "lease_token": str(lease_token),
                    "expires_at": expires_at,
                },
            )

        try:
            yield lease_token
        finally:
            # Release slot on completion
            async with session_factory() as session:
                async with session.begin():
                    await session.execute(
                        text("""
                            DELETE FROM tenant_execution_slots
                            WHERE tenant_id = :tenant_id
                              AND task_id = :task_id
                              AND lease_token = :lease_token
                        """),
                        {
                            "tenant_id": str(tenant_id),
                            "task_id": str(task_id),
                            "lease_token": str(lease_token),
                        },
                    )
