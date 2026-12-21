
## 📄 `app/artifact_signing/artifact_signer.py`
```python
from __future__ import annotations
import hashlib
import json
from dataclasses import dataclass
from app.artifact_signing.deployment_artifact import DeploymentArtifact, SignedArtifact


@dataclass(frozen=True)
class SigningKey:
    key_id: str
    public_fingerprint: str


class ArtifactSigner:
    def __init__(self, signing_key: SigningKey):
        self.signing_key = signing_key

    def sign(self, artifact: DeploymentArtifact) -> SignedArtifact:
        canonical = json.dumps(
            {
                "artifact_id": artifact.artifact_id,
                "artifact_type": artifact.artifact_type,
                "version": artifact.version,
                "payload": artifact.payload,
            },
            sort_keys=True,
        ).encode("utf-8")
        signature = hashlib.sha256(canonical).hexdigest()
        return SignedArtifact(artifact=artifact, signature=signature)
