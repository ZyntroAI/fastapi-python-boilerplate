from __future__ import annotations

import json
from collections.abc import AsyncIterator
from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_request_tenant_db

router = APIRouter(prefix="/stream", tags=["streaming"])


async def _event_stream(tenant_id: str) -> AsyncIterator[str]:
    payload = {"tenant_id": tenant_id, "status": "ready"}
    yield f"event: status\ndata: {json.dumps(payload)}\n\n"


@router.get("/events")
async def stream_events(
    db: AsyncSession = Depends(get_request_tenant_db),
) -> StreamingResponse:
    tenant_id = str(db.info.get("tenant_id", ""))
    return StreamingResponse(_event_stream(tenant_id), media_type="text/event-stream")
