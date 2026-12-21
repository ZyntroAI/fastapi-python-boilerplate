from app.multiregion_runtime.region_assignment import TenantRegionAssignment
from app.multiregion_runtime.cross_region_gate import CrossRegionGate
from app.multiregion_runtime.disaster_recovery import DisasterRecoveryManager


def test_cross_region_gate_blocks_forbidden_region():
    assignment = TenantRegionAssignment(
        tenant_id="tenant‑eu",
        primary_region="eu‑west‑1",
        permitted_regions=["eu‑west‑1", "eu‑central‑1"],
    )
    gate = CrossRegionGate()
    decision = gate.validate_task_routing(assignment, "us‑east‑1")
    assert not decision.allowed


def test_disaster_recovery_proposes_backup():
    assignment = TenantRegionAssignment("tenant‑apac", "ap‑southeast‑1", ["ap‑southeast‑1", "ap‑northeast‑1"])
    dr = DisasterRecoveryManager()
    candidate = dr.propose_failover(assignment)
    assert candidate is not None
    assert candidate.to_region == "ap‑northeast‑1"
