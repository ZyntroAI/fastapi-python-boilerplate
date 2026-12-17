from app.gateway.tool_registry import RegisteredTool
from app.gateway.validator import validate_tool_call, sanitize_secrets
from app.gateway.approval_router import make_gateway_decision


def test_sanitize_secret():
    raw = {"api_key": "sk-abc123xyz"}
    cleaned = sanitize_secrets(raw)
    assert cleaned["api_key"] == "[REDACTED]"


def test_missing_required_argument():
    tool = RegisteredTool(
        name="github.commit",
        description="Commit changes",
        input_schema={"message": {"required": True}},
        read_only=False,
        requires_approval=True,
    )
    result = validate_tool_call(tool, {})
    assert not result.valid


def test_high_risk_tool_requires_approval():
    tool = RegisteredTool(
        name="github.delete_repository",
        description="Delete repo",
        input_schema={"repo": {"required": True}},
        read_only=False,
        requires_approval=True,
    )
    validation = validate_tool_call(tool, {"repo": "demo/repo"})
    decision = make_gateway_decision(tool, validation)
    assert decision.send_for_approval
    assert not decision.execute_now
