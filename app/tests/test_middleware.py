"""Tests for the middleware package (next step #3).

Run: pytest -q
Install: pip install pytest httpx
The base app/middleware modules are imported; adjust import paths if you keep
the extensions alongside them in app/.
"""

import hashlib
import hmac
import time

from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

# Base package imports (paths shown for a layout where app/ is importable):
from app.middleware.error_handler import register_exception_handlers
from app.middleware.hook_middleware import HookSignatureMiddleware
from app.middleware.rate_limit import RateLimitMiddleware
from app.middleware.request_context import RequestContextMiddleware


class Item(BaseModel):
    name: str


def build_app(per_minute: int = 10) -> FastAPI:
    app = FastAPI()
    register_exception_handlers(app)
    app.add_middleware(RequestContextMiddleware)
    app.add_middleware(RateLimitMiddleware, per_minute=per_minute)
    app.add_middleware(HookSignatureMiddleware)

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    @app.post("/items")
    async def create_item(item: Item):
        return {"created": item.name}

    @app.post("/hooks/order.created")
    async def hook():
        return {"ok": True}

    return app


def test_request_id_is_generated_and_echoed() -> None:
    client = TestClient(build_app())
    response = client.get("/health")
    assert response.status_code == 200
    assert response.headers["X-Request-ID"]


def test_inbound_request_id_is_propagated() -> None:
    client = TestClient(build_app())
    response = client.get("/health", headers={"X-Request-ID": "trace-123"})
    assert response.headers["X-Request-ID"] == "trace-123"


def test_validation_error_uses_envelope() -> None:
    client = TestClient(build_app())
    response = client.post("/items", json={})
    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "validation_error"
    assert isinstance(body["error"]["details"], list)
    assert body["error"]["request_id"]


def test_rate_limit_returns_429() -> None:
    client = TestClient(build_app(per_minute=2))
    for _ in range(2):
        assert client.get("/health").status_code == 200
    blocked = client.get("/health")
    assert blocked.status_code == 429
    assert "Retry-After" in blocked.headers


def _sign(secret: str, timestamp: str, body: bytes) -> str:
    payload = timestamp.encode() + b"." + body
    return hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()


def test_hook_rejects_missing_signature(monkeypatch) -> None:
    monkeypatch.setenv("HOOK_SECRET", "test-secret")
    client = TestClient(build_app())
    response = client.post("/hooks/order.created", json={"id": "o1"})
    assert response.status_code == 403


def test_hook_accepts_valid_signature(monkeypatch) -> None:
    monkeypatch.setenv("HOOK_SECRET", "test-secret")
    client = TestClient(build_app())
    body = b'{"id": "o1"}'
    ts = str(int(time.time()))
    headers = {
        "X-Hook-Timestamp": ts,
        "X-Hook-Signature": _sign("test-secret", ts, body),
        "Content-Type": "application/json",
    }
    response = client.post("/hooks/order.created", content=body, headers=headers)
    assert response.status_code == 200


def test_hook_rejects_stale_signed_request(monkeypatch) -> None:
    secret = "test-secret"
    monkeypatch.setenv("HOOK_SECRET", secret)
    client = TestClient(build_app())
    body = b'{"id": "o1"}'
    ts = str(int(time.time()) - 301)
    headers = {
        "X-Hook-Timestamp": ts,
        "X-Hook-Signature": _sign(secret, ts, body),
        "Content-Type": "application/json",
    }

    response = client.post("/hooks/order.created", content=body, headers=headers)

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "stale_timestamp"


def test_hook_rejects_malformed_timestamp(monkeypatch) -> None:
    secret = "test-secret"
    monkeypatch.setenv("HOOK_SECRET", secret)
    client = TestClient(build_app())
    body = b'{"id": "o1"}'
    ts = "not-a-timestamp"
    headers = {
        "X-Hook-Timestamp": ts,
        "X-Hook-Signature": _sign(secret, ts, body),
        "Content-Type": "application/json",
    }

    response = client.post("/hooks/order.created", content=body, headers=headers)

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_timestamp"
