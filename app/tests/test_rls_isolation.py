# tests/test_rls_isolation.py
"""
Critical isolation tests — MUST run against real PostgreSQL.
SQLite cannot simulate RLS.
"""
import pytest
from uuid import UUID
from sqlalchemy import text

pytestmark = pytest.mark.asyncio

async def test_cross_tenant_read_isolated(session_factory, tenant_a, tenant_b, sample_task_tenant_a):
    """Tenant B must never see Tenant A's tasks."""
    from app.tenancy.db import tenant_session

    async with tenant_session(session_factory, tenant_a.id) as session:
        result = await session.execute(text("SELECT id FROM execution_tasks"))
        assert result.scalars().all() == [sample_task_tenant_a.id]

    async with tenant_session(session_factory, tenant_b.id) as session:
        result = await session.execute(text("SELECT id FROM execution_tasks"))
        assert result.scalars().all() == []

async def test_connection_pool_no_leakage(session_factory, tenant_a, tenant_b):
    """Tenant context must not leak across transactions on the same connection."""
    from app.tenancy.db import tenant_session

    used_connection_id = None
    async with tenant_session(session_factory, tenant_a.id) as session_a:
        used_connection_id = id(await session_a.connection())
        await session_a.execute(text("SELECT 1"))

    # Reuse the same underlying connection
    async with tenant_session(session_factory, tenant_b.id) as session_b:
        assert id(await session_b.connection()) == used_connection_id
        result = await session_b.execute(text("SELECT current_setting('app.tenant_id', true)"))
        tenant_b_context = result.scalar_one()
        assert tenant_b_context == str(tenant_b.id)

async def test_forged_tenant_id_ignored(client, verified_token):
    """Client-sent tenant_id must NEVER override token context."""
    response = await client.post(
        "/api/tasks/",
        headers={"Authorization": f"Bearer {verified_token}"},
        json={
            "tenant_id": "00000000-0000-0000-0000-000000000000",  # forged
            "tool_name": "github.read",
            "arguments": {"repo": "test"},
        },
    )
    # System MUST use token tenant_id, NOT request body
    assert response.status_code in [201, 403]
    if response.status_code == 201:
        task_id = response.json()["id"]
        get_resp = await client.get(f"/api/tasks/{task_id}", headers={"Authorization": f"Bearer {verified_token}"})
        assert get_resp.json()["tenant_id"] == verified_token["tenant_id"]

