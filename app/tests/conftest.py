# app/tests/conftest.py
from __future__ import annotations

import os
from collections.abc import AsyncIterator, Awaitable, Callable

# Must run before app.* is imported, because Settings() validates at import time.
os.environ.setdefault("ENV", "test")
os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://test:test@localhost:5432/test_db")
os.environ.setdefault("SECRET_KEY", "test-only-secret-value-at-least-32-chars")

import pytest_asyncio
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool

import pytest
from app.api.exception_handlers import register_exception_handlers
from app.api.v1.endpoints import items
from app.config import get_settings
from app.core.security import create_access_token
from app.api.deps import get_tenant_db  # noqa: E402
from app.db.session import Base, get_session
from app.models.item import Item  # noqa: F401  registers tables on Base.metadata
from app.models.user import User

TEST_DATABASE_URL = get_settings().database_url


@pytest_asyncio.fixture
async def engine() -> AsyncIterator[AsyncEngine]:
    # NullPool keeps connections bound to the current test's event loop.
    eng = create_async_engine(TEST_DATABASE_URL, poolclass=NullPool)
    async with eng.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)  # test database only; production schema comes from Alembic
    yield eng
    await eng.dispose()


@pytest_asyncio.fixture
async def db_session(engine: AsyncEngine) -> AsyncIterator[AsyncSession]:
    # Each test runs inside one outer transaction. App code that calls commit() only releases a savepoint,
    # so the whole test is rolled back at the end and tests never see each other's rows.
    async with engine.connect() as conn:
        outer = await conn.begin()
        session = AsyncSession(bind=conn, expire_on_commit=False, join_transaction_mode="create_savepoint")
        try:
            yield session
        finally:
            await session.close()
            await outer.rollback()


@pytest_asyncio.fixture
async def make_user(db_session: AsyncSession) -> Callable[..., Awaitable[User]]:
    async def _make(email: str, *, is_active: bool = True) -> User:
        user = User(email=email, hashed_password="not-used-in-tests", is_active=is_active)
        db_session.add(user)
        await db_session.flush()
        return user

    return _make


@pytest.fixture
def auth_for() -> Callable[..., dict[str, str]]:
    def _headers(user: User, *, tenant_id: str, roles: list[str] | None = None) -> dict[str, str]:
        token = create_access_token({"sub": str(user.id), "tenant_id": tenant_id, "roles": roles or [], "scopes": []})
        return {"Authorization": f"Bearer {token}"}

    return _headers


def _build_test_app() -> FastAPI:
    # Only the router under test. Once P0 is done, tests can use app.main.create_app() instead.
    app = FastAPI()
    register_exception_handlers(app)
    app.include_router(items.router, prefix="/api/v1")
    return app


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncIterator[AsyncClient]:
    app = _build_test_app()

    async def _override_session() -> AsyncIterator[AsyncSession]:
        yield db_session

    app.dependency_overrides[get_session] = _override_session
    app.dependency_overrides[get_tenant_db] = _override_session  # endpoints resolve SessionDep through this
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
