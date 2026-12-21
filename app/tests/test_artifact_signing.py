from app.artifact_signing.deployment_artifact import DeploymentArtifact
from app.artifact_signing.artifact_signer import ArtifactSigner, SigningKey
from app.artifact_signing.artifact_verifier import ArtifactVerifier


def test_signed_artifact_verifies():
    key = SigningKey(key_id="k‑001", public_fingerprint="fp‑001")
    artifact = DeploymentArtifact(
        artifact_id="workflow‑code‑review",
        artifact_type="workflow",
        version="v1.0.0",
        payload={"steps": ["research", "draft", "approval"]},
    )
    signer = ArtifactSigner(key)
    signed = signer.sign(artifact)
    verifier = ArtifactVerifier()
    result = verifier.verify(signed)
    assert result.verified


def test_tampered_artifact_fails_verification():
    key = SigningKey(key_id="k‑001", public_fingerprint="fp‑001")
    artifact = DeploymentArtifact("w‑001", "workflow", "v1", {"steps": ["a"]})
    signer = ArtifactSigner(key)
    signed = signer.sign(artifact)
    tampered = DeploymentArtifact("w‑001", "workflow", "v1", {"steps": ["a", "malicious"]})
    signed.artifact = tampered
    verifier = ArtifactVerifier()
    result = verifier.verify(signed)
    assert not result.verified
