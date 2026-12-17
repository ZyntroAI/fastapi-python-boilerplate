from __future__ import annotations

from typing import Any
from uuid import uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from app.api.exception_handlers import register_exception_handlers
from app.api.routes import router as api_router
from app.config import get_settings
from app.hooks.base import BaseHook
from app.hooks.events import HookEvent
from app.lifespan import lifespan


class _AuditRecordingHook(BaseHook):
    name = "audit-recording-hook"
    fail_open = True

    def __init__(self, records: list[dict[str, Any]]) -> None:
        self._records = records

    async def execute(self, payload: dict[str, Any]) -> None:
        self._records.append(
            {
                "tenant_id": payload.get("tenant_id"),
                "event_type": payload.get("event_type"),
                "severity": payload.get("severity"),
                "notify": payload.get("notify"),
            }
        )


def _build_app(monkeypatch: pytest.MonkeyPatch) -> FastAPI:
    monkeypatch.setenv("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
    get_settings.cache_clear()

    app = FastAPI(lifespan=lifespan)
    register_exception_handlers(app)
    app.include_router(api_router)
    return app


def test_auth_session_emits_low_severity_security_event(monkeypatch: pytest.MonkeyPatch) -> None:
    app = _build_app(monkeypatch)
    seen: list[dict[str, Any]] = []
    tenant_id = str(uuid4())

    try:
        with TestClient(app, raise_server_exceptions=False) as client:
            app.state.hook_registry.clear(HookEvent.SECURITY_ALERT)
            app.state.hook_registry.register(HookEvent.SECURITY_ALERT, _AuditRecordingHook(seen))

            res = client.post(
                "/api/v1/auth/session",
                headers={"X-Tenant-Id": tenant_id},
            )
            assert res.status_code == 200
            assert res.json() == {"status": "ok", "tenant_id": tenant_id}
            assert seen == [
                {
                    "tenant_id": tenant_id,
                    "event_type": "auth.session_created",
                    "severity": "low",
                    "notify": False,
                }
            ]
    finally:
        get_settings.cache_clear()


def test_streaming_events_returns_sse_stream(monkeypatch: pytest.MonkeyPatch) -> None:
    app = _build_app(monkeypatch)
    tenant_id = str(uuid4())

    try:
        with TestClient(app, raise_server_exceptions=False) as client:
            with client.stream(
                "GET",
                "/api/v1/stream/events",
                headers={"X-Tenant-Id": tenant_id},
            ) as res:
                assert res.status_code == 200
                assert res.headers["content-type"].startswith("text/event-stream")
                chunks = list(res.iter_text())
                body = "".join(chunks)
                assert "event: status" in body
                assert tenant_id in body
    finally:
        get_settings.cache_clear()


def test_websocket_rejects_invalid_tenant_id(monkeypatch: pytest.MonkeyPatch) -> None:
    app = _build_app(monkeypatch)

    try:
        with TestClient(app, raise_server_exceptions=False) as client:
            with pytest.raises(WebSocketDisconnect) as exc_info:
                with client.websocket_connect("/api/v1/ws/events?tenant_id=invalid-uuid"):
                    pass
            assert exc_info.value.code == 1008
    finally:
        get_settings.cache_clear()


def test_websocket_accepts_valid_tenant_and_echoes(monkeypatch: pytest.MonkeyPatch) -> None:
    app = _build_app(monkeypatch)
    tenant_id = str(uuid4())

    try:
        with TestClient(app, raise_server_exceptions=False) as client:
            with client.websocket_connect(f"/api/v1/ws/events?tenant_id={tenant_id}") as ws:
                ws.send_text("hello-tenant")
                msg = ws.receive_json()
                assert msg == {
                    "tenant_id": tenant_id,
                    "echo": "hello-tenant",
                }
    finally:
        get_settings.cache_clear()
