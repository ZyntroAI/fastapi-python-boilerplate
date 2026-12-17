"""
🤖 Claude REST API Client — Async HTTPx

One instance per process. It owns a pooled httpx.AsyncClient, so TCP and TLS
connections are reused across requests. Call `aclose()` on shutdown.
"""
from __future__ import annotations

import asyncio
import json
import logging
import random
from collections.abc import AsyncIterator
from typing import Any

import httpx

logger = logging.getLogger(__name__)

# Confirm before switching. A newer Sonnet string is listed as current, and model choice changes cost and behavior.
DEFAULT_MODEL = "claude-sonnet-4-6"
MAX_ATTEMPTS = 3
MAX_BACKOFF_SECONDS = 30.0
MAX_ERROR_BODY_CHARS = 500
# 400, 401, 403, 404, and 413 are caller bugs, so they fail immediately.
RETRYABLE_STATUS = frozenset({429, 500, 502, 503, 529})
# These fail before the request reaches the server, so a retry cannot duplicate work.
RETRYABLE_CONNECT_ERRORS = (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout)


class ClaudeAPIError(Exception):
    """Raised for non-2xx responses, malformed responses, and mid-stream error events."""

    def __init__(self, status_code: int | None, body: str, retry_after: float | None = None):
        self.status_code = status_code
        self.body = body[:MAX_ERROR_BODY_CHARS]
        self.retry_after = retry_after
        prefix = f"Claude API Error {status_code}" if status_code is not None else "Claude stream error"
        super().__init__(f"{prefix}: {self.body}")


def _backoff(attempt: int) -> float:
    """Exponential backoff with full jitter, capped."""
    return random.uniform(0.0, min(MAX_BACKOFF_SECONDS, 0.5 * (2 ** (attempt - 1))))


def _parse_retry_after(value: str | None) -> float | None:
    if not value:
        return None
    try:
        return max(0.0, float(value))
    except ValueError:
        return None  # HTTP-date form is not parsed; fall back to backoff


def _delay_for(attempt: int, retry_after: float | None) -> float:
    """Prefer the server's retry-after. Otherwise use jittered backoff. Always capped."""
    base = retry_after if retry_after is not None else _backoff(attempt)
    return min(base, MAX_BACKOFF_SECONDS)


async def _wait_before_retry(attempt: int, retry_after: float | None, reason: str) -> None:
    delay = _delay_for(attempt, retry_after)
    logger.warning(
        "Claude API %s; retrying in %.1fs (attempt %d/%d)", reason, delay, attempt, MAX_ATTEMPTS
    )
    await asyncio.sleep(delay)


def _parse_sse_data_line(line: str) -> dict[str, Any] | None:
    """Return the event object from a `data:` line, or None when the line carries no payload."""
    if not line.startswith("data:"):
        return None  # `event:` lines and blank separators
    data = line[len("data:"):].strip()
    if not data:
        return None
    try:
        event = json.loads(data)
    except json.JSONDecodeError as exc:
        raise ClaudeAPIError(None, f"malformed stream event: {data[:100]}") from exc
    return event if isinstance(event, dict) else None


