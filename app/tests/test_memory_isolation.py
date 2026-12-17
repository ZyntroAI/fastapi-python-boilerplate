from app.memory.memory_store import MemoryStore
from app.memory.isolation_gate import MemoryIsolationGate


def test_cannot_read_another_tenant_private_memory():
    store = MemoryStore()
    gate = MemoryIsolationGate(store)

    store.write(
        memory_id="mem-001",
        tenant_id="tenant‑alpha",
        memory_zone="tenant_private",
        key="project_notes",
        value={"secret": "alpha private note"},
    )

    rec = store.read("mem-001")
    decision = gate.check_access(
        requesting_tenant_id="tenant‑beta",
        target_record=rec,
        is_write=False,
    )
    assert not decision.allowed


def test_global_shared_write_requires_approval():
    store = MemoryStore()
    gate = MemoryIsolationGate(store)

    store.write(
        memory_id="mem-002",
        tenant_id=None,
        memory_zone="global_shared",
        key="public_standards",
        value={"version": "v1"},
    )

    rec = store.read("mem-002")
    decision = gate.check_access(
        requesting_tenant_id="tenant‑alpha",
        target_record=rec,
        is_write=True,
    )
    assert decision.requires_governance_approval
    assert not decision.allowed
