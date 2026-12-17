from __future__ import annotations

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from pydantic import BaseModel
from sqlalchemy.exc import OperationalError

from app.api.exception_handlers import PROBLEM_MEDIA_TYPE, raise_hook_error, register_exception_handlers
from app.core.exceptions import HookExecutionError, TenantContextError


class _ItemCreate(BaseModel):
    name: str
    quantity: int


def _build_test_app() -> FastAPI:
    app = FastAPI()
    register_exception_handlers(app)

    @app.middleware("http")
    async def attach_request_id(request, call_next):  # type: ignore[no-untyped-def]
        incoming = request.headers.get("X-Request-Id")
        if incoming:
            request.state.request_id = incoming
        return await call_next(request)

    @app.get("/tenant-err")
    async def tenant_err() -> None:
        raise TenantContextError("Missing or invalid X-Tenant-Id header")

    @app.get("/hook-fail-closed")
    async def hook_fail_closed() -> None:
        try:
            raise RuntimeError("sensitive internal hook crash")
        except RuntimeError as exc:
            raise_hook_error(exc, event="security-alert", hook_name="security-alert")

    @app.get("/http-err")
    async def http_err() -> None:
        raise HTTPException(status_code=403, detail="Forbidden resource")

    @app.post("/items")
    async def create_item(body: _ItemCreate) -> dict[str, object]:
        return body.model_dump()

    @app.get("/db-err")
    async def db_err() -> None:
        raise OperationalError(
            statement="SELECT * FROM secret_tenants WHERE api_key = 'leaked'",
            params={},
            orig=RuntimeError("connection refused on 10.0.0.9:5432"),
        )

    @app.get("/unhandled-err")
    async def unhandled_err() -> None:
        raise RuntimeError("secret stack detail /var/lib/app/key.pem")

    return app


def test_app_error_maps_to_problem_json_with_request_id() -> None:
    app = _build_test_app()
    with TestClient(app, raise_server_exceptions=False) as client:
        res = client.get("/tenant-err", headers={"X-Request-Id": "req-101"})

    assert res.status_code == 400
    assert res.headers["content-type"].startswith(PROBLEM_MEDIA_TYPE)
    assert res.headers.get("X-Request-Id") == "req-101"

    data = res.json()
    assert data["status"] == 400
    assert data["title"] == "Invalid Tenant Context"
    assert data["detail"] == "Missing or invalid X-Tenant-Id header"
    assert data["code"] == "TenantContextError"
    assert data["instance"] == "/tenant-err"
    assert data["request_id"] == "req-101"


def test_hook_execution_error_returns_502_with_hook_metadata() -> None:
    app = _build_test_app()
    with TestClient(app, raise_server_exceptions=False) as client:
        res = client.get("/hook-fail-closed", headers={"X-Request-Id": "req-202"})

    assert res.status_code == 502
    assert res.headers["content-type"].startswith(PROBLEM_MEDIA_TYPE)

    data = res.json()
    assert data["status"] == 502
    assert data["code"] == "HookExecutionError"
    assert "security-alert" in data["detail"]
    assert data["request_id"] == "req-202"
    assert "sensitive internal hook crash" not in data["detail"]


def test_validation_error_returns_422_with_errors_list() -> None:
    app = _build_test_app()
    with TestClient(app, raise_server_exceptions=False) as client:
        res = client.post("/items", json={"name": "Widget", "quantity": "not-an-int"})

    assert res.status_code == 422
    assert res.headers["content-type"].startswith(PROBLEM_MEDIA_TYPE)

    data = res.json()
    assert data["status"] == 422
    assert data["code"] == "VALIDATION_ERROR"
    assert isinstance(data["errors"], list)
    assert len(data["errors"]) >= 1


def test_http_exception_preserves_status_and_detail() -> None:
    app = _build_test_app()
    with TestClient(app, raise_server_exceptions=False) as client:
        res = client.get("/http-err")

    assert res.status_code == 403
    data = res.json()
    assert data["status"] == 403
    assert data["detail"] == "Forbidden resource"
    assert data["code"] == "HTTP_403"


def test_database_and_unhandled_errors_do_not_leak_internal_details() -> None:
    app = _build_test_app()
    with TestClient(app, raise_server_exceptions=False) as client:
        db_res = client.get("/db-err")
        unhandled_res = client.get("/unhandled-err")

    assert db_res.status_code == 503
    db_body = db_res.json()
    assert db_body["code"] == "DATABASE_ERROR"
    assert "secret_tenants" not in db_body["detail"]
    assert "10.0.0.9" not in db_body["detail"]

    assert unhandled_res.status_code == 500
    unhandled_body = unhandled_res.json()
    assert unhandled_body["code"] == "INTERNAL_SERVER_ERROR"
    assert "key.pem" not in unhandled_body["detail"]
    assert "/var/lib/app" not in unhandled_body["detail"]


def test_raise_hook_error_preserves_existing_app_error() -> None:
    original = TenantContextError("Bad tenant")
    with pytest.raises(TenantContextError) as exc_info:
        raise_hook_error(original, event="task-created", hook_name="task-created")

    assert exc_info.value is original


def test_raise_hook_error_wraps_generic_exception_into_hook_execution_error() -> None:
    root = RuntimeError("downstream timeout")
    with pytest.raises(HookExecutionError) as exc_info:
        raise_hook_error(root, event="security-alert", hook_name="security-alert")

    assert exc_info.value.event == "security-alert"
    assert exc_info.value.hook_name == "security-alert"
    assert exc_info.value.__cause__ is root
