# tests/test_crash_recovery.py
"""
These tests validate the core crash-recovery guarantees of Sprint 3.2
"""
from pathlib import Path
import sqlite3
import pytest

from app.runtime.webhook_repository import WebhookRepository
from app.runtime.outbox_repository import OutboxRepository
from app.runtime.outbox_consumer import OutboxConsumer


@pytest.fixture
def crash_test_db(tmp_path: Path):
    path = str(tmp_path / "crash_recovery.db")
    conn = sqlite3.connect(path)
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS webhook_inbox (
            event_id TEXT PRIMARY KEY,
            provider TEXT NOT NULL,
            event_type TEXT NOT NULL,
            provider_task_id TEXT,
            payload_json TEXT NOT NULL,
            payload_sha256 TEXT NOT NULL,
            signature_verified INTEGER NOT NULL,
            processing_status TEXT NOT NULL DEFAULT 'pending',
            attempts INTEGER NOT NULL,
            available_at TEXT NOT NULL,
            lease_token TEXT,
            lease_until TEXT,
            received_at TEXT NOT NULL,
            processed_at TEXT,
            last_error TEXT
        );
        CREATE TABLE IF NOT EXISTS outbox_messages (
            message_id TEXT PRIMARY KEY,
            tenant_id TEXT,
            aggregate_type TEXT NOT NULL,
            aggregate_id TEXT NOT NULL,
            event_type TEXT NOT NULL,
            schema_version INTEGER NOT NULL DEFAULT 1,
            payload_json TEXT NOT NULL,
            payload_sha256 TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            attempts INTEGER NOT NULL DEFAULT 0,
            max_attempts INTEGER NOT NULL DEFAULT 8,
            available_at TEXT NOT NULL,
            lease_token TEXT,
            lease_until TEXT,
            created_at TEXT NOT NULL,
            published_at TEXT,
            last_error TEXT
        );
        CREATE TABLE IF NOT EXISTS processed_messages (
            consumer_name TEXT NOT NULL,
            message_id TEXT NOT NULL,
            processed_at TEXT NOT NULL,
            PRIMARY KEY(consumer_name, message_id)
        );
        CREATE TABLE IF NOT EXISTS reconciliation_jobs (
            job_id TEXT PRIMARY KEY,
            provider TEXT NOT NULL,
            provider_task_id TEXT NOT NULL,
            reason TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            available_at TEXT NOT NULL,
            attempts INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            completed_at TEXT
        );
    """)
    conn.close()
    return path


def test_crash_before_commit_leaves_inbox_retryable(crash_test_db):
    """
    Scenario: Worker starts processing inbox, then crashes BEFORE running complete_with_outbox()
    Expected: Inbox remains in processing, lease expires, another worker can reclaim it
    """
    inbox = WebhookRepository(crash_test_db)
    inbox.ingest(
        event_id="evt-crash-01",
        provider="manus",
        event_type="task_stopped",
        provider_task_id="manus-999",
        raw_body=b'{}',
        signature_verified=True
    )
    claimed = inbox.claim(lease_seconds=1)
    assert claimed is not None
    # SIMULATE CRASH: we NEVER call complete_with_outbox()
    # After lease expiry, recover_expired() should unlock it
    import time
    time.sleep(1.2)
    recovered = inbox.recover_expired()
    assert recovered == 1
    reclaimed = inbox.claim()
    assert reclaimed is not None


def test_duplicate_outbox_delivery_does_not_duplicate_job(crash_test_db):
    """
    Scenario: Outbox message is delivered twice (at-least-once delivery)
    Expected: reconciliation job is only created ONCE
    """
    consumer = OutboxConsumer(crash_test_db)
    message = {
        "message_id": "msg-dup-001",
        "payload_json": '{"provider":"manus","provider_task_id":"manus-777","reason":"webhook"}'
    }
    first = consumer.consume_reconciliation(message)
    second = consumer.consume_reconciliation(message)
    assert first == "processed"
    assert second == "duplicate"

    conn = sqlite3.connect(crash_test_db)
    count = conn.execute("SELECT COUNT(*) FROM reconciliation_jobs").fetchone()[0]
    assert count == 1
    conn.close()
