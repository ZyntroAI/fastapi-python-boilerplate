from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any


@dataclass(frozen=True)
class DeploymentArtifact:
    artifact_id: str
    artifact_type: str  # skill, workflow, mcp_plugin, prompt_bundle
    version: str
    payload: Dict[str, Any]


@dataclass(frozen=True)
class SignedArtifact:
    artifact: DeploymentArtifact
    signature: str
