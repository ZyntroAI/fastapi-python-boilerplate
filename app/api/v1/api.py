from fastapi import APIRouter

from app.api.v1.endpoints import (
    api_keys,
    auth,
    billing,
    claude,
    items,
    signup,
    users,
)

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(signup.router)
api_router.include_router(items.router)
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(claude.router)
api_router.include_router(api_keys.router)
api_router.include_router(billing.router)
