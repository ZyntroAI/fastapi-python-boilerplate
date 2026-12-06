# app/schemas/user.py
from pydantic import BaseModel, EmailStr

class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str

# app/api/v1/endpoints/users.py
from fastapi import APIRouter, Depends, HTTPException
from app.schemas.user import UserCreate
from app.services.user_service import create_user

router = APIRouter(prefix="/users", tags=["ผู้ใช้"])

@router.post("/", status_code=201)
def register_user(user_in: UserCreate):
    """ลงทะเบียนผู้ใช้ใหม"""
    try:
        return create_user(user_in)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
