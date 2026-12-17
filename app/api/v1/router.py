from __future__ import annotations

from fastapi import APIRouter

from app.api.auth import router as auth_router
from app.api.callback import router as callback_router
from app.api.health import router as health_router
from app.api.rate_limit import router as rate_limit_router
from app.api.streaming import router as streaming_router
from app.api.ws import router as ws_router

api_v1_router = APIRouter(prefix="/api/v1")
api_v1_router.include_router(health_router)
api_v1_router.include_router(auth_router)
api_v1_router.include_router(callback_router)
api_v1_router.include_router(rate_limit_router)
api_v1_router.include_router(streaming_router)
api_v1_router.include_router(ws_router)
