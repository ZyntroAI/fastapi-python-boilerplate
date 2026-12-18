# app/schemas/auth.py
from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class LoginRequest(BaseModel):
    """ใช้ email ตามคอลัมน์จริงใน app/models/user.py (ไม่มี username)."""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(min_length=1)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = Field(gt=0, description="Token lifetime in seconds")


class TokenPayload(BaseModel):
    """Claim contract ที่ตรงกับ Principal.from_verified_claims()."""

    sub: int | UUID
    tenant_id: UUID
    roles: list[str] = Field(default_factory=list)
    scopes: list[str] = Field(default_factory=list)
    agent_id: UUID | None = None
    exp: int | None = None
