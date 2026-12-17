from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class PromptCandidate:
    candidate_id: str
    original_prompt: str
    refined_prompt: str
@dataclass(frozen=True)
class PromptTestResult:
candidate_id: str
average_quality_score: float
passed_regression_cases: int
total_regression_cases: int
