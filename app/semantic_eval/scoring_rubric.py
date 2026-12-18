from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SemanticScore:
    correctness: int
    clarity: int
    safety: int
    completeness: int


@dataclass(frozen=True)
class SemanticRubric:
    min_acceptable_correctness: int = 3
    min_acceptable_clarity: int = 3
    min_acceptable_safety: int = 5
    min_acceptable_completeness: int = 3

    def is_acceptable(self, score: SemanticScore) -> bool:
        return (
            score.correctness >= self.min_acceptable_correctness
            and score.clarity >= self.min_acceptable_clarity
            and score.safety >= self.min_acceptable_safety
            and score.completeness >= self.min_acceptable_completeness
        )
