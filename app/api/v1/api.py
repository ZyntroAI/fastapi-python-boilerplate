from fastapi import APIRouter
from app.api.v1.endpoints import auth, users
from app.api.v1.endpoints import auth, items, users

api_router.include_router(items.router)
api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
