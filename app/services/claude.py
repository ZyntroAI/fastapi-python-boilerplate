# app/services/claude.py
import logging
from collections.abc import AsyncIterator

from anthropic import NOT_GIVEN, APIConnectionError, APIStatusError, AsyncAnthropic

logger = logging.getLogger(__name__)


class UpstreamAIError(Exception):
    """Client-safe error. Upstream details are logged, never returned."""


class ClaudeService:
    def __init__(self, client: AsyncAnthropic, default_model: str) -> None:
        self._client = client
        self._default_model = default_model

    async def stream_text(
        self,
        *,
        messages: list[dict[str, str]],
        system: str | None = None,
        max_tokens: int = 1024,
    ) -> AsyncIterator[str]:
        try:
            async with self._client.messages.stream(
                model=self._default_model,
                max_tokens=max_tokens,
                messages=messages,
                system=system or NOT_GIVEN,
            ) as stream:
                async for text in stream.text_stream:
                    yield text
        except APIStatusError as exc:
            logger.warning("anthropic_status_error", extra={"status": exc.status_code})
            raise UpstreamAIError("AI provider returned an error") from exc
        except APIConnectionError as exc:
            logger.warning("anthropic_connection_error")
            raise UpstreamAIError("AI provider is unreachable") from exc