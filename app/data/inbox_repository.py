# app/data/inbox_repository.py
from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def canonical_payload(value: dict[str, Any]) -> str:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )


class PostgresWebhookInboxRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def ingest(
        self,
        *,
        event_id: str,
        tenant_id: str,
        provider: str,
        event_type: str,
        provider_task_id: str | None,
        raw_body: bytes,
        signature_verified: bool,
    ) -> dict[str, Any]:
        """Store incoming webhook idempotently without burning worker retry attempts."""
        now = utc_now()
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
                ON CONFLICT (event_id) DO NOTHING
                RETURNING event_id, tenant_id, processing_status, attempts, received_at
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
        if row is not None:
            return {**dict(row), "outcome": "stored"}

        # Duplicate event_id: ตรวจว่า tenant_id ตรงกันไหม เพื่อกันข้อมูลรั่วข้าม tenant
        existing_result = await self.session.execute(
            text("""
                SELECT event_id, tenant_id, processing_status, attempts, received_at
                FROM webhook_inbox
                WHERE event_id = :event_id
                  AND tenant_id = :tenant_id
            """),
            {"event_id": event_id, "tenant_id": tenant_id},
        )
        existing = existing_result.mappings().first()
        if existing is None:
            raise ValueError(f"event_id conflict across tenants: {event_id}")
        return {**dict(existing), "outcome": "duplicate_ignored"}

    async def claim(
        self,
        *,
        lease_seconds: int = 30,
        max_attempts: int = 8,
    ) -> dict[str, Any] | None:
        if lease_seconds <= 0:
            raise ValueError("lease_seconds must be positive")

        now = utc_now()
        lease_until = now + timedelta(seconds=lease_seconds)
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
                    WHERE attempts < :max_attempts
                      AND (
                          (processing_status = 'pending' AND available_at <= :now)
                          OR (processing_status = 'processing' AND lease_until <= :now)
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
                "now": now,
                "max_attempts": max_attempts,
            },
        )
        row = result.mappings().first()
        return dict(row) if row is not None else None

    async def mark_failed(
        self,
        *,
        event_id: str,
        lease_token: str,
        tenant_id: str,
        error: str,
        max_attempts: int = 8,
        backoff_seconds: int = 30,
        auto_commit: bool = True,
    ) -> bool:
        """Release lease on failure with retry backoff, or dead-letter at max_attempts."""
        now = utc_now()
        next_available = now + timedelta(seconds=max(1, backoff_seconds))

        result = await self.session.execute(
            text("""
                UPDATE webhook_inbox
                SET processing_status = CASE
                        WHEN attempts >= :max_attempts THEN 'dead'
                        ELSE 'pending'
                    END,
                    available_at = :next_available,
                    lease_token = NULL,
                    lease_until = NULL,
                    last_error = :last_error
                WHERE event_id = :event_id
                  AND tenant_id = :tenant_id
                  AND processing_status = 'processing'
                  AND lease_token = :lease_token
                RETURNING event_id
            """),
            {
                "event_id": event_id,
                "tenant_id": tenant_id,
                "lease_token": lease_token,
                "max_attempts": max_attempts,
                "next_available": next_available,
                "last_error": error[:1000],
            },
        )
        updated = result.mappings().first() is not None
        if auto_commit:
            await self.session.commit()
        return updated

    async def complete_with_outbox(
        self,
        *,
        event_id: str,
        lease_token: str,
        tenant_id: str,
        aggregate_id: str,
        event_type: str,
        outbox_payload: dict[str, Any],
        aggregate_type: str = "provider_task",
        schema_version: int = 1,
        max_attempts: int = 8,
        auto_commit: bool = True,
    ) -> bool:
        """ATOMIC Inbox → Outbox transaction in PostgreSQL."""
        now = utc_now()
        message_id = str(uuid.uuid4())
        body = canonical_payload(outbox_payload)
        digest = hashlib.sha256(body.encode("utf-8")).hexdigest()

        try:
            inbox_result = await self.session.execute(
                text("""
                    UPDATE webhook_inbox
                    SET processing_status = 'processed',
                        processed_at = :now,
                        lease_token = NULL,
                        lease_until = NULL,
                        last_error = NULL
                    WHERE event_id = :event_id
                      AND tenant_id = :tenant_id
                      AND processing_status = 'processing'
                      AND lease_token = :lease_token
                      AND lease_until > :now
                    RETURNING event_id
                """),
                {
                    "now": now,
                    "event_id": event_id,
                    "tenant_id": tenant_id,
                    "lease_token": lease_token,
                },
            )
            if inbox_result.mappings().first() is None:
                if auto_commit:
                    await self.session.rollback()
                return False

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
                        :event_type, :schema_version,
                        :payload_json, :payload_sha256,
                        'pending', 0, :max_attempts,
                        :now, :now
                    )
                """),
                {
                    "message_id": message_id,
                    "tenant_id": tenant_id,
                    "aggregate_type": aggregate_type,
                    "aggregate_id": aggregate_id,
                    "event_type": event_type,
                    "schema_version": schema_version,
                    "payload_json": body,
                    "payload_sha256": digest,
                    "max_attempts": max_attempts,
                    "now": now,
                },
            )
            if auto_commit:
                await self.session.commit()
            return True
        except Exception:
            if auto_commit:
                await self.session.rollback()
            raise
