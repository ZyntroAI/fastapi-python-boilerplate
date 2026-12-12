# app/data/inbox_repository.py
from __future__ import annotations
import hashlib
import json
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def to_iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat(timespec="microseconds")


def canonical_payload(value: dict) -> str:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )


class PostgresWebhookInboxRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def ingest(
        self,
        *,
        event_id: str,
        tenant_id: str,
        provider: str,
        event_type: str,
        provider_task_id: Optional[str],
        raw_body: bytes,
        signature_verified: bool,
    ) -> dict:
        now = to_iso(utc_now())
        body = raw_body.decode("utf-8", errors="replace")
        digest = hashlib.sha256(raw_body).hexdigest()

        result = await self.session.execute(
            text("""
                INSERT INTO webhook_inbox (
                    event_id, tenant_id, provider, event_type,
                    provider_task_id, payload_json, payload_sha256,
                    signature_verified, processing_status, attempts,
                    available_at, received_at
                )
                VALUES (
                    :event_id, :tenant_id, :provider, :event_type,
                    :provider_task_id, :payload_json, :payload_sha256,
                    :signature_verified, 'pending', 0, :now, :now
                )
                ON CONFLICT (event_id) DO UPDATE SET
                    attempts = webhook_inbox.attempts + 1
                RETURNING *, CASE WHEN xmax = 0 THEN 'stored' ELSE 'duplicate_ignored' END AS outcome
            """),
            {
                "event_id": event_id,
                "tenant_id": tenant_id,
                "provider": provider,
                "event_type": event_type,
                "provider_task_id": provider_task_id,
                "payload_json": body,
                "payload_sha256": digest,
                "signature_verified": signature_verified,
                "now": now,
            },
        )
        row = result.mappings().first()
        return dict(row)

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
                UPDATE webhook_inbox
                SET processing_status = 'processing',
                    attempts = attempts + 1,
                    lease_token = :lease_token,
                    lease_until = :lease_until
                WHERE event_id = (
                    SELECT event_id
                    FROM webhook_inbox
                    WHERE (
                        processing_status = 'pending'
                        AND available_at <= :now
                    ) OR (
                        processing_status = 'processing'
                        AND lease_until <= :now
                    )
                    ORDER BY available_at, received_at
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

    async def complete_with_outbox(
        self,
        *,
        event_id: str,
        lease_token: str,
        tenant_id: str,
        aggregate_id: str,
        event_type: str,
        outbox_payload: dict,
    ) -> bool:
        """
        ATOMIC Inbox → Outbox transaction in PostgreSQL
        """
        now = to_iso(utc_now())
        message_id = str(uuid.uuid4())
        body = canonical_payload(outbox_payload)
        digest = hashlib.sha256(body.encode("utf-8")).hexdigest()

        try:
            # 1. Verify valid lease and update inbox
            inbox_result = await self.session.execute(
                text("""
                    UPDATE webhook_inbox
                    SET processing_status = 'processed',
                        processed_at = :now,
                        lease_token = NULL,
                        lease_until = NULL,
                        last_error = NULL
                    WHERE event_id = :event_id
                      AND processing_status = 'processing'
                      AND lease_token = :lease_token
                      AND lease_until > :now
                    RETURNING event_id
                """),
                {
                    "now": now,
                    "event_id": event_id,
                    "lease_token": lease_token,
                },
            )
            if inbox_result.mappings().first() is None:
                await self.session.rollback()
                return False

            # 2. Insert outbox message in the same transaction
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
                        'provider_task', :aggregate_id,
                        :event_type, 1,
                        :payload_json, :payload_sha256,
                        'pending', 0, 8,
                        :now, :now
                    )
                """),
                {
                    "message_id": message_id,
                    "tenant_id": tenant_id,
                    "aggregate_id": aggregate_id,
                    "event_type": event_type,
                    "payload_json": body,
                    "payload_sha256": digest,
                    "now": now,
                },
            )
            await self.session.commit()
            return True
        except Exception:
            await self.session.rollback()
            raise
