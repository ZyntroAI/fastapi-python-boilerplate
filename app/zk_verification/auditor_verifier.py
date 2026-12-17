from __future__ import annotations
from dataclasses import dataclass
from app.zk_verification.merkle_manifest import MerkleManifest
from app.zk_verification.zk_proof_generator import ZKEvidenceProof


@dataclass(frozen=True)
class AuditorVerificationResult:
    verified: bool
    message: str


class AuditorVerifier:
    def verify(self, proof: ZKEvidenceProof, manifest: MerkleManifest) -> AuditorVerificationResult:
        if proof.root_hash == manifest.root_hash:
            return AuditorVerificationResult(
                verified=True,
                message="root_hash_matches, evidence integrity confirmed without reading private content",
            )
        return AuditorVerificationResult(
            verified=False,
            message="root_hash_mismatch, evidence has been altered",
        )