class ClaudeClient:
    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.anthropic.com",
        timeout: float = 120.0,
        anthropic_version: str = "2026-01-01",  # verify against Anthropic's docs before shipping
        max_connections: int = 100,
        max_keepalive_connections: int = 20,
        transport: httpx.AsyncBaseTransport | None = None,  # tests only; leave None in production
    ):
        key = (api_key or "").strip()
        if not key:
            raise ValueError("api_key is required")
        # The key lives only in the headers, so it is not exposed as a public attribute.
        self._client = httpx.AsyncClient(
            base_url=base_url.rstrip("/"),
            headers={
                "x-api-key": key,
                "anthropic-version": anthropic_version,
                "content-type": "application/json",
            },
            # connect and pool fail fast. read is the budget for a full generation or the gap between stream chunks.
            timeout=httpx.Timeout(connect=5.0, read=timeout, write=10.0, pool=5.0),
            limits=httpx.Limits(
                max_connections=max_connections,
                max_keepalive_connections=max_keepalive_connections,
            ),
            transport=transport,
        )

    async def aclose(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> ClaudeClient:
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        await self.aclose()

    @staticmethod
    def _build_payload(
        messages: list[dict[str, Any]],
        model: str,
        max_tokens: int,
        system: str | list[dict[str, Any]] | None,
        temperature: float,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }
        if system:
            payload["system"] = system  # a list of content blocks enables prompt caching
        return payload

    async def _post_with_retry(self, path: str, payload: dict[str, Any]) -> httpx.Response:
        attempt = 1
        while True:
            try:
                resp = await self._client.post(path, json=payload)
            except RETRYABLE_CONNECT_ERRORS:
                if attempt >= MAX_ATTEMPTS:
                    raise
                await _wait_before_retry(attempt, None, "connection error")
                attempt += 1
                continue

            if 200 <= resp.status_code < 300:
                return resp

            error = ClaudeAPIError(
                resp.status_code, resp.text, _parse_retry_after(resp.headers.get("retry-after"))
            )
            if resp.status_code not in RETRYABLE_STATUS or attempt >= MAX_ATTEMPTS:
                raise error
            await _wait_before_retry(attempt, error.retry_after, f"HTTP {resp.status_code}")
            attempt += 1

    async def _open_stream(self, payload: dict[str, Any]) -> httpx.Response:
        """
        Open an SSE response. Retries happen only here, before any event has been yielded,
        so a retry can never repeat output the caller already received. The caller must close it.
        """
        attempt = 1
        while True:
            request = self._client.build_request("POST", "/v1/messages", json=payload)
            try:
                resp = await self._client.send(request, stream=True)
            except RETRYABLE_CONNECT_ERRORS:
                if attempt >= MAX_ATTEMPTS:
                    raise
                await _wait_before_retry(attempt, None, "connection error")
                attempt += 1
                continue

            if 200 <= resp.status_code < 300:
                return resp

            status = resp.status_code
            try:
                body = (await resp.aread()).decode("utf-8", errors="replace")
            finally:
                await resp.aclose()
            retry_after = _parse_retry_after(resp.headers.get("retry-after"))
            error = ClaudeAPIError(status, body, retry_after)
            if status not in RETRYABLE_STATUS or attempt >= MAX_ATTEMPTS:
                raise error
            await _wait_before_retry(attempt, retry_after, f"HTTP {status}")
            attempt += 1

    async def send_message(
        self,
        messages: list[dict[str, Any]],
        model: str = DEFAULT_MODEL,
        max_tokens: int = 1024,
        system: str | list[dict[str, Any]] | None = None,
        temperature: float = 0.0,
        stream: bool = False,
    ) -> dict[str, Any]:
        """Send a message and return the full response. For streaming, use stream_text()."""
        if stream:
            raise ValueError("send_message() cannot stream; use stream_text() instead")
        payload = self._build_payload(messages, model, max_tokens, system, temperature)
        resp = await self._post_with_retry("/v1/messages", payload)
        try:
            return resp.json()
        except ValueError as exc:  # json.JSONDecodeError is a ValueError subclass
            raise ClaudeAPIError(resp.status_code, f"non-JSON response: {resp.text[:100]}") from exc

    async def stream_text(
        self,
        messages: list[dict[str, Any]],
        model: str = DEFAULT_MODEL,
        max_tokens: int = 1024,
        system: str | list[dict[str, Any]] | None = None,
        temperature: float = 0.0,
    ) -> AsyncIterator[str]:
        """Yield text deltas as they arrive. Errors before the first delta are retried; later errors are raised."""
        payload = self._build_payload(messages, model, max_tokens, system, temperature)
        payload["stream"] = True
        resp = await self._open_stream(payload)
        try:
            async for line in resp.aiter_lines():
                event = _parse_sse_data_line(line)
                if event is None:
                    continue
                event_type = event.get("type")
                if event_type == "content_block_delta":
                    delta = event.get("delta") or {}
                    if delta.get("type") == "text_delta":
                        yield delta.get("text", "")
                elif event_type == "error":
                    err = event.get("error") or {}
                    raise ClaudeAPIError(None, str(err.get("message", err)))
        finally:
            await resp.aclose()  # releases the connection even if the caller stops early

    @staticmethod
    def extract_text(response: dict[str, Any]) -> str:
        """Concatenate text blocks with no separator. Claude can split one sentence across blocks."""
        content = response.get("content") or []
        return "".join(
            block.get("text", "") for block in content if block.get("type") == "text"
        ).strip()
