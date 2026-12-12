from app.retention.retention_rules import RetentionPolicy
from app.retention.data_redactor import redact_pii, anonymize_trace
from app.retention.retention_worker import evaluate_retention


def test_pii_is_redacted():
    raw = {"email": "user@example.com", "task": "summarize document"}
    cleaned = redact_pii(raw)
    assert cleaned["email"] == "[REDACTED]"
    assert cleaned["task"] == "summarize document"


def test_old_raw_data_gets_redacted():
    policy = RetentionPolicy(
        tenant_id="tenant-alpha",
        raw_data_retention_days=30,
        anonymized_trace_retention_days=365,
    )
    decision = evaluate_retention(
        record_created_at="2026-11-01T00:00:00Z",
        policy=policy,
    )
    assert decision.action == "redact"
    assert decision.preserve_replay_trace
