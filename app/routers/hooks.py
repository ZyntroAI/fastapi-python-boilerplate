"""Webhook router with outbox persistence (next step #7).

Mount in main.py:
    from routers.hooks import router as hooks_router
    app.include_router(hooks_router)

The HMAC middleware has already verified the request, so this handler only
persists and dispatches.
"""

import logging

from fastapi import APIRouter, HTTPException, Request

from db.outbox import HookEvent, event_store
from hooks.registry import dispatch

logger = logging.getLogger("hooks")
router = APIRouter(prefix="/hooks", tags=["hooks"])


@router.post("/{event}")
async def receive_hook(event: str, request: Request):
    payload = getattr(request.state, "hook_payload", None)
    if payload is None:
        raise HTTPException(status_code=400, detail="hook_payload_missing")

    idempotency_key = request.headers.get("X-Idempotency-Key")

    # 1. Persist first (outbox), then process.
    hook_event = HookEvent(
        event=event, payload=payload, idempotency_key=idempotency_key
    )
    await event_store.save(hook_event)

    # 2. Run every registered handler for this event.
    results = await dispatch(event, payload, request)
    await event_store.mark_processed(hook_event)

    event_for_log = event.replace("\r", "").replace("\n", "")
    logger.info("hook %s processed by %d handler(s)", event_for_log, len(results))
    return {"received": event, "handlers_run": len(results)}
