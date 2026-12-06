from fastapi import APIRouter, HTTPException
from app.api.dependencies import DbSession, CurrentUser
from app.schemas.user import UserResponse, UserUpdate
from app.services.user_service import get_user_by_id, update_user

router = APIRouter()


@router.get("/me", response_model=UserResponse)
def read_users_me(current_user: CurrentUser):
    return current_user


@router.get("/{user_id}", response_model=UserResponse)
def get_user(db: DbSession, user_id: int, current_user: CurrentUser):
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.patch("/{user_id}", response_model=UserResponse)
def update_user_endpoint(
    db: DbSession,
    user_id: int,
    user_in: UserUpdate,
    current_user: CurrentUser
):
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    user = update_user(db, user_id, user_in)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
