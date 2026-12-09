"""Liveness and readiness. Public on purpose: orchestrators call these without credentials.

Readiness covers the items API, which needs nothing from Redis. A Redis outage must degrade
chat, not take the whole replica out of rotation. Chat has its own endpoint for dashboards.
"""

from fastapi import APIRouter, Request, Response, status
from pydantic import BaseModel

from app.dependencies import fanout_ready

router = APIRouter(prefix="/health", tags=["health"])


class LiveOut(BaseModel):
    status: str


class ReadyOut(BaseModel):
    status: str
    checks: dict[str, bool]


class ChatHealthOut(BaseModel):
    status: str


@router.get("/live", response_model=LiveOut)
def live() -> LiveOut:
    # Liveness only proves the process answers. It never calls external services.
    return LiveOut(status="ok")


@router.get("/ready", response_model=ReadyOut)
def ready(request: Request, response: Response) -> ReadyOut:
    checks = {
        "items_store": hasattr(request.app.state, "items_service"),
        "summarizer": hasattr(request.app.state, "summarizer"),
        "chat": hasattr(request.app.state, "chat_service"),
    }
    healthy = all(checks.values())
    if not healthy:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return ReadyOut(status="ok" if healthy else "unavailable", checks=checks)


@router.get("/chat", response_model=ChatHealthOut)
def chat_health(request: Request, response: Response) -> ChatHealthOut:
    # For dashboards and alerts. Not a probe: a probe that failed here would remove the pod.
    up = fanout_ready(request)
    if not up:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return ChatHealthOut(status="ok" if up else "unavailable")
