"""Example hook: register handlers and let the route dispatch them.

A matching route in your API:

    from fastapi import APIRouter, Request
    from app.hooks.registry import dispatch

    router = APIRouter(prefix="/hooks")

    @router.post("/{event}")
    async def receive_hook(event: str, request: Request):
        payload = request.state.hook_payload
        await dispatch(event, payload, request)
        return {"received": event}
"""

import logging

from .registry import on

logger = logging.getLogger("hooks")


@on("order.created")
async def on_order_created(payload: dict, request=None) -> None:
    logger.info("order.created received: id=%s", payload.get("id"))
    # e.g. enqueue a notification job, update the db, call an integration...


@on("order.updated")
async def on_order_updated(payload: dict, request=None) -> None:
    logger.info("order.updated received: id=%s", payload.get("id"))
