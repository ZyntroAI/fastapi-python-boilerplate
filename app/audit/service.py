# app/audit/service.py
"""
Every authorization decision (allow AND deny) is logged.
Runtime role: INSERT + SELECT only — NO UPDATE/DELETE.
"""
from __future__ import annotations
from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.asyncio import AsyncSession

async def record_audit(
    ctx: "PolicyContext",
    decision: str,
    reason: str,
    session: AsyncSession | None = None,
    **kwargs,
) -> None:
    """Append immutable audit record — never update or delete."""
    from sqlalchemy import text

    event_id = uuid4()
    now = datetime.now(timezone.utc)

    details = {
        "roles": list(ctx.roles),
        "scopes": list(ctx.scopes),
        "environment": ctx.environment,
        "approved": ctx.approved,
        **kwargs,
    }

    if session:
        await session.execute(
            text("""
                INSERT INTO audit_events (
                    id, tenant_id, actor_id, actor_type,
                    action, resource_type, resource_id,
                    decision, reason_code, details,
                    correlation_id, created_at
                ) VALUES (
                    :id, :tenant_id, :actor_id, :actor_type,
                    :action, :resource_type, :resource_id,
                    :decision, :reason_code, :details::jsonb,
                    :correlation_id, :created_at
                )
            """),
            {
                "id": str(event_id),
                "tenant_id": ctx.tenant_id,
                "actor_id": ctx.actor_id,
                "actor_type": "agent" if ctx.agent_id else "user",
                "action": f"{ctx.tool_name}.{ctx.action}",
                "resource_type": "task",
                "resource_id": ctx.resource_tenant_id,
                "decision": decision,
                "reason_code": reason,
                "details": details,
                "correlation_id": getattr(ctx, "correlation_id", None),
                "created_at": now,
            },
        )
