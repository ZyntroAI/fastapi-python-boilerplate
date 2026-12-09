"""Chat history storage. The Protocol is the contract; two implementations sit behind it.

InMemoryMessageStore serves tests and single-process development. RedisMessageStore serves
multi-replica deployments. Both bound the history per room, so a busy room cannot grow
without limit.
"""

from __future__ import annotations

import json
from collections import deque
from dataclasses import asdict, dataclass
from typing import Protocol

from redis.asyncio import Redis

HISTORY_LIMIT = 200


@dataclass(frozen=True, slots=True)
class ChatMessage:
    id: str
    room_id: str
    author: str
    text: str
    created_at: str  # ISO 8601, UTC


def encode_message(message: ChatMessage) -> str:
    return json.dumps(asdict(message), ensure_ascii=False)


_FIELDS = ("id", "room_id", "author", "text", "created_at")


def decode_message(raw: str | bytes) -> ChatMessage:
    """Parse one stored or published message. Every malformed input raises ValueError."""
    try:
        fields = json.loads(raw)
    except (ValueError, RecursionError) as exc:  # deeply nested input overflows the parser
        raise ValueError("message is not valid JSON") from exc
    if not isinstance(fields, dict) or set(fields) != set(_FIELDS):
        raise ValueError("message has the wrong fields")
    if not all(isinstance(fields[name], str) for name in _FIELDS):
        raise ValueError("message fields must be strings")
    return ChatMessage(**fields)


class MessageStore(Protocol):
    async def append(self, message: ChatMessage) -> None: ...

    async def history(self, room_id: str, limit: int) -> list[ChatMessage]: ...

    async def aclose(self) -> None: ...


class InMemoryMessageStore:
    def __init__(self, limit: int = HISTORY_LIMIT) -> None:
        self._limit = limit
        self._rooms: dict[str, deque[ChatMessage]] = {}

    async def append(self, message: ChatMessage) -> None:
        room = self._rooms.setdefault(message.room_id, deque(maxlen=self._limit))
        room.append(message)

    async def history(self, room_id: str, limit: int) -> list[ChatMessage]:
        room = self._rooms.get(room_id, deque())
        return list(room)[-limit:]

    async def aclose(self) -> None:
        return None


class RedisMessageStore:
    def __init__(self, client: Redis, limit: int = HISTORY_LIMIT) -> None:
        self._redis = client
        self._limit = limit

    @staticmethod
    def _key(room_id: str) -> str:
        return f"chat:room:{room_id}"

    async def append(self, message: ChatMessage) -> None:
        key = self._key(message.room_id)
        # One round trip, and the trim keeps the list at the history limit.
        async with self._redis.pipeline(transaction=True) as pipe:
            pipe.rpush(key, encode_message(message))
            pipe.ltrim(key, -self._limit, -1)
            await pipe.execute()

    async def history(self, room_id: str, limit: int) -> list[ChatMessage]:
        raw = await self._redis.lrange(self._key(room_id), -limit, -1)
        # Accept bytes too, so a client built without decode_responses still works.
        return [
            decode_message(item if isinstance(item, str) else item.decode("utf-8")) for item in raw
        ]

    async def aclose(self) -> None:
        await self._redis.aclose()
