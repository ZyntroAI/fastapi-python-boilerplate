from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class FailureClassification:
    category: str
    confidence: float
    suggested_action: str
