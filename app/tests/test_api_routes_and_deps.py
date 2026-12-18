from __future__ import annotations

from typing import Any
from uuid import uuid4

import pytest
from fastapi import APIRouter, Depends, FastAPI, Request
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import (
    get_current_tenant_id,
    get_hook_registry,
    get_request_tenant_db,
    get_slack_integration,
    get_webhook_integration,
)
from app.api.exception_handlers import register_exception_handlers
from app.api.routes import router as api_router
from app.config import get_settings
from app.hooks.base import BaseHook
from app.hooks.events import HookEvent
from app.hooks.registry import HookRegistry
from app.lifespan import lifespan


class _ApiRecordingHook(BaseHook):
    name = "api-recording-hook"
    fail_open = True

    def __init__(self, events_seen: list[dict[str, Any]]) -> None:
        self._events_seen = events_seen

    async def execute(self, payload: dict[str, Any]) -> None:
        self._events_seen.append(
            {
                "tenant_id": payload.get("tenant_id"),
                "action": payload.get("action"),
            }
        )


def _create_test_app(events_seen: list[dict[str, Any]]) -> FastAPI:
    app = FastAPI(lifespan=lifespan)
    register_exception_handlers(app)
    app.include_router(api_router)

    demo_router = APIRouter(prefix="/api/v1/demo", tags=["demo"])

    @demo_router.post("/ping")
    async def ping_with_tenant(
        request: Request,
        tenant_id=Depends(get_current_tenant_id),
        db: AsyncSession = Depends(get_request_tenant_db),
        hook_registry: HookRegistry = Depends(get_hook_registry),
    ) -> dict[str, Any]:
        assert db is not None
        await hook_registry.emit(
            HookEvent.TASK_CREATED,
            {
                "tenant_id": str(tenant_id),
                "action": "ping",
                "session_factory": request.app.state.session_factory,
            },
        )
        return {
            "tenant_id": str(tenant_id),
            "has_slack": get_slack_integration(request) is not None,
            "has_webhook": get_webhook_integration(request) is not None,
        }

    app.include_router(demo_router)
    return app


def test_health_endpoint_with_lifespan(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
    get_settings.cache_clear()

    seen: list[dict[str, Any]] = []
    app = _create_test_app(seen)

    try:
        with TestClient(app) as client:
            res = client.get("/api/v1/health")
            assert res.status_code == 200
            body = res.json()
            assert body["status"] == "ok"
            assert body["has_engine"] is True
            assert body["has_hook_registry"] is True
            assert "slack" in body["integrations"]
            assert "webhook" in body["integrations"]
    finally:
        get_settings.cache_clear()


def test_tenant_dependency_and_hook_dispatch_in_route(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
    get_settings.cache_clear()

    seen: list[dict[str, Any]] = []
    app = _create_test_app(seen)
    tenant_uuid = str(uuid4())

    try:
        with TestClient(app, raise_server_exceptions=False) as client:
            app.state.hook_registry.clear(HookEvent.TASK_CREATED)
            app.state.hook_registry.register(HookEvent.TASK_CREATED, _ApiRecordingHook(seen))

            res = client.post(
                "/api/v1/demo/ping",
                headers={"X-Tenant-Id": tenant_uuid},
            )
            assert res.status_code == 200
            assert res.json() == {
                "tenant_id": tenant_uuid,
                "has_slack": True,
                "has_webhook": True,
            }
            assert seen == [{"tenant_id": tenant_uuid, "action": "ping"}]
    finally:
        get_settings.cache_clear()


def test_missing_or_invalid_tenant_header_returns_422_or_400(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
    get_settings.cache_clear()

    seen: list[dict[str, Any]] = []
    app = _create_test_app(seen)

    try:
        with TestClient(app, raise_server_exceptions=False) as client:
            missing_res = client.post("/api/v1/demo/ping")
            assert missing_res.status_code == 422

            invalid_res = client.post(
                "/api/v1/demo/ping",
                headers={"X-Tenant-Id": "not-a-valid-uuid"},
            )
            assert invalid_res.status_code == 422
    finally:
        get_settings.cache_clear()
