from app.sandbox.simulated_tool_store import SimulatedToolStore
from app.sandbox.sandbox_executor import SandboxExecutor
from app.sandbox.sandbox_approval import SandboxApprovalStore


def test_sandbox_returns_simulated_result():
    store = SimulatedToolStore()
    store.register_simulation(
        "github.delete_repository",
        result={"simulated_deletion": "repo demo/repo would be deleted"},
        description="simulated destructive delete",
    )
    executor = SandboxExecutor(store)
    outcome = executor.run_sandbox("github.delete_repository", {"repo": "demo/repo"})
    assert outcome.sandbox_executed
    assert outcome.safe_to_proceed


def test_approval_request_lifecycle():
    approval_store = SandboxApprovalStore()
    req_id = approval_store.create_request(
        tool_name="github.delete_repository",
        arguments={"repo": "demo/repo"},
        sandbox_result={"simulated_deletion": "repo demo/repo would be deleted"},
    )
    approval_store.resolve_request(req_id, approved=True)
    resolved = approval_store.requests[req_id]
    assert resolved.status == "approved"
