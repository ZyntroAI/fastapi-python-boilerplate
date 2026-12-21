from __future__ import annotations
import hashlib
import json
from dataclasses import dataclass
from app.artifact_signing.deployment_artifact import DeploymentArtifact, SignedArtifact


@dataclass(frozen=True)
class VerificationResult:
    verified: bool
    message: str


class ArtifactVerifier:
    def verify(self, signed: SignedArtifact) -> VerificationResult:
        canonical = json.dumps(
            {
                "artifact_id": signed.artifact.artifact_id,
                "artifact_type": signed.artifact.artifact_type,
                "version": signed.artifact.version,
                "payload": signed.artifact.payload,
            },
            sort_keys=True,
        ).encode("utf-8")
        computed = hashlib.sha256(canonical).hexdigest()
        if computed == signed.signature:
            return VerificationResult(verified=True, message="artifact_signature_valid")
        return VerificationResult(verified=False, message="artifact_has_been_tampered_with")
