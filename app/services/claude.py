# app/services/claude.py
"""Application-facing AI service over ClaudeClient.

Translates transport-level errors into client-safe UpstreamAIError values.
Upstream details are logged, never returned to the caller.
"""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator, Mapping, Sequence
from typing import Final, Literal

import httpx

from app.services.claude_client import DEFAULT_MODEL, ClaudeAPIError, ClaudeClient

logger = logging.getLogger(__name__)

UpstreamErrorKind = Literal[
    "invalid_request",
    "rate_limited",
    "timeout",
    "unreachable",
    "upstream_error",
]

MAX_OUTPUT_TOKENS: Final[int] = 4096


class UpstreamAIError(Exception):
    """Client-safe error. The kind lets the endpoint choose an HTTP status."""

    def __init__(self, message: str, *, kind: UpstreamErrorKind) -> None:
        super().__init__(message)
        self.kind: UpstreamErrorKind = kind


def _translate_api_error(exc: ClaudeAPIError) -> UpstreamAIError:
    logger.warning("claude_api_error", extra={"upstream_status": exc.status_code})
    if exc.status_code in (400, 413):
        return UpstreamAIError("AI provider rejected the request", kind="invalid_request")
    if exc.status_code == 429:
        return UpstreamAIError("AI provider is rate limiting requests", kind="rate_limited")
    return UpstreamAIError("AI provider returned an error", kind="upstream_error")


class ClaudeService:
    def __init__(self, client: ClaudeClient, default_model: str | None = None) -> None:
        self._client = client
        self._model: str = (default_model or "").strip() or DEFAULT_MODEL

    def stream_text(
        self,
        *,
        messages: Sequence[Mapping[str, str]],
        system: str | None = None,
        max_tokens: int = 1024,
    ) -> AsyncIterator[str]:
        """Validate eagerly. The upstream request starts on the first iteration."""
        if not messages:
            raise ValueError("messages must not be empty")
        if not 1 <= max_tokens <= MAX_OUTPUT_TOKENS:
            raise ValueError(f"max_tokens must be between 1 and {MAX_OUTPUT_TOKENS}")
        return self._iter_text(
            messages=[dict(m) for m in messages],
            system=system or None,
            max_tokens=max_tokens,
        )

    async def _iter_text(
        self,
        *,
        messages: list[dict[str, str]],
        system: str | None,
        max_tokens: int,
    ) -> AsyncIterator[str]:
        try:
            async for chunk in self._client.stream_text(
                messages=messages,
                model=self._model,
                max_tokens=max_tokens,
                system=system,
            ):
                yield chunk
        except ClaudeAPIError as exc:
            raise _translate_api_error(exc) from exc
        except httpx.TimeoutException as exc:
            logger.warning("claude_timeout", extra={"error_type": type(exc).__name__})
            raise UpstreamAIError("AI provider timed out", kind="timeout") from exc
        except httpx.TransportError as exc:
            logger.warning("claude_unreachable", extra={"error_type": type(exc).__name__})
            raise UpstreamAIError("AI provider is unreachable", kind="unreachable") from exc
