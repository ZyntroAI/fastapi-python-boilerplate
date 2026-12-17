from app.tool_portal.request_store import ToolRequestStore
from app.tool_portal.request_reviewer import ToolRequestReviewer


def test_create_pending_request():
    store = ToolRequestStore()
    req_id = store.create(
        tenant_id="tenant‑alpha",
        requesting_user_id="user‑01",
        tool_name="github.commit",
        justification="We need to save generated documentation to our repo",
    )
    req = store.get(req_id)
    assert req.status == "pending"


def test_reviewer_can_approve_or_restrict():
    store = ToolRequestStore()
    reviewer = ToolRequestReviewer()
    req_id = store.create("tenant‑beta", "user‑02", "github.delete_repository", "mistake prevention demo")
    store.apply_review(req_id, reviewer.restrict("Requires human sandbox preview approval for every destructive call"))
    req = store.get(req_id)
    assert req.status == "restricted"
