# app/data/outbox_repository.py
from __future__ import annotations
import hashlib
import json
import uuid
import random
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def to_iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat(timespec="microseconds")


def canonical_json(value: Any) -> str:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )


class PostgresOutboxRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def enqueue(
        self,
        *,
        tenant_id: Optional[str],
        aggregate_type: str,
        aggregate_id: str,
        event_type: str,
        payload: dict,
        max_attempts: int = 8,
        delay_seconds: int = 0,
    ) -> str:
        message_id = str(uuid.uuid4())
        now = to_iso(utc_now())
        available_at = to_iso(utc_now() + timedelta(seconds=delay_seconds))
        body = canonical_json(payload)
        digest = hashlib.sha256(body.encode("utf-8")).hexdigest()

        await self.session.execute(
            text("""
                INSERT INTO outbox_messages (
                    message_id, tenant_id,
                    aggregate_type, aggregate_id,
                    event_type, schema_version,
                    payload_json, payload_sha256,
                    status, attempts, max_attempts,
                    available_at, created_at
                ) VALUES (
                    :message_id, :tenant_id,
                    :aggregate_type, :aggregate_id,
                    :event_type, 1,
                    :payload_json, :payload_sha256,
                    'pending', 0, :max_attempts,
                    :available_at, :created_at
                )
            """),
            {
                "message_id": message_id,
                "tenant_id": tenant_id,
                "aggregate_type": aggregate_type,
                "aggregate_id": aggregate_id,
                "event_type": event_type,
                "payload_json": body,
                "payload_sha256": digest,
                "max_attempts": max_attempts,
                "available_at": available_at,
                "created_at": now,
            },
        )
        return message_id

    async def claim(
        self,
        lease_seconds: int = 30,
    ) -> Optional[dict]:
        now = utc_now()
        now_text = to_iso(now)
        lease_until = to_iso(now + timedelta(seconds=lease_seconds))
        token = str(uuid.uuid4())

        result = await self.session.execute(
            text("""
                UPDATE outbox_messages
                SET status = 'processing',
                    attempts = attempts + 1,
                    lease_token = :lease_token,
                    lease_until = :lease_until
                WHERE message_id = (
                    SELECT message_id
                    FROM outbox_messages
                    WHERE (
                        status IN ('pending', 'retry_pending')
                    AND available_at <= :now
                    ) OR (
                        status = 'processing'
                        AND lease_until <= :now
                    )
                    ORDER BY available_at, created_at
                    LIMIT 1
                    FOR UPDATE SKIP LOCKED
                )
                RETURNING *
            """),
            {
                "lease_token": token,
                "lease_until": lease_until,
                "now": now_text,
            },
        )
        row = result.mappings().first()
        if row is None:
            return None
        return dict(row)

    async def mark_published(
        self,
        message_id: str,
        lease_token: str,
    ) -> bool:
        now = to_iso(utc_now())
        result = await self.session.execute(
            text("""
                UPDATE outbox_messages
                SET status = 'published',
                    published_at = :now,
                    lease_token = NULL,
                    lease_until = NULL,
                    last_error = NULL
                WHERE message_id = :message_id
                  AND status = 'processing'
                  AND lease_token = :lease_token
                  AND lease_until > :now
                RETURNING message_id
            """),
            {
                "now": now,
                "message_id": message_id,
                "lease_token": lease_token,
            },
        )
        return result.mappings().first() is not None

    async def schedule_retry(
        self,
        message: dict,
        error: str,
        *,
        base_delay_seconds: int = 2,
        max_delay_seconds: int = 300,
        jitter_factor: float = 0.2,
    ) -> str:
        now = utc_now()
        attempt = int(message["attempts"])
        max_attempts = int(message["max_attempts"])

        if attempt >= max_attempts:
            status = "dead_letter"
            available_at = to_iso(now)
        else:
            delay = min(
                base_delay_seconds * (2 ** max(0, attempt - 1)),
                max_delay_seconds,
            )
            jitter = delay * jitter_factor * random.uniform(-1, 1)
            delay = max(1, delay + jitter)
            status = "retry_pending"
            available_at = to_iso(now + timedelta(seconds=delay))

        result = await self.session.execute(
            text("""
                UPDATE outbox_messages
                SET status = :status,
                    available_at = :available_at,
                    last_error = :error,
                    lease_token = NULL,
                    lease_until = NULL
                WHERE message_id = :message_id
                  AND status = 'processing'
                  AND lease_token = :lease_token
                RETURNING message_id
            """),
            {
                "status": status,
                "available_at": available_at,
                "error": error[:1000],
                "message_id": message["message_id"],
                "lease_token": message["lease_token"],
            },
        )
        if result.mappings().first() is None:
            return "lease_lost"
        return status
