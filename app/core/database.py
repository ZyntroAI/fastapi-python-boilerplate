"""Deprecated shim: use app.db.session directly."""
from app.db.session import (
    Base,
    _to_async_url,
    _validate_tenant_id,
    build_engine,
    build_sessionmaker,
    get_db,
    get_session,
    get_tenant_db,
    tenant_session,
)

__all__ = [
    "Base",
    "_to_async_url",
    "_validate_tenant_id",
    "build_engine",
    "build_sessionmaker",
    "get_db",
    "get_session",
    "get_tenant_db",
    "tenant_session",
]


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
    """Shared declarative base for ORM models."""


def _on_after_begin(
    session: Session,
    transaction: SessionTransaction,
    connection: Connection,
) -> None:
    """Apply transaction-local RLS and statement timeout on every transaction start."""
    tenant_id = session.info.get(_TENANT_ID_KEY)
    if tenant_id is not None:
        rls_param = session.info.get(_RLS_PARAM_KEY, "app.current_tenant_id")
        connection.execute(
            text("SELECT set_config(:param_name, :tenant_id, true)"),
            {"param_name": rls_param, "tenant_id": str(tenant_id)},
        )

    timeout_ms = session.info.get(_STATEMENT_TIMEOUT_KEY)
    if timeout_ms is not None:
        connection.execute(
            text("SELECT set_config('statement_timeout', :timeout_ms, true)"),
            {"timeout_ms": str(int(timeout_ms))},
        )


event.listen(Session, "after_begin", _on_after_begin)


def _to_async_url(database_url: str) -> str:
    """Ensure PostgreSQL / SQLite DSNs use async drivers."""
    if database_url.startswith("postgresql+psycopg://"):
        return database_url.replace("postgresql+psycopg://", "postgresql+asyncpg://", 1)
    if database_url.startswith("postgresql://"):
        return database_url.replace("postgresql://", "postgresql+asyncpg://", 1)
    if database_url.startswith("postgres://"):
        return database_url.replace("postgres://", "postgresql+asyncpg://", 1)
    if database_url.startswith("sqlite:///"):
        return database_url.replace("sqlite:///", "sqlite+aiosqlite:///", 1)
    return database_url


def build_engine(settings: Settings | None = None) -> AsyncEngine:
    """Create the async SQLAlchemy engine using centralized settings."""
    cfg = settings or get_settings()
    url = _to_async_url(cfg.database_url)

    if url.startswith("sqlite"):
        return create_async_engine(
            url,
            pool_pre_ping=cfg.db_pool_pre_ping,
            echo=cfg.debug,
        )

    return create_async_engine(
        url,
        pool_size=cfg.db_pool_size,
        max_overflow=cfg.db_max_overflow,
        pool_timeout=cfg.db_pool_timeout,
        pool_recycle=cfg.db_pool_recycle,
        pool_pre_ping=cfg.db_pool_pre_ping,
        echo=cfg.debug,
    )


def build_sessionmaker(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    """Create async_sessionmaker with async-safe defaults."""
    return async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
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
    """Yield an AsyncSession scoped to a tenant via transaction-local PostgreSQL RLS."""
    validated_tenant_id = _validate_tenant_id(tenant_id)
    cfg = settings or get_settings()

    async with session_factory() as session:
        session.info[_TENANT_ID_KEY] = str(validated_tenant_id)
        session.info[_RLS_PARAM_KEY] = getattr(cfg, "db_rls_tenant_param", "app.current_tenant_id")
        timeout_ms = getattr(cfg, "db_statement_timeout_ms", None)
        if timeout_ms is not None:
            session.info[_STATEMENT_TIMEOUT_KEY] = timeout_ms

        async with session.begin():
            yield session


async def get_db(request: Request) -> AsyncIterator[AsyncSession]:
    """FastAPI dependency yielding one AsyncSession per request."""
    async with request.app.state.session_factory() as session:
        yield session


async def get_tenant_db(request: Request) -> AsyncIterator[AsyncSession]:
    """FastAPI dependency yielding an RLS-scoped AsyncSession from verified request state."""
    tenant_id = getattr(request.state, "tenant_id", None)
    if not tenant_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing verified tenant context",
        )

    session_factory: async_sessionmaker[AsyncSession] = request.app.state.session_factory
    async with tenant_session(session_factory, tenant_id) as session:
        yield session


get_session = get_db
