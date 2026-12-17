from app.runtime.webhook_inbox import WebhookInboxRepository


def test_ingest_webhook():
    inbox = WebhookInboxRepository(":memory:")
    res = inbox.ingest(
        event_id="evt-001",
        provider="manus",
        event_type="task_updated",
        provider_task_id="manus-1001",
        raw_body=b'{"status":"succeeded"}',
        signature_verified=True,
    )
    assert res == "stored"


def test_duplicate_webhook_is_ignored():
    inbox = WebhookInboxRepository(":memory:")
    inbox.ingest(
        event_id="evt-002",
        provider="manus",
        event_type="task_updated",
        provider_task_id="manus-1002",
        raw_body=b'{}',
        signature_verified=True,
    )
    res = inbox.ingest(
        event_id="evt-002",
        provider="manus",
        event_type="task_updated",
        provider_task_id="manus-1002",
        raw_body=b'{}',
        signature_verified=True,
    )
    assert res == "duplicate_ignored"
