# app/tests/test_claude_endpoint.py
from __future__ import annotations

import json
import uuid
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI
from redis.asyncio import Redis

import pytest
from app.api.deps import get_current_principal
from app.api.v1.endpoints import claude as claude_endpoint
from app.auth.principal import Principal
from app.config import get_settings
from app.services.claude_client import DEFAULT_MODEL, ClaudeClient

REDIS_URL = "redis://localhost:6379/15"
PRINCIPAL = Principal(user_id=1, tenant_id=uuid.uuid4(), roles=frozenset({"user"}))
PAYLOAD: dict[str, object] = {"messages": [{"role": "user", "content": "hi"}]}

Handler = Callable[[httpx.Request], httpx.Response]


def _sse(*events: tuple[str, dict[str, object]]) -> bytes:
    return "".join(
        f"event: {name}\ndata: {json.dumps(body)}\n\n" for name, body in events
    ).encode()


def _delta(text: str) -> tuple[str, dict[str, object]]:
    return (
        "content_block_delta",
        {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": text}},
    )


def _sse_response(body: bytes) -> httpx.Response:
    return httpx.Response(200, content=body, headers={"content-type": "text/event-stream"})


def _events(text: str) -> list[tuple[str, dict[str, object]]]:
    parsed: list[tuple[str, dict[str, object]]] = []
    name = ""
    for line in text.splitlines():
        if line.startswith("event: "):
            name = line[len("event: "):]
        elif line.startswith("data: "):
            parsed.append((name, json.loads(line[len("data: "):])))
    return parsed


def _ok_handler(request: httpx.Request) -> httpx.Response:
    return _sse_response(_sse(_delta("สวัสดี"), _delta("!")))


@asynccontextmanager
async def _http(
    handler: Handler | None,
    *,
    configured: bool = True,
    authenticated: bool = True,
) -> AsyncIterator[httpx.AsyncClient]:
    flush = Redis.from_url(REDIS_URL)
    await flush.flushdb()
    await flush.aclose()

    app = FastAPI()
    app.include_router(claude_endpoint.router)
    app.state.settings = get_settings()
    app.state.redis = Redis.from_url(REDIS_URL, decode_responses=True)

    client: ClaudeClient | None = None
    if configured and handler is not None:
        client = ClaudeClient(api_key="test-key", transport=httpx.MockTransport(handler))
    app.state.anthropic = client

    if authenticated:
        app.dependency_overrides[get_current_principal] = lambda: PRINCIPAL

    try:
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url="http://test",
        ) as http:
            yield http
    finally:
        if client is not None:
            await client.aclose()
        await app.state.redis.aclose()


@pytest.mark.asyncio
async def test_streams_deltas_then_done() -> None:
    async with _http(_ok_handler) as http:
        r = await http.post("/claude/chat/stream", json=PAYLOAD)
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/event-stream")
    events = _events(r.text)
    assert [name for name, _ in events] == ["delta", "delta", "done"]
    assert "".join(str(d["text"]) for name, d in events if name == "delta") == "สวัสดี!"


@pytest.mark.asyncio
async def test_forwards_system_max_tokens_and_default_model() -> None:
    seen: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen.update(json.loads(request.content))
        return _sse_response(_sse(_delta("ok")))

    async with _http(handler) as http:
        await http.post(
            "/claude/chat/stream",
            json={**PAYLOAD, "system": "be brief", "max_tokens": 64},
        )
    assert seen["system"] == "be brief"
    assert seen["max_tokens"] == 64
    assert seen["stream"] is True
    assert seen["model"] == DEFAULT_MODEL


@pytest.mark.asyncio
async def test_upstream_400_before_first_delta_returns_http_400() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            400,
            json={"type": "error", "error": {"type": "invalid_request_error", "message": "bad"}},
        )

    async with _http(handler) as http:
        r = await http.post("/claude/chat/stream", json=PAYLOAD)
    assert r.status_code == 400
    assert r.json()["detail"] == "AI provider rejected the request"


@pytest.mark.asyncio
async def test_upstream_429_before_first_delta_returns_http_429() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(429, headers={"retry-after": "0"}, json={"error": {"message": "slow"}})

    async with _http(handler) as http:
        r = await http.post("/claude/chat/stream", json=PAYLOAD)
    assert r.status_code == 429
    assert r.json()["detail"] == "AI provider is rate limiting requests"


@pytest.mark.asyncio
async def test_unreachable_upstream_before_first_delta_returns_http_503() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused", request=request)

    async with _http(handler) as http:
        r = await http.post("/claude/chat/stream", json=PAYLOAD)
    assert r.status_code == 503
    assert r.json()["detail"] == "AI provider is unreachable"


@pytest.mark.asyncio
async def test_mid_stream_error_is_sent_as_sse_error_event() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return _sse_response(
            _sse(
                _delta("A"),
                ("error", {"type": "error", "error": {"type": "overloaded_error", "message": "boom"}}),
            )
        )

    async with _http(handler) as http:
        r = await http.post("/claude/chat/stream", json=PAYLOAD)
    assert r.status_code == 200
    events = _events(r.text)
    assert events[0] == ("delta", {"text": "A"})
    assert events[1] == (
        "error",
        {"kind": "upstream_error", "message": "AI provider returned an error"},
    )
    assert "boom" not in r.text


@pytest.mark.asyncio
async def test_last_message_must_be_user() -> None:
    payload = {
        "messages": [
            {"role": "user", "content": "a"},
            {"role": "assistant", "content": "b"},
        ]
    }
    async with _http(_ok_handler) as http:
        r = await http.post("/claude/chat/stream", json=payload)
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_total_content_limit_is_enforced() -> None:
    big = "x" * 20_000
    messages = [
        {"role": "user" if i % 2 == 0 else "assistant", "content": big} for i in range(5)
    ]
    async with _http(_ok_handler) as http:
        r = await http.post("/claude/chat/stream", json={"messages": messages})
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_unconfigured_provider_returns_503() -> None:
    async with _http(None, configured=False) as http:
        r = await http.post("/claude/chat/stream", json=PAYLOAD)
    assert r.status_code == 503
    assert r.json()["detail"] == "AI provider not configured"


@pytest.mark.asyncio
async def test_requires_authentication() -> None:
    async with _http(_ok_handler, authenticated=False) as http:
        r = await http.post("/claude/chat/stream", json=PAYLOAD)
    assert r.status_code == 401


def test_claude_route_is_mounted_under_api_v1() -> None:
    from app.main import app as main_app

    paths = main_app.openapi()["paths"]
    assert "/api/v1/claude/chat/stream" in paths


@pytest.mark.asyncio
async def test_mounted_route_requires_authentication() -> None:
    from app.main import app as main_app

    redis = Redis.from_url(REDIS_URL, decode_responses=True)
    await redis.flushdb()
    previous = getattr(main_app.state, "redis", None)
    main_app.state.redis = redis
    try:
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=main_app),
            base_url="http://test",
        ) as http:
            r = await http.post("/api/v1/claude/chat/stream", json=PAYLOAD)
        assert r.status_code == 401
    finally:
        main_app.state.redis = previous
        await redis.aclose()
