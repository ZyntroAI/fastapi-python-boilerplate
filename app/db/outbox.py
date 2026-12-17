"""Outbox store stub for webhooks (next step #7).

Replace MemoryEventStore with a SQLAlchemy / repository implementation under
your app/db/ folder. The outbox pattern: persist the event BEFORE running
handlers, so a crash after receiving a webhook never loses the work.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Protocol


@dataclass
class HookEvent:
    event: str
    payload: dict
    idempotency_key: str | None
    received_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    status: str = "pending"  # pending -> processed / failed


class EventStore(Protocol):
    async def save(self, event: HookEvent) -> None: ...

    async def mark_processed(self, event: HookEvent) -> None: ...


class MemoryEventStore:
    def __init__(self) -> None:
        self.events: list[HookEvent] = []

    async def save(self, event: HookEvent) -> None:
        self.events.append(event)

    async def mark_processed(self, event: HookEvent) -> None:
        event.status = "processed"


# Swap this object for the real DB-backed repository in production.
event_store: EventStore = MemoryEventStore()
