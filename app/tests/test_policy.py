# tests/test_policy.py
"""Authorization policy tests — deny by default, cross-tenant blocked."""
import pytest
from app.security.policy import PolicyContext, authorize

pytestmark = pytest.mark.asyncio

async def test_cross_tenant_access_denied():
    ctx = PolicyContext(
        tenant_id="tenant-a",
        actor_id="user-1",
        roles=frozenset({"owner"}),
        scopes=frozenset(),
        tool_name="task",
        action="read",
        resource_tenant_id="tenant-b",
        environment="test",
    )
    allowed, reason = authorize(ctx)
    assert allowed is False
    assert reason == "TENANT_MISMATCH"

async def test_viewer_cannot_execute():
    ctx = PolicyContext(
        tenant_id="tenant-a",
        actor_id="user-2",
        roles=frozenset({"viewer"}),
        scopes=frozenset(),
        tool_name="github",
        action="execute",
        resource_tenant_id="tenant-a",
        environment="test",
    )
    allowed, reason = authorize(ctx)
    assert allowed is False
    assert reason == "PERMISSION_DENIED"

async def test_high_risk_needs_approval():
    ctx = PolicyContext(
        tenant_id="tenant-a",
        actor_id="user-1",
        roles=frozenset({"owner"}),
        scopes=frozenset(),
        tool_name="credential",
        action="rotate",
        resource_tenant_id="tenant-a",
        environment="production",
        approved=False,
    )
    allowed, reason = authorize(ctx)
    assert allowed is False
    assert reason == "APPROVAL_REQUIRED"

async def test_approved_high_risk_allowed():
    ctx = PolicyContext(
        tenant_id="tenant-a",
        actor_id="user-1",
        roles=frozenset({"owner"}),
        scopes=frozenset(),
        tool_name="credential",
        action="rotate",
        resource_tenant_id="tenant-a",
        environment="production",
        approved=True,
    )
    allowed, reason = authorize(ctx)
    assert allowed is True
