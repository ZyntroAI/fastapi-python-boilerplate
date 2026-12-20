# app/tests/test_claude_client.py
"""Tests for ClaudeClient retry, streaming, and error handling. No network access."""
import httpx

import pytest
from app.services import claude_client as cc
from app.services.claude_client import ClaudeAPIError, ClaudeClient

MESSAGES = [{"role": "user", "content": "hi"}]
OK_JSON = {"type": "message", "content": [{"type": "text", "text": "hi"}]}

SSE_OK = (
    b'event: content_block_delta\n'
    b'data: {"type":"content_block_delta","index":0,"delta":{"type":"text_delta","text":"Hel"}}\n\n'
    b'event: content_block_delta\n'
    b'data: {"type":"content_block_delta","index":0,"delta":{"type":"text_delta","text":"lo"}}\n\n'
    b'event: message_stop\n'
    b'data: {"type":"message_stop"}\n\n'
)
SSE_HEADERS = {"content-type": "text/event-stream"}


@pytest.fixture(autouse=True)
def no_backoff(monkeypatch):
    """Retry tests run instantly. The jittered sleep is replaced with zero."""
    monkeypatch.setattr(cc, "_backoff", lambda attempt: 0.0)


def scripted(*responses):
    """Replay responses in order. An exception instance is raised instead of returned."""
    queue = list(responses)
    calls: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        item = queue.pop(0)
        if isinstance(item, Exception):
            raise item
        return item

    return handler, calls


def client_with(handler) -> ClaudeClient:
    return ClaudeClient(api_key="test-key", transport=httpx.MockTransport(handler))


@pytest.mark.asyncio
async def test_reuses_one_pooled_client():
    handler, calls = scripted(httpx.Response(200, json=OK_JSON), httpx.Response(200, json=OK_JSON))
    async with client_with(handler) as client:
        pooled = client._client
        await client.send_message(MESSAGES)
        await client.send_message(MESSAGES)
        assert client._client is pooled
    assert len(calls) == 2


@pytest.mark.asyncio
async def test_sends_auth_header_and_returns_json():
    handler, calls = scripted(httpx.Response(200, json=OK_JSON))
    async with client_with(handler) as client:
        result = await client.send_message(MESSAGES)
    assert result == OK_JSON
    assert calls[0].headers["x-api-key"] == "test-key"
    assert calls[0].url.path == "/v1/messages"


@pytest.mark.asyncio
async def test_retries_429_then_succeeds():
    handler, calls = scripted(
        httpx.Response(429, json={"error": "rate_limited"}),
        httpx.Response(200, json=OK_JSON),
    )
    async with client_with(handler) as client:
        assert await client.send_message(MESSAGES) == OK_JSON
    assert len(calls) == 2


@pytest.mark.asyncio
async def test_honors_retry_after_header():
    # retry-after "0" keeps the test instant while still exercising the header path.
    handler, calls = scripted(
        httpx.Response(429, headers={"retry-after": "0"}),
        httpx.Response(200, json=OK_JSON),
    )
    async with client_with(handler) as client:
        await client.send_message(MESSAGES)
    assert len(calls) == 2


@pytest.mark.asyncio
async def test_gives_up_after_max_attempts_on_5xx():
    handler, calls = scripted(
        *[httpx.Response(503, text="overloaded") for _ in range(cc.MAX_ATTEMPTS)]
    )
    async with client_with(handler) as client:
        with pytest.raises(ClaudeAPIError) as exc:
            await client.send_message(MESSAGES)
    assert exc.value.status_code == 503
    assert len(calls) == cc.MAX_ATTEMPTS


@pytest.mark.asyncio
async def test_does_not_retry_client_errors():
    handler, calls = scripted(httpx.Response(400, json={"error": "bad_request"}))
    async with client_with(handler) as client:
        with pytest.raises(ClaudeAPIError) as exc:
            await client.send_message(MESSAGES)
    assert exc.value.status_code == 400
    assert len(calls) == 1


@pytest.mark.asyncio
async def test_retries_connect_error_then_succeeds():
    handler, calls = scripted(httpx.ConnectError("refused"), httpx.Response(200, json=OK_JSON))
    async with client_with(handler) as client:
        assert await client.send_message(MESSAGES) == OK_JSON
    assert len(calls) == 2


@pytest.mark.asyncio
async def test_does_not_retry_read_timeout():
    # The server may have finished and billed the request, so a retry could duplicate work.
    handler, calls = scripted(httpx.ReadTimeout("slow"), httpx.Response(200, json=OK_JSON))
    async with client_with(handler) as client:
        with pytest.raises(httpx.ReadTimeout):
            await client.send_message(MESSAGES)
    assert len(calls) == 1


@pytest.mark.asyncio
async def test_rejects_stream_flag_in_send_message():
    handler, _ = scripted()
    async with client_with(handler) as client:
        with pytest.raises(ValueError):
            await client.send_message(MESSAGES, stream=True)


