from app.quarantine.quarantine_gate import QuarantineGate
from app.quarantine.quarantine_store import QuarantineStore


def test_quarantined_task_cannot_continue_execution():
    store = QuarantineStore()
    quarantine_id = store.create(
        task_id="task‑001",
        tenant_id="tenant‑alpha",
        reason="suspicious_tool_call",
        evidence_snapshot={"journal": []},
    )
    rec = store.get_by_task("task‑001")
    gate = QuarantineGate()
    decision = gate.check_task_execution(rec)
    assert not decision.allowed


def test_update_quarantine_status():
    store = QuarantineStore()
    quarantine_id = store.create(
        task_id="task‑002",
        tenant_id="tenant‑beta",
        reason="potential_data_exfiltration",
        evidence_snapshot={"journal": []},
    )
    store.update_status(quarantine_id, "released", "review_complete, no malicious activity found")
    rec = store.get_by_task("task‑002")
    assert rec.status == "released"
