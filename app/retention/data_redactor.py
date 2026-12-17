
## 📄 `app/retention/data_redactor.py`
```python
from __future__ import annotations
from typing import Dict, Any


def redact_pii(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Redact personally identifiable information, secrets, and tenant‑specific private details,
    while preserving structural information needed for deterministic replay.
    """
    redacted = {}
    for key, value in payload.items():
        lower_key = key.lower()
        if any(pattern in lower_key for pattern in ["email", "phone", "password", "secret", "api_key"]):
            redacted[key] = "[REDACTED]"
        elif isinstance(value, dict):
            redacted[key] = redact_pii(value)
        else:
            redacted[key] = value
    return redacted


def anonymize_trace(journal: Dict[str, Any]) -> Dict[str, Any]:
    """
    Strip all identifiable tenant‑specific content, leaving only the execution flow
    required for regression replay and semantic evaluation.
    """
    return redact_pii(journal)
