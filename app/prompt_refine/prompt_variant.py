from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class PromptVariant:
    variant_id: str
    base_prompt_id: str
    text: str
@dataclass(frozen=True)
class VariantTestResult:
variant: PromptVariant
average_quality_score: float
regression_failure_count: int
