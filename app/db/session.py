# app/db/session.py
from __future__ import annotations

from collections.abc import AsyncIterator

from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import AppSettings


class Base(DeclarativeBase):
    """Shared declarative base. Models import this."""


def _to_async_url(database_url: str) -> str:
    """Map sync DSNs to asyncpg. Requires asyncpg in requirements.txt; drop this if you use psycopg 3."""
    if database_url.startswith("postgresql+psycopg://"):
        return database_url.replace("postgresql+psycopg://", "postgresql+asyncpg://", 1)
    if database_url.startswith("postgresql://"):
        return database_url.replace("postgresql://", "postgresql+asyncpg://", 1)
    return database_url


def build_engine(settings: AppSettings) -> AsyncEngine:
    """The only place the engine is created. Pool sizes come from settings, not literals."""
    url = _to_async_url(settings.database_url)
    if url.startswith("sqlite"):
        return create_async_engine(url, pool_pre_ping=True)
    return create_async_engine(
        url,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        pool_timeout=settings.db_pool_timeout,
        pool_recycle=settings.db_pool_recycle,
        pool_pre_ping=settings.db_pool_pre_ping,
    )


def build_sessionmaker(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    # autoflush=False: queries don't flush pending objects. Flush explicitly or commit.
    return async_sessionmaker(engine, expire_on_commit=False, autoflush=False)


async def get_db(request: Request) -> AsyncIterator[AsyncSession]:
    """One session per request. The context manager closes it even when the route raises."""
    async with request.app.state.session_factory() as session:
        yield session


# Backward-compatible name. Assignment, not delegation, so cleanup runs on error paths too.
get_session = get_db