@pytest.mark.asyncio
async def test_stream_text_yields_deltas():
    handler, _ = scripted(httpx.Response(200, content=SSE_OK, headers=SSE_HEADERS))
    async with client_with(handler) as client:
        chunks = [chunk async for chunk in client.stream_text(MESSAGES)]
    assert "".join(chunks) == "Hello"


@pytest.mark.asyncio
async def test_stream_error_event_raises():
    body = (
        b'event: error\n'
        b'data: {"type":"error","error":{"type":"overloaded_error","message":"Overloaded"}}\n\n'
    )
    handler, _ = scripted(httpx.Response(200, content=body, headers=SSE_HEADERS))
    async with client_with(handler) as client:
        with pytest.raises(ClaudeAPIError, match="Overloaded"):
            async for _ in client.stream_text(MESSAGES):
                pass


@pytest.mark.asyncio
async def test_stream_http_error_is_not_retried():
    handler, calls = scripted(httpx.Response(400, text="boom"))
    async with client_with(handler) as client:
        with pytest.raises(ClaudeAPIError) as exc:
            async for _ in client.stream_text(MESSAGES):
                pass
    assert exc.value.status_code == 400
    assert len(calls) == 1


def test_extract_text_joins_blocks_without_separator():
    response = {
        "content": [
            {"type": "text", "text": "def f():"},
            {"type": "tool_use", "id": "x"},
            {"type": "text", "text": "\n    return 1"},
        ]
    }
    assert ClaudeClient.extract_text(response) == "def f():\n    return 1"
@pytest.mark.asyncio
async def test_stream_client_error_is_not_retried():
    handler, calls = scripted(httpx.Response(400, json={"error": "bad_request"}))
    async with client_with(handler) as client:
        with pytest.raises(ClaudeAPIError) as exc:
            async for _ in client.stream_text(MESSAGES):
                pass
    assert exc.value.status_code == 400
    assert len(calls) == 1


@pytest.mark.asyncio
async def test_stream_retries_429_before_any_output():
    handler, calls = scripted(
        httpx.Response(429, headers={"retry-after": "0"}),
        httpx.Response(200, content=SSE_OK, headers=SSE_HEADERS),
    )
    async with client_with(handler) as client:
        chunks = [chunk async for chunk in client.stream_text(MESSAGES)]
    assert "".join(chunks) == "Hello"
    assert len(calls) == 2


@pytest.mark.asyncio
async def test_stream_malformed_event_raises():
    body = b"event: content_block_delta\ndata: {not json\n\n"
    handler, _ = scripted(httpx.Response(200, content=body, headers=SSE_HEADERS))
    async with client_with(handler) as client:
        with pytest.raises(ClaudeAPIError, match="malformed"):
            async for _ in client.stream_text(MESSAGES):
                pass


@pytest.mark.asyncio
async def test_send_message_non_json_raises():
    handler, _ = scripted(httpx.Response(200, text="<html>proxy error</html>"))
    async with client_with(handler) as client:
        with pytest.raises(ClaudeAPIError, match="non-JSON"):
            await client.send_message(MESSAGES)


def test_rejects_empty_api_key():
    with pytest.raises(ValueError):
        ClaudeClient(api_key="   ")


# Retry policy lock: pins which statuses RETRYABLE_STATUS retries on both paths.


@pytest.mark.asyncio
@pytest.mark.parametrize("status", [500, 502, 503, 529])
async def test_send_message_retries_5xx_then_succeeds(status):
    handler, calls = scripted(httpx.Response(status, text="busy"), httpx.Response(200, json=OK_JSON))
    async with client_with(handler) as client:
        result = await client.send_message(MESSAGES)
    assert result == OK_JSON
    assert len(calls) == 2


@pytest.mark.asyncio
@pytest.mark.parametrize("status", [429, 500, 502, 503, 529])
async def test_stream_retries_retryable_status_then_streams(status):
    handler, calls = scripted(
        httpx.Response(status, text="busy"),
        httpx.Response(200, content=SSE_OK, headers=SSE_HEADERS),
    )
    async with client_with(handler) as client:
        chunks = [chunk async for chunk in client.stream_text(MESSAGES)]
    assert "".join(chunks) == "Hello"
    assert len(calls) == 2


@pytest.mark.asyncio
@pytest.mark.parametrize("status", [429, 500, 503, 529])
async def test_stream_gives_up_after_max_attempts_on_retryable_status(status):
    handler, calls = scripted(*[httpx.Response(status, text="busy") for _ in range(cc.MAX_ATTEMPTS)])
    async with client_with(handler) as client:
        with pytest.raises(ClaudeAPIError) as exc:
            async for _ in client.stream_text(MESSAGES):
                pass
    assert exc.value.status_code == status
    assert len(calls) == cc.MAX_ATTEMPTS
