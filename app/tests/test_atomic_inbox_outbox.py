import pytest
from pathlib import Path
import sqlite3

from app.runtime.webhook_repository import WebhookRepository
from app.runtime.outbox_repository import OutboxRepository


@pytest.fixture
def setup_schema(tmp_path: Path):
    db_path = str(tmp_path / "atomic_test.db")
    conn = sqlite3.connect(db_path)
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
    """)
    conn.close()
    return db_path


def test_complete_with_outbox_atomically(setup_schema):
    inbox_repo = WebhookRepository(setup_schema)
    outbox_repo = OutboxRepository(setup_schema)

    # Step 1: Store webhook event
    inbox_repo.ingest(
        event_id="evt-atomic-001",
        provider="manus",
        event_type="task_created",
        provider_task_id="manus-task-123",
        raw_body=b'{"test": true}',
        signature_verified=True,
    )

    # Step 2: Claim it
    claimed = inbox_repo.claim()
    assert claimed is not None
    assert claimed["event_id"] == "evt-atomic-001"
    lease_token = claimed["lease_token"]

    # Step 3: Complete → should create outbox AND mark inbox processed
    success = inbox_repo.complete_with_outbox(
        event_id="evt-atomic-001",
        lease_token=lease_token,
        aggregate_id="manus-task-123",
        event_type="provider.reconciliation.requested",
        outbox_payload={
            "provider": "manus",
            "provider_task_id": "manus-task-123",
            "reason": "webhook_received",
        },
    )

    assert success is True

    # Verify both sides updated
    updated_inbox = inbox_repo.get_event("evt-atomic-001")
    assert updated_inbox["processing_status"] == "processed"

    # Outbox message exists
    db = sqlite3.connect(setup_schema)
    cursor = db.execute(
        "SELECT COUNT(*) FROM outbox_messages WHERE aggregate_id = ?",
        ("manus-task-123",),
    )
    count = cursor.fetchone()[0]
    assert count == 1
    db.close()
