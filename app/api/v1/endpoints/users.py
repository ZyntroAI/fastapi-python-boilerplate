# app/api/v1/endpoints/users.py
from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentPrincipal, SessionDep
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate
from app.services import user_service

router = APIRouter()


@router.get("/me", response_model=UserResponse)
async def read_me(principal: CurrentPrincipal, session: SessionDep) -> User:
    user = await user_service.get_user_by_id(session, principal.user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, principal: CurrentPrincipal, session: SessionDep) -> User:
    if user_id != principal.user_id:  # check ownership before touching the database
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")
    user = await user_service.get_user_by_id(session, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, data: UserUpdate, principal: CurrentPrincipal, session: SessionDep) -> User:
    if user_id != principal.user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")
    user = await user_service.get_user_by_id(session, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return await user_service.update_user(session, user, data)

# app/api/v1/endpoints/users.py

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.db.models.user import User

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


@router.get("/")
async def list_users(
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(User).limit(100)
    )

    users = result.scalars().all()

    return [
        {
            "id": user.id,
            "email": user.email,
        }
        for user in users
    ]

