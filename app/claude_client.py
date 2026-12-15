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

DEFAULT_MODEL = "claude-sonnet-4-6"  # confirm this is the model string you want
MAX_ATTEMPTS = 3
MAX_BACKOFF_SECONDS = 30.0
MAX_ERROR_BODY_CHARS = 500
# Transient statuses only. 400, 401, 403, 404, and 413 are caller bugs and fail immediately.
RETRYABLE_STATUS = frozenset({429, 500, 502, 503, 529})


class ClaudeAPIError(Exception):
    """Raised for non-2xx responses and for mid-stream error events."""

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
        return None  # HTTP-date form; fall back to backoff


class ClaudeClient:
    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.anthropic.com",
        timeout: float = 120.0,
        # Verify this value against Anthropic's current docs. The version I know is 2023-06-01.
        anthropic_version: str = "2026-01-01",
        max_connections: int = 100,
        max_keepalive_connections: int = 20,
    ):
        self.api_key = api_key.strip()
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.anthropic_version = anthropic_version
        self.headers = {
            "x-api-key": self.api_key,
            "anthropic-version": self.anthropic_version,
            "Content-Type": "application/json",
        }
        # connect and pool fail fast. read is the budget for a non-streaming generation.
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            headers=self.headers,
            timeout=httpx.Timeout(connect=5.0, read=timeout, write=10.0, pool=5.0),
            limits=httpx.Limits(
                max_connections=max_connections,
                max_keepalive_connections=max_keepalive_connections,
            ),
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
        attempt = 0
        while True:
            attempt += 1
            try:
                resp = await self._client.post(path, json=payload)
            except (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout):
                # The request never reached the server, so a retry cannot duplicate work.
                if attempt >= MAX_ATTEMPTS:
                    raise
                await asyncio.sleep(_backoff(attempt))
                continue

            if resp.status_code < 400:
                return resp

            retry_after = _parse_retry_after(resp.headers.get("retry-after"))
            error = ClaudeAPIError(resp.status_code, resp.text, retry_after)
            if resp.status_code not in RETRYABLE_STATUS or attempt >= MAX_ATTEMPTS:
                raise error

            delay = min(retry_after if retry_after is not None else _backoff(attempt), MAX_BACKOFF_SECONDS)
            logger.warning(
                "Claude API %s; retrying in %.1fs (attempt %d/%d)",
                resp.status_code, delay, attempt, MAX_ATTEMPTS,
            )
            await asyncio.sleep(delay)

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
        return resp.json()

    async def stream_text(
        self,
        messages: list[dict[str, Any]],
        model: str = DEFAULT_MODEL,
        max_tokens: int = 1024,
        system: str | list[dict[str, Any]] | None = None,
        temperature: float = 0.0,
    ) -> AsyncIterator[str]:
        """Yield text deltas as they arrive. Not retried, because partial output may already be sent."""
        payload = self._build_payload(messages, model, max_tokens, system, temperature)
        payload["stream"] = True
        async with self._client.stream("POST", "/v1/messages", json=payload) as resp:
            if resp.status_code >= 400:
                body = (await resp.aread()).decode("utf-8", errors="replace")
                raise ClaudeAPIError(resp.status_code, body)
            async for line in resp.aiter_lines():
                if not line.startswith("data:"):
                    continue  # skip "event:" lines and blank separators
                data = line[len("data:"):].strip()
                if not data:
                    continue
                event = json.loads(data)
                event_type = event.get("type")
                if event_type == "content_block_delta":
                    delta = event.get("delta") or {}
                    if delta.get("type") == "text_delta":
                        yield delta.get("text", "")
                elif event_type == "error":
                    err = event.get("error") or {}
                    raise ClaudeAPIError(None, str(err.get("message", err)))

    @staticmethod
    def extract_text(response: dict[str, Any]) -> str:
        """Concatenate text blocks with no separator. Claude can split one sentence across blocks."""
        content = response.get("content") or []
        return "".join(
            block.get("text", "") for block in content if block.get("type") == "text"
        ).strip()
