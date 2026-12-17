
## 📄 `app/root_cause/analyzer.py`
```python
from __future__ import annotations
from typing import Dict, Any, List
from app.root_cause.failure_classifier import FailureClassification
from app.root_cause.root_cause_report import RootCauseReport


class FailureAnalyzer:
    def analyze(self, task_id: str, journal: List[Dict[str, Any]]) -> RootCauseReport:
        evidence: List[str] = []
        category = "unknown"
        confidence = 0.3
        suggested_action = "review_full journal manually"

        for event in journal:
            payload = event.get("payload", {})
            message = str(payload.get("message", "")).lower()
            evidence.append(event["event_type"])

            if "schema" in message or "invalid argument" in message:
                category = "tool_schema_error"
                confidence = 0.9
                suggested_action = "update tool input schema or agent prompt"
                break

            if "permission denied" in message or "forbidden" in message:
                category = "permission_gap"
                confidence = 0.95
                suggested_action = "review tenant tool permission matrix"
                break

            if "timeout" in message or "503" in message:
                category = "provider_outage"
                confidence = 0.85
                suggested_action = "check provider health and consider fallback routing"
                break

            if "budget" in message or "quota" in message:
                category = "budget_exhaustion"
                confidence = 0.9
                suggested_action = "increase tenant budget or split expensive task"
                break

        return RootCauseReport(
            task_id=task_id,
            classification=FailureClassification(
                category=category,
                confidence=confidence,
                suggested_action=suggested_action,
            ),
            supporting_evidence=evidence,
        )
