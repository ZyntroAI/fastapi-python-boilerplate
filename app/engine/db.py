from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker


@asynccontextmanager
async def tenant_session(
    session_factory: async_sessionmaker[AsyncSession],
    tenant_id: str,
) -> AsyncIterator[AsyncSession]:
    if not tenant_id:
        raise ValueError("tenant_id is required for RLS-protected sessions")

    async with session_factory() as session:
        async with session.begin():
            # SET LOCAL scopes the setting strictly to the current transaction
            await session.execute(
                text("SELECT set_config('app.current_tenant_id', :tenant_id, true)"),
                {"tenant_id": tenant_id},
            )
            yield session
