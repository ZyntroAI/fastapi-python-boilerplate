from __future__ import annotations

from typing import Any
from uuid import uuid4

import pytest
from sqlalchemy import event, text
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session, SessionTransaction

from app.config import Settings
from app.db.session import (
    _RLS_PARAM_KEY,
    _STATEMENT_TIMEOUT_KEY,
    _TENANT_ID_KEY,
    build_engine,
    build_sessionmaker,
    tenant_session,
)
from app.hooks.base import BaseHook


class _TenantAwareHook(BaseHook):
    name = "tenant-aware-test-hook"

    async def execute(self, payload: dict[str, Any]) -> None:
        async with self.tenant_db(payload) as session:
            assert session.info.get(_TENANT_ID_KEY) == str(payload["tenant_id"])


@pytest.mark.asyncio
async def test_tenant_session_sets_rls_and_timeout_in_session_info() -> None:
    cfg = Settings(
        database_url="sqlite+aiosqlite:///:memory:",
        db_rls_tenant_param="app.current_tenant_id",
        db_statement_timeout_ms=5_000,
    )
    engine = build_engine(cfg)
    session_factory = build_sessionmaker(engine)
    tid = str(uuid4())

    seen_after_begin: list[tuple[str | None, str | None, int | None]] = []

    def _capture_begin(
        session: Session,
        transaction: SessionTransaction,
        connection: Connection,
    ) -> None:
        if session.info.get(_TENANT_ID_KEY):
            seen_after_begin.append(
                (
                    session.info.get(_TENANT_ID_KEY),
                    session.info.get(_RLS_PARAM_KEY),
                    session.info.get(_STATEMENT_TIMEOUT_KEY),
                )
            )

    event.listen(Session, "after_begin", _capture_begin)
    try:
        async with tenant_session(session_factory, tid, settings=cfg) as session:
            result = await session.execute(text("SELECT 1"))
            assert result.scalar_one() == 1
    finally:
        event.remove(Session, "after_begin", _capture_begin)
        await engine.dispose()

    assert seen_after_begin == [(tid, "app.current_tenant_id", 5_000)]


@pytest.mark.asyncio
async def test_base_hook_tenant_db_context_manager() -> None:
    cfg = Settings(database_url="sqlite+aiosqlite:///:memory:")
    engine = build_engine(cfg)
    session_factory = build_sessionmaker(engine)
    tid = uuid4()

    hook = _TenantAwareHook()
    await hook.execute({"tenant_id": tid, "session_factory": session_factory})

    await engine.dispose()


@pytest.mark.asyncio
async def test_base_hook_tenant_db_requires_tenant_and_factory() -> None:
    hook = _TenantAwareHook()

    with pytest.raises(ValueError, match="requires 'tenant_id'"):
        async with hook.tenant_db({}):
            pass

    with pytest.raises(ValueError, match="requires 'session_factory'"):
        async with hook.tenant_db({"tenant_id": str(uuid4())}):
            pass
