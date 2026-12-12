from __future__ import annotations
from datetime import datetime, timezone, timedelta
from typing import Dict, Any
from app.retention.retention_rules import RetentionPolicy, RetentionDecision


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def evaluate_retention(
    record_created_at: str,
    policy: RetentionPolicy,
) -> RetentionDecision:
    created = datetime.fromisoformat(record_created_at)
    age_days = (utc_now() - created).days

    if age_days > policy.raw_data_retention_days:
        return RetentionDecision(
            action="redact",
            preserve_replay_trace=True,
        )

    if age_days > policy.anonymized_trace_retention_days:
        return RetentionDecision(
            action="archive",
            preserve_replay_trace=False,
        )

    return RetentionDecision(
        action="keep",
        preserve_replay_trace=True,
    )
