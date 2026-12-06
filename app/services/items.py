from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, AsyncIterator
import logging

import jwt
from jwt import ExpiredSignatureError, InvalidTokenError
from anthropic import NOT_GIVEN, APIConnectionError, APIStatusError, AsyncAnthropic
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.exceptions.item import DuplicateItemNameError, ItemNotFoundError
from app.repositories.item import ItemRepository
from app.schemas.item import ItemCreate, ItemResponse


# ═══════════════════════════════════════════════════════════
# JWT Authentication Utilities
# ═══════════════════════════════════════════════════════════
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


# ═══════════════════════════════════════════════════════════
# Claude AI Service
# ═══════════════════════════════════════════════════════════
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


# ═══════════════════════════════════════════════════════════
# Item Business Logic Service
# ═══════════════════════════════════════════════════════════
class ItemService:
    def __init__(self, session: AsyncSession) -> None:
        self._session: AsyncSession = session
        self._repo: ItemRepository = ItemRepository(session)

    async def get_item(self, item_id: int) -> ItemResponse:
        """Retrieve a single item by ID. Raises ItemNotFoundError if missing."""
        item = await self._repo.get_by_id(item_id)
        if item is None:
            raise ItemNotFoundError(item_id=item_id)
        return ItemResponse.model_validate(item)

    async def create_item(self, payload: ItemCreate) -> ItemResponse:
        """Create a new item. Raises DuplicateItemNameError if name already exists."""
        if await self._repo.get_by_name(payload.name) is not None:
            raise DuplicateItemNameError(name=payload.name)

        created = await self._repo.add(
            name=payload.name,
            price=payload.price,
            description=payload.description,
        )
        await self._session.commit()
        return ItemResponse.model_validate(created)

    async def delete_item(self, item_id: int) -> None:
        """Delete an item by ID. Raises ItemNotFoundError if it doesn't exist."""
        item = await self._repo.get_by_id(item_id)
        if item is None:
            raise ItemNotFoundError(item_id=item_id)

        await self._repo.delete(item)
        await self._session.commit()
