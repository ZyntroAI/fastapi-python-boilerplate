
## 📄 `tests/test_federated_network.py`
```python
from app.federated_network.federated_request import FederatedAgentRequest
from app.federated_network.collaboration_gate import FederatedCollaborationGate


def test_anonymized_request_is_allowed():
    req = FederatedAgentRequest(
        request_id="fed‑001",
        requesting_organization_id="org‑a",
        target_organization_id="org‑b",
        task_type="document_summarization",
        anonymized_payload={"document_length": "medium"},
        status="pending_approval",
    )
    gate = FederatedCollaborationGate()
    decision = gate.evaluate(req)
    assert decision.allowed


def test_non_anonymized_payload_is_blocked():
    req = FederatedAgentRequest(
        request_id="fed‑002",
        requesting_organization_id="org‑x",
        target_organization_id="org‑y",
        task_type="analysis",
        anonymized_payload={},
        status="pending_approval",
    )
    gate = FederatedCollaborationGate()
    decision = gate.evaluate(req)
    assert not decision.allowed
