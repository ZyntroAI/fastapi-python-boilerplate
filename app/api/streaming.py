from __future__ import annotations

import json
from collections.abc import AsyncIterator

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.api.deps import CurrentPrincipal

router = APIRouter(prefix="/stream", tags=["streaming"])


async def _event_stream(tenant_id: str) -> AsyncIterator[str]:
    payload = {"tenant_id": tenant_id, "status": "ready"}
    yield f"event: status\ndata: {json.dumps(payload)}\n\n"


@router.get("/events")
async def stream_events(principal: CurrentPrincipal) -> StreamingResponse:
    return StreamingResponse(
        _event_stream(str(principal.tenant_id)),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
