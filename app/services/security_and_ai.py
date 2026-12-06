from datetime import datetime, timedelta, timezone
from typing import Any
import logging

import jwt
from jwt import ExpiredSignatureError, InvalidTokenError
from anthropic import NOT_GIVEN, APIConnectionError, APIStatusError, AsyncAnthropic

from app.core.config import settings


# ──────────────────────────────────────────────────────────
# JWT Exceptions & Service
# ──────────────────────────────────────────────────────────
class TokenError(Exception):
    """Raised when a JWT is invalid or expired."""


def create_jwt_token(
    data: dict[str, Any],
    expires_delta: timedelta | None = None,
) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        **data,
        "iat": now,
        "exp": now + (expires_delta or timedelta(minutes=settings.JWT_EXPIRE_MINUTES)),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def decode_jwt_token(token: str) -> dict[str, Any]:
    try:
        return jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALGORITHM],
            options={"require": ["exp", "iat"]},
        )
    except ExpiredSignatureError as exc:
        raise TokenError("Token expired") from exc
    except InvalidTokenError as exc:
        raise TokenError("Invalid token") from exc


# ──────────────────────────────────────────────────────────
# Claude AI Exceptions & Service
# ──────────────────────────────────────────────────────────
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
    ):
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
