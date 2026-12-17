from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.db.session import tenant_session


class BaseHook(ABC):
    """Base contract for asynchronous domain and cross-cutting hooks."""

    name: str = "base-hook"
    fail_open: bool = True

    @abstractmethod
    async def execute(self, payload: dict[str, Any]) -> None:
        """Execute hook logic for the given event payload."""

    @asynccontextmanager
    async def tenant_db(
        self,
        payload: dict[str, Any],
        *,
        default_session_factory: async_sessionmaker[AsyncSession] | None = None,
    ) -> AsyncIterator[AsyncSession]:
        """Open a tenant-scoped RLS session when session_factory and tenant_id are provided."""
        tenant_id: str | UUID | None = payload.get("tenant_id")
        session_factory: async_sessionmaker[AsyncSession] | None = (
            payload.get("session_factory") or default_session_factory
        )

        if not tenant_id:
            raise ValueError(f"Hook '{self.name}' requires 'tenant_id' in payload for RLS session")
        if session_factory is None:
            raise ValueError(
                f"Hook '{self.name}' requires 'session_factory' in payload or default_session_factory"
            )

        async with tenant_session(session_factory, tenant_id) as session:
            yield session
