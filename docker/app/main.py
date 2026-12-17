from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings

app = FastAPI(
title=settings.project_name,
version="1.0.0",
debug=settings.debug,
)

app.add_middleware(
CORSMiddleware,
allow_origins=settings.allowed_origins,
allow_credentials=True,
allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
allow_headers=["Authorization", "Content-Type", "X-API-KEY"],
)

@app.get("/health", tags=["Health"])
async def health_check():
return {
"status": "ok",
"service": settings.project_name,
"environment": settings.app_env,
}

Register existing routers only after verifying

that their modules exist and their imports work.

app.include_router(health.router, prefix="/api/v1")

app.include_router(items.router, prefix="/api/v1/items")

app.include_router(bridge.router, prefix="/api/v1/bridge")
