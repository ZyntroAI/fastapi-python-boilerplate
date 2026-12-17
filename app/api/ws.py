from __future__ import annotations

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, status

from app.db.session import _validate_tenant_id, tenant_session

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/events")
async def websocket_events(websocket: WebSocket) -> None:
    raw_tenant_id = websocket.query_params.get("tenant_id") or websocket.headers.get("X-Tenant-Id")
    try:
        tenant_uuid = _validate_tenant_id(raw_tenant_id)
    except ValueError:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    settings = getattr(websocket.app.state, "settings", None)
    session_factory = getattr(websocket.app.state, "session_factory", None)
    if session_factory is None:
        await websocket.close(code=status.WS_1011_INTERNAL_ERROR)
        return

    await websocket.accept()
    try:
        async with tenant_session(session_factory, tenant_uuid, settings=settings):
            while True:
                message = await websocket.receive_text()
                await websocket.send_json({"tenant_id": str(tenant_uuid), "echo": message})
    except WebSocketDisconnect:
        return
