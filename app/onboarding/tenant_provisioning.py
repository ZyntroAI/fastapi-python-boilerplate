from __future__ import annotations
import uuid
from datetime import datetime, timezone
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


def utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


async def provision_tenant(
    session: AsyncSession,
    *,
    tenant_name: str,
) -> str:
    tenant_id = str(uuid.uuid4())
    now = utc_iso()
    await session.execute(
        text("""
            INSERT INTO tenants (id, name, created_at)
            VALUES (:tenant_id, :tenant_name, :now)
        """),
        {
            "tenant_id": tenant_id,
            "tenant_name": tenant_name,
            "now": now,
        },
    )
    await session.commit()
    return tenant_id
