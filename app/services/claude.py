# app/services/claude.py
from __future__ import annotations

import logging
from collections.abc import AsyncIterator, Sequence
from typing import Final, Literal

from anthropic import (
    NOT_GIVEN,
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AsyncAnthropic,
    BadRequestError,
    RateLimitError,
)
from anthropic.types import MessageParam

logger = logging.getLogger(__name__)

DEFAULT_MAX_TOKENS: Final[int] = 1024

UpstreamErrorKind = Literal[
    "invalid_request",
    "rate_limited",
    "timeout",
    "unreachable",
    "upstream_error",
]


class UpstreamAIError(Exception):
    """Client-safe error. Upstream details are logged, never returned."""

    def __init__(
        self,
        message: str = "AI provider returned an error",
        *,
        kind: UpstreamErrorKind = "upstream_error",
    ) -> None:
        super().__init__(message)
        self.kind: UpstreamErrorKind = kind


def _log_status_error(exc: APIStatusError) -> None:
    logger.warning(
        "anthropic_status_error",
        extra={
            "status": exc.status_code,
            "upstream_request_id": exc.request_id,
        },
    )


def _validate_request(messages: Sequence[MessageParam], max_tokens: int) -> None:
    if not messages:
        raise ValueError("messages must not be empty")
    if max_tokens < 1:
        raise ValueError("max_tokens must be a positive integer")


class ClaudeService:
    def __init__(self, client: AsyncAnthropic, default_model: str) -> None:
        if not default_model.strip():
            raise ValueError("default_model must be a non-empty string")
        self._client = client
        self._default_model = default_model

    def stream_text(
        self,
        *,
        messages: Sequence[MessageParam],
        system: str | None = None,
        max_tokens: int = DEFAULT_MAX_TOKENS,
        model: str | None = None,
    ) -> AsyncIterator[str]:
        """Validate eagerly, then return a lazily evaluated stream of text chunks."""
        _validate_request(messages, max_tokens)
        return self._iter_text(
            messages=list(messages),
            system=system,
            max_tokens=max_tokens,
            model=model or self._default_model,
        )

    async def _iter_text(
        self,
        *,
        messages: list[MessageParam],
        system: str | None,
        max_tokens: int,
        model: str,
    ) -> AsyncIterator[str]:
        try:
            async with self._client.messages.stream(
                model=model,
                max_tokens=max_tokens,
                messages=messages,
                system=system or NOT_GIVEN,
            ) as stream:
                async for text in stream.text_stream:
                    yield text
        except RateLimitError as exc:
            _log_status_error(exc)
            raise UpstreamAIError(
                "AI provider is rate limiting requests", kind="rate_limited"
            ) from exc
        except BadRequestError as exc:
            _log_status_error(exc)
            raise UpstreamAIError(
                "AI provider rejected the request", kind="invalid_request"
            ) from exc
        except APIStatusError as exc:
            _log_status_error(exc)
            raise UpstreamAIError() from exc
        except APITimeoutError as exc:
            logger.warning(
                "anthropic_timeout",
                extra={"error_type": type(exc).__name__},
            )
            raise UpstreamAIError("AI provider timed out", kind="timeout") from exc
        except APIConnectionError as exc:
            logger.warning(
                "anthropic_connection_error",
                extra={"error_type": type(exc).__name__},
            )
            raise UpstreamAIError(
                "AI provider is unreachable", kind="unreachable"
            ) from exc
