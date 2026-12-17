from __future__ import annotations

from fastapi import APIRouter

from app.api.health import router as health_router

api_v1_router = APIRouter(prefix="/api/v1")
api_v1_router.include_router(health_router)

# ตัวอย่างจุดเพิ่ม router โดเมนอื่นๆ เมื่อย้ายเข้า v1:
# from app.api.v1.tasks import router as tasks_router
# api_v1_router.include_router(tasks_router)
