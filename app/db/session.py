from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from uuid import UUID

from fastapi import HTTPException, Request, status
from sqlalchemy import event, text
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase, Session, SessionTransaction

from app.config import Settings, get_settings

_TENANT_ID_KEY = "rls_tenant_id"
_RLS_PARAM_KEY = "rls_tenant_param"
_STATEMENT_TIMEOUT_KEY = "rls_statement_timeout_ms"


class Base(DeclarativeBase):
    """Shared declarative base. Models import this."""


def _on_after_begin(
    session: Session,
    transaction: SessionTransaction,
    connection: Connection,
) -> None:
    """Apply transaction-local RLS and statement timeout in a single round trip."""
    if connection.dialect.name != "postgresql":
        return

    tenant_id = session.info.get(_TENANT_ID_KEY)
    timeout_ms = session.info.get(_STATEMENT_TIMEOUT_KEY)

    if tenant_id is not None and timeout_ms is not None:
        rls_param = session.info.get(_RLS_PARAM_KEY, "app.current_tenant_id")
        connection.execute(
            text(
                "SELECT set_config(:param_name, :tenant_id, true), "
                "set_config('statement_timeout', :timeout_ms, true)"
            ),
            {
                "param_name": rls_param,
                "tenant_id": str(tenant_id),
                "timeout_ms": str(int(timeout_ms)),
            },
        )
    elif tenant_id is not None:
        rls_param = session.info.get(_RLS_PARAM_KEY, "app.current_tenant_id")
        connection.execute(
            text("SELECT set_config(:param_name, :tenant_id, true)"),
            {"param_name": rls_param, "tenant_id": str(tenant_id)},
        )
    elif timeout_ms is not None:
        connection.execute(
            text("SELECT set_config('statement_timeout', :timeout_ms, true)"),
            {"timeout_ms": str(int(timeout_ms))},
        )


event.listen(Session, "after_begin", _on_after_begin)


def _to_async_url(database_url: str) -> str:
    """Map sync DSNs to async drivers."""
    if database_url.startswith("postgresql+psycopg://"):
        return database_url.replace("postgresql+psycopg://", "postgresql+asyncpg://", 1)
    if database_url.startswith("postgresql://"):
        return database_url.replace("postgresql://", "postgresql+asyncpg://", 1)
    if database_url.startswith("postgres://"):
        return database_url.replace("postgres://", "postgresql+asyncpg://", 1)
    if database_url.startswith("sqlite:///"):
        return database_url.replace("sqlite:///", "sqlite+aiosqlite:///", 1)
    return database_url


def build_engine(settings: Settings) -> AsyncEngine:
    """The only place the engine is created. Pool sizes come from settings, not literals."""
    url = _to_async_url(settings.database_url)
    if url.startswith("sqlite"):
        return create_async_engine(
            url,
            pool_pre_ping=settings.db_pool_pre_ping,
            echo=settings.debug,
        )
    return create_async_engine(
        url,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        pool_timeout=settings.db_pool_timeout,
        pool_recycle=settings.db_pool_recycle,
        pool_pre_ping=settings.db_pool_pre_ping,
        echo=settings.debug,
    )


def build_sessionmaker(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    # autoflush=False: queries don't flush pending objects. Flush explicitly or commit.
    # expire_on_commit=False: avoid lazy-load errors after commit in async contexts.
    return async_sessionmaker(engine, expire_on_commit=False, autoflush=False)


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
    """Yield an AsyncSession scoped to a tenant via transaction-local PostgreSQL RLS."""
    validated_tenant_id = _validate_tenant_id(tenant_id)
    cfg = settings or get_settings()

    async with session_factory() as session:
        session.info[_TENANT_ID_KEY] = str(validated_tenant_id)
        session.info[_RLS_PARAM_KEY] = cfg.db_rls_tenant_param
        if cfg.db_statement_timeout_ms is not None:
            session.info[_STATEMENT_TIMEOUT_KEY] = cfg.db_statement_timeout_ms

        async with session.begin():
            yield session


async def get_db(request: Request) -> AsyncIterator[AsyncSession]:
    """One session per request. The context manager closes it even when the route raises."""
    async with request.app.state.session_factory() as session:
        yield session


async def get_tenant_db(request: Request) -> AsyncIterator[AsyncSession]:
    """FastAPI dependency for RLS-protected sessions using verified request state."""
    tenant_id = getattr(request.state, "tenant_id", None)
    if not tenant_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing verified tenant context",
        )

    session_factory: async_sessionmaker[AsyncSession] = request.app.state.session_factory
    async with tenant_session(session_factory, tenant_id) as session:
        yield session


# Backward-compatible name. Assignment, not delegation, so cleanup runs on error paths too.
get_session = get_db
