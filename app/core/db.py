from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from uuid import UUID

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy import event, text
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import Session, SessionTransaction

from app.core.config import Settings, get_settings

_TENANT_ID_KEY = "rls_tenant_id"
_RLS_PARAM_KEY = "rls_tenant_param"
_STATEMENT_TIMEOUT_KEY = "rls_statement_timeout_ms"


def _on_after_begin(
    session: Session,
    transaction: SessionTransaction,
    connection: Connection,
) -> None:
    """Apply transaction-local RLS and timeout settings whenever a transaction starts."""
    tenant_id = session.info.get(_TENANT_ID_KEY)
    if tenant_id is not None:
        param_name = session.info.get(_RLS_PARAM_KEY, "app.current_tenant_id")
        connection.execute(
            text("SELECT set_config(:param_name, :tenant_id, true)"),
            {"param_name": param_name, "tenant_id": str(tenant_id)},
        )

    timeout_ms = session.info.get(_STATEMENT_TIMEOUT_KEY)
    if timeout_ms is not None:
        connection.execute(
            text("SELECT set_config('statement_timeout', :timeout_ms, true)"),
            {"timeout_ms": str(int(timeout_ms))},
        )


event.listen(Session, "after_begin", _on_after_begin)


def create_db_engine(settings: Settings | None = None) -> AsyncEngine:
    cfg = settings or get_settings()
    return create_async_engine(
        cfg.DATABASE_URL,
        pool_size=cfg.DB_POOL_SIZE,
        max_overflow=cfg.DB_MAX_OVERFLOW,
        pool_timeout=cfg.DB_POOL_TIMEOUT,
        pool_recycle=cfg.DB_POOL_RECYCLE,
        pool_pre_ping=True,
        echo=cfg.DEBUG,
    )


def create_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )


def _validate_tenant_id(tenant_id: str | UUID) -> UUID:
    if not tenant_id:
        raise ValueError("tenant_id is required for RLS-protected sessions")
    if isinstance(tenant_id, UUID):
        return tenant_id
    try:
        return UUID(tenant_id)
    except ValueError as exc:
        raise ValueError(f"Invalid tenant_id format (expected UUID): {tenant_id!r}") from exc


@asynccontextmanager
async def tenant_session(
    session_factory: async_sessionmaker[AsyncSession],
    tenant_id: str | UUID,
    *,
    settings: Settings | None = None,
) -> AsyncIterator[AsyncSession]:
    """Yield an AsyncSession scoped to a single tenant via PostgreSQL RLS."""
    validated_tenant_id = _validate_tenant_id(tenant_id)
    cfg = settings or get_settings()

    async with session_factory() as session:
        # Populate session.info before any statement triggers autobegin
        session.info[_TENANT_ID_KEY] = str(validated_tenant_id)
        session.info[_RLS_PARAM_KEY] = cfg.DB_RLS_TENANT_PARAM
        session.info[_STATEMENT_TIMEOUT_KEY] = cfg.DB_STATEMENT_TIMEOUT_MS

        async with session.begin():
            yield session


async def get_db(request: Request) -> AsyncIterator[AsyncSession]:
    """FastAPI dependency for standard (non-tenant-scoped) async sessions."""
    session_factory: async_sessionmaker[AsyncSession] = request.app.state.session_factory
    async with session_factory() as session:
        yield session


async def get_tenant_db(
    request: Request,
    settings: Settings = Depends(get_settings),
) -> AsyncIterator[AsyncSession]:
    """FastAPI dependency for RLS-protected sessions using verified request state."""
    tenant_id = getattr(request.state, "tenant_id", None)
    if not tenant_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing verified tenant context",
        )

    session_factory: async_sessionmaker[AsyncSession] = request.app.state.session_factory
    async with tenant_session(session_factory, tenant_id, settings=settings) as session:
        yield session


async def close_db(engine: AsyncEngine) -> None:
    """Dispose pooled connections cleanly on application shutdown."""
    await engine.dispose()
