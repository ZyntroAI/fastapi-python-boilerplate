from __future__ import annotations
from dataclasses import dataclass
from typing import List
from app.self_improving.improvement_candidate import ImprovementCandidate


@dataclass(frozen=True)
class SelfImprovementReport:
    report_id: str
    generated_candidates: List[ImprovementCandidate]
    promoted_candidate_ids: List[str]
