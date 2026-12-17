from __future__ import annotations

from typing import Any
from uuid import uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.config import Settings
from app.db.session import _validate_tenant_id, build_engine, build_sessionmaker
from app.hooks.base import BaseHook
from app.hooks.events import HookEvent
from app.hooks.registry import HookRegistry
from app.lifespan import lifespan


class _RecordingHook(BaseHook):
    def __init__(self, name: str, log: list[str], *, fail_open: bool = True, should_fail: bool = False) -> None:
        self.name = name
        self.fail_open = fail_open
        self._log = log
        self._should_fail = should_fail

    async def execute(self, payload: dict[str, Any]) -> None:
        self._log.append(self.name)
        if self._should_fail:
            raise RuntimeError(f"boom in {self.name}")


@pytest.mark.asyncio
async def test_registry_priority_and_fail_open() -> None:
    reg = HookRegistry()
    execution_order: list[str] = []

    reg.register(
        HookEvent.TASK_CREATED,
        _RecordingHook("second", execution_order, fail_open=True, should_fail=False),
        priority=20,
    )
    reg.register(
        HookEvent.TASK_CREATED,
        _RecordingHook("first-failing-open", execution_order, fail_open=True, should_fail=True),
        priority=10,
    )

    await reg.emit(HookEvent.TASK_CREATED, {"id": "task-1", "title": "Init"})

    assert execution_order == ["first-failing-open", "second"]


@pytest.mark.asyncio
async def test_registry_fail_closed_aborts_subsequent_hooks() -> None:
    reg = HookRegistry()
    execution_order: list[str] = []

    reg.register(
        HookEvent.SECURITY_ALERT,
        _RecordingHook("guard", execution_order, fail_open=False, should_fail=True),
        priority=10,
    )
    reg.register(
        HookEvent.SECURITY_ALERT,
        _RecordingHook("downstream", execution_order, fail_open=True, should_fail=False),
        priority=20,
    )

    with pytest.raises(RuntimeError, match="boom in guard"):
        await reg.emit(HookEvent.SECURITY_ALERT, {"severity": "critical"})

    assert execution_order == ["guard"]


def test_validate_tenant_id_accepts_uuid_and_rejects_invalid() -> None:
    raw_uuid = str(uuid4())
    parsed = _validate_tenant_id(raw_uuid)
    assert str(parsed) == raw_uuid

    with pytest.raises(ValueError, match="tenant_id is required"):
        _validate_tenant_id("")

    with pytest.raises(ValueError, match="Invalid tenant_id format"):
        _validate_tenant_id("not-a-uuid")


@pytest.mark.asyncio
async def test_sqlite_engine_and_sessionmaker_lifecycle() -> None:
    cfg = Settings(database_url="sqlite+aiosqlite:///:memory:", debug=False)
    engine = build_engine(cfg)
    session_factory = build_sessionmaker(engine)

    async with session_factory() as session:
        assert session.bind is engine

    await engine.dispose()


def test_app_lifespan_populates_state(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
    from app.config import get_settings

    get_settings.cache_clear()

    app = FastAPI(lifespan=lifespan)

    @app.get("/health")
    async def health() -> dict[str, bool]:
        return {
            "has_engine": hasattr(app.state, "engine"),
            "has_session_factory": hasattr(app.state, "session_factory"),
            "has_hook_registry": hasattr(app.state, "hook_registry"),
        }

    with TestClient(app) as client:
        res = client.get("/health")
        assert res.status_code == 200
        assert res.json() == {
            "has_engine": True,
            "has_session_factory": True,
            "has_hook_registry": True,
        }

    get_settings.cache_clear()
