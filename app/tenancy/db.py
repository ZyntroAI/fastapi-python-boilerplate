# app/tenancy/db.py
"""
Transaction-local tenant context — prevents connection pool leakage.
SET LOCAL = applies only for current transaction, not session-wide.
"""
from __future__ import annotations
from contextlib import asynccontextmanager
from typing import AsyncIterator
from uuid import UUID
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

@asynccontextmanager
async def tenant_session(
    session_factory: async_sessionmaker[AsyncSession],
    tenant_id: UUID,
) -> AsyncIterator[AsyncSession]:
    """
    Yield a session with RLS context set for THIS TRANSACTION ONLY.
    The `true` argument to set_config ensures the setting is cleared
    when the transaction ends, even if the connection returns to the pool.
    """
    async with session_factory() as session:
        async with session.begin():
            await session.execute(
                text(
                    "SELECT set_config("
                    "'app.tenant_id', :tenant_id, true)"
                ),
                {"tenant_id": str(tenant_id)},
            )
            yield session
