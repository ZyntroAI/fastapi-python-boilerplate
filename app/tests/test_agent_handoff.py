from app.handoff.handoff_package import HandoffPackage
from app.handoff.handoff_gate import HandoffGate
from app.handoff.handoff_store import HandoffStore


def test_cannot_handoff_to_same_agent():
    package = HandoffPackage(
        task_id="task-001",
        from_agent_id="agent-a",
        to_agent_id="agent-a",
        event_journal=[{"event": "start"}],
        memory_snapshot={},
        pending_approvals=[],
        sandbox_previews=[],
        handoff_notes="",
    )
    gate = HandoffGate()
    decision = gate.validate(package)
    assert not decision.allowed


def test_handoff_store_lifecycle():
    store = HandoffStore()
    package = HandoffPackage(
        task_id="task-002",
        from_agent_id="agent-a",
        to_agent_id="agent-b",
        event_journal=[{"event": "start"}],
        memory_snapshot={},
        pending_approvals=[],
        sandbox_previews=[],
        handoff_notes="hand over to specialist agent",
    )
    handoff_id = store.create(package)
    store.mark_received(handoff_id)
    stored = store.get(handoff_id)
    assert stored.status == "received"
