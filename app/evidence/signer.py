
## 📄 `app/evidence/signer.py`
```python
from __future__ import annotations
import hashlib
from dataclasses import dataclass
from typing import Dict, Any
import json


@dataclass(frozen=True)
class SignedEvidence:
    bundle: Dict[str, Any]
    signature_sha256: str


def create_signature(payload: Dict[str, Any]) -> str:
    canonical = json.dumps(payload, sort_keys=True).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def sign_bundle(bundle: Dict[str, Any]) -> SignedEvidence:
    sig = create_signature(bundle)
    return SignedEvidence(bundle=bundle, signature_sha256=sig)


def verify_bundle(bundle: Dict[str, Any], signature: str) -> bool:
    return create_signature(bundle) == signature
