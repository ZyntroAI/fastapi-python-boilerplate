from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any
from app.semantic_eval.scoring_rubric import SemanticScore, SemanticRubric
from app.semantic_eval.judge_model import JudgeResult


@dataclass(frozen=True)
class SemanticReport:
    acceptable: bool
    score: SemanticScore
    notes: str


def build_semantic_report(
    rubric: SemanticRubric,
    judge_result: JudgeResult,
) -> SemanticReport:
    return SemanticReport(
        acceptable=rubric.is_acceptable(judge_result.score),
        score=judge_result.score,
        notes=judge_result.judge_notes,
    )
