from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from uuid import UUID

from sqlalchemy import event, text
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from sqlalchemy.orm import Session, SessionTransaction

from app.config import Settings, get_settings

_ENGINE_TENANT_ID_KEY = "engine_rls_tenant_id"
_ENGINE_RLS_PARAM_KEY = "engine_rls_tenant_param"
_ENGINE_TIMEOUT_MS_KEY = "engine_statement_timeout_ms"


def _on_engine_after_begin(
    session: Session,
    transaction: SessionTransaction,
    connection: Connection,
) -> None:
    """Re-apply transaction-local RLS and statement timeout on every transaction start."""
    tenant_id = session.info.get(_ENGINE_TENANT_ID_KEY)
    if tenant_id is None:
        return

    rls_param = session.info.get(_ENGINE_RLS_PARAM_KEY, "app.current_tenant_id")
    connection.execute(
        text("SELECT set_config(:param_name, :tenant_id, true)"),
        {"param_name": rls_param, "tenant_id": str(tenant_id)},
    )

    timeout_ms = session.info.get(_ENGINE_TIMEOUT_MS_KEY)
    if timeout_ms is not None:
        connection.execute(
            text("SELECT set_config('statement_timeout', :timeout_ms, true)"),
            {"timeout_ms": str(int(timeout_ms))},
        )


event.listen(Session, "after_begin", _on_engine_after_begin)


def _normalize_tenant_id(tenant_id: str | UUID) -> str:
    if not tenant_id:
        raise ValueError("tenant_id is required for RLS-protected sessions")
    if isinstance(tenant_id, UUID):
        return str(tenant_id)
    try:
        return str(UUID(tenant_id))
    except ValueError as exc:
        raise ValueError(f"Invalid tenant_id format (expected UUID): {tenant_id!r}") from exc


@asynccontextmanager
async def tenant_session(
    session_factory: async_sessionmaker[AsyncSession],
    tenant_id: str | UUID,
    *,
    settings: Settings | None = None,
) -> AsyncIterator[AsyncSession]:
    """Yield an AsyncSession scoped to a tenant via transaction-local PostgreSQL RLS."""
    normalized_tenant_id = _normalize_tenant_id(tenant_id)
    cfg = settings or get_settings()

    async with session_factory() as session:
        session.info[_ENGINE_TENANT_ID_KEY] = normalized_tenant_id
        session.info[_ENGINE_RLS_PARAM_KEY] = getattr(
            cfg, "db_rls_tenant_param", "app.current_tenant_id"
        )
        timeout_ms = getattr(cfg, "db_statement_timeout_ms", None)
        if timeout_ms is not None:
            session.info[_ENGINE_TIMEOUT_MS_KEY] = timeout_ms

        async with session.begin():
            yield session
