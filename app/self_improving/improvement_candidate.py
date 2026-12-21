from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any


@dataclass(frozen=True)
class ImprovementCandidate:
    candidate_id: str
    improvement_type: str  # workflow, prompt, routing, prefetch
    baseline_reference: str
    proposed_change: Dict[str, Any]
