"""Cross-replica fan-out over Redis pub/sub.

publish() sends each message to one channel per room. Every replica runs one listener that
pattern-subscribes to all chat channels and hands each message to its own ConnectionManager.
The sending replica delivers through the same listener, so no subscriber gets a message twice.

Trade-off: each listener receives every room's traffic. That is fine for chat at moderate
scale. A very large fan-in would want per-room subscriptions.
"""

from __future__ import annotations

import asyncio
import logging

from redis.asyncio import Redis

from services.realtime import ConnectionManager
from services.sessions import ChatMessage, decode_message, encode_message

logger = logging.getLogger(__name__)

CHANNEL_PREFIX = "chat:events:"
CHANNEL_PATTERN = f"{CHANNEL_PREFIX}*"
INITIAL_BACKOFF_SECONDS = 0.5
MAX_BACKOFF_SECONDS = 10.0
# A session that ran this long was healthy, so the next failure starts the backoff over.
STABLE_SECONDS = 30.0


def channel_for(room_id: str) -> str:
    return f"{CHANNEL_PREFIX}{room_id}"


def room_of_channel(channel: str | bytes) -> str:
    """Return the room a channel name belongs to. Raises ValueError for any other channel."""
    name = channel.decode("utf-8") if isinstance(channel, bytes) else channel
    if not name.startswith(CHANNEL_PREFIX):
        raise ValueError("not a chat channel")
    return name[len(CHANNEL_PREFIX) :]


class RedisRelay:
    def __init__(self, client: Redis) -> None:
        self._redis = client
        self._backoff = INITIAL_BACKOFF_SECONDS
        # Set once the listener is subscribed. Readiness and tests wait on it.
        self.ready = asyncio.Event()

    async def publish(self, room_id: str, message: ChatMessage) -> None:
        await self._redis.publish(channel_for(room_id), encode_message(message))

    async def run(self, connections: ConnectionManager) -> None:
        """Listen forever. Any failure is logged and retried with backoff. Cancellation stops it.

        Failures are not limited to Redis errors. A bug in the listener must not leave this
        replica deaf to fan-out until someone restarts it. Cancellation is a BaseException, so
        it is not caught here and still stops the loop.
        """
        loop = asyncio.get_running_loop()
        while True:
            started = loop.time()
            try:
                await self._listen(connections)
            except Exception:
                logger.exception("chat fan-out listener failed; retrying in %.1fs", self._backoff)
            if loop.time() - started >= STABLE_SECONDS:
                # Failing right after subscribe does not reset the backoff, so it cannot spin.
                self._backoff = INITIAL_BACKOFF_SECONDS
            await asyncio.sleep(self._backoff)
            self._backoff = min(self._backoff * 2, MAX_BACKOFF_SECONDS)

    async def _listen(self, connections: ConnectionManager) -> None:
        pubsub = self._redis.pubsub()
        try:
            await pubsub.psubscribe(CHANNEL_PATTERN)
            self.ready.set()
            async for item in pubsub.listen():
                if item["type"] != "pmessage":
                    continue
                try:
                    room_id = room_of_channel(item["channel"])
                    message = decode_message(item["data"])
                except ValueError:
                    logger.warning("dropped a malformed chat event")
                    continue
                if message.room_id != room_id:
                    # The payload must stay in the room its channel names.
                    logger.warning("dropped a chat event whose room does not match its channel")
                    continue
                connections.broadcast(room_id, message)
        finally:
            self.ready.clear()
            await pubsub.aclose()
