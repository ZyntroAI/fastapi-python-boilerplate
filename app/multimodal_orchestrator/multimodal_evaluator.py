from __future__ import annotations
from dataclasses import dataclass
from app.multimodal_orchestrator.modal_artifact import ModalArtifact


@dataclass(frozen=True)
class MultiModalEvaluationResult:
    overall_score: float
    modality_scores: dict[str, float]


class MultiModalEvaluator:
    def evaluate(self, artifacts: list[ModalArtifact]) -> MultiModalEvaluationResult:
        """
        Real implementation sends each multi‑modal artifact to the appropriate
        judge‑model evaluator and returns separate per‑modality quality scores.
        """
        modality_scores: dict[str, float] = {}
        for art in artifacts:
            modality_scores[art.modality] = 0.86
        return MultiModalEvaluationResult(
            overall_score=0.86,
            modality_scores=modality_scores,
        )
