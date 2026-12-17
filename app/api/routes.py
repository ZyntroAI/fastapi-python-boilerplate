from __future__ import annotations

from fastapi import APIRouter

from app.api.v1.router import api_v1_router

router = APIRouter()
router.include_router(api_v1_router)

__all__ = ["api_v1_router", "router"]
