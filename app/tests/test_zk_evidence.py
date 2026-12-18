from app.zk_verification.merkle_manifest import build_merkle_manifest
from app.zk_verification.zk_proof_generator import ZKProofGenerator
from app.zk_verification.auditor_verifier import AuditorVerifier


def test_merkle_root_changes_when_content_changes():
    original = {
        "journal": {"event": "task_started"},
        "approval": {"status": "pending"},
    }
    altered = {
        "journal": {"event": "task_started"},
        "approval": {"status": "approved"},
    }
    manifest1 = build_merkle_manifest(original)
    manifest2 = build_merkle_manifest(altered)
    assert manifest1.root_hash != manifest2.root_hash


def test_auditor_can_verify_integrity_without_reading_data():
    content = {"private_notes": "tenant internal confidential information"}
    manifest = build_merkle_manifest(content)
    generator = ZKProofGenerator()
    proof = generator.generate_proof(manifest, public_metadata={"task_type": "documentation"})
    verifier = AuditorVerifier()
    result = verifier.verify(proof, manifest)
    assert result.verified
