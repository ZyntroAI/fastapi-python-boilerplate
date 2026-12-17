"""SSE frames for chat messages. Shares the heartbeat and framing rules with app.streaming."""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator, Callable
from dataclasses import asdict

from services.realtime import ConnectionManager
from services.sessions import ChatMessage

from app.streaming import KEEP_ALIVE


def format_message_event(message: ChatMessage) -> str:
    # json.dumps escapes newlines, so each payload stays on one `data:` line.
    payload = json.dumps(asdict(message), ensure_ascii=False)
    return f"event: message\nid: {message.id}\ndata: {payload}\n\n"


def _always_ready() -> bool:
    return True


async def chat_events(
    connections: ConnectionManager,
    room_id: str,
    heartbeat_seconds: float,
    is_fanout_ready: Callable[[], bool] = _always_ready,
) -> AsyncIterator[str]:
    # Wake at least once a second, so a stream notices an outage quickly.
    tick = min(heartbeat_seconds, 1.0)
    idle = 0.0
    async with connections.subscribe(room_id) as subscriber:
        while True:
            if not is_fanout_ready():
                # This replica can no longer hear other replicas. End the stream, so the client
                # reconnects, reloads history, and lands on a replica that can hear everything.
                return
            if subscriber.overflowed and subscriber.queue.empty():
                # Dropped for falling behind. The client reconnects and reloads history.
                return
            try:
                message = await asyncio.wait_for(subscriber.queue.get(), timeout=tick)
            except TimeoutError:
                idle += tick
                if idle >= heartbeat_seconds:
                    idle = 0.0
                    yield KEEP_ALIVE
                continue
            idle = 0.0
            yield format_message_event(message)
