from __future__ import annotations
from dataclasses import dataclass
from app.root_cause.failure_classifier import FailureClassification


@dataclass(frozen=True)
class RootCauseReport:
    task_id: str
    classification: FailureClassification
    supporting_evidence: list[str]
