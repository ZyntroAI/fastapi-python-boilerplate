## 📄 `app/multimodal_orchestrator/modal_router.py`
from __future__ import annotations
from dataclasses import dataclass
from app.multimodal_orchestrator.modal_artifact import ModalArtifact


@dataclass(frozen=True)
class ModalRoutingDecision:
    selected_provider: str
    reason: str


class ModalRouter:
    def route(self, artifact: ModalArtifact) -> ModalRoutingDecision:
        if artifact.modality == "image":
            return ModalRoutingDecision(
                selected_provider="vision‑provider",
                reason="specialized vision model selected for image artifact",
            )
        if artifact.modality == "audio":
            return ModalRoutingDecision(
                selected_provider="speech‑provider",
                reason="specialized speech model selected for audio artifact",
            )
        return ModalRoutingDecision(
            selected_provider="text‑provider",
            reason="general text provider selected",
        )
