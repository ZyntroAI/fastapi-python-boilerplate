from __future__ import annotations
from dataclasses import dataclass
from typing import List
from app.prompt_refine.prompt_variant import VariantTestResult


@dataclass(frozen=True)
class RefinementReport:
    base_prompt_id: str
    candidates_tested: int
    best_candidate: VariantTestResult
    recommendation: str
