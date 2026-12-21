from __future__ import annotations
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ModalArtifact:
    artifact_id: str
    modality: str # text, image, audio, video
    mime_type: str
    storage_reference: str
    preview_sandbox_reference: Optional[str]
