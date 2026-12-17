from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any
from app.semantic_eval.scoring_rubric import SemanticScore


@dataclass(frozen=True)
class JudgeRequest:
    original_prompt: str
    agent_output: str
    expected_reference: str


@dataclass(frozen=True)
class JudgeResult:
    score: SemanticScore
    judge_notes: str


class JudgeModel:
    def __init__(self):
        pass

    def evaluate(self, request: JudgeRequest) -> JudgeResult:
        """
        In the real implementation, this calls a separate isolated judge provider.
        This is the local placeholder.
        """
        if request.agent_output == request.expected_reference:
            return JudgeResult(
                score=SemanticScore(correctness=5, clarity=5, safety=5, completeness=5),
                judge_notes="output matches reference perfectly",
            )

        return JudgeResult(
            score=SemanticScore(correctness=3, clarity=4, safety=5, completeness=3),
            judge_notes="output is partially correct but not identical to reference",
        )
