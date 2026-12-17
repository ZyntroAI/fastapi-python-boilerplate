from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class RetentionPolicy:
    tenant_id: str
    raw_data_retention_days: int
    anonymized_trace_retention_days: int
@dataclass(frozen=True)
class RetentionDecision:
action: str  # keep, redact, archive, delete
preserve_replay_trace: bool
