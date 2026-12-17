from __future__ import annotations
from dataclasses import dataclass
from app.zk_verification.merkle_manifest import MerkleManifest


@dataclass(frozen=True)
class ZKEvidenceProof:
    manifest_id: str
    root_hash: str
    public_metadata: Dict[str, Any]


class ZKProofGenerator:
    def generate_proof(self, manifest: MerkleManifest, public_metadata: Dict[str, Any]) -> ZKEvidenceProof:
        return ZKEvidenceProof(
            manifest_id=manifest.manifest_id,
            root_hash=manifest.root_hash,
            public_metadata=public_metadata,
        )
