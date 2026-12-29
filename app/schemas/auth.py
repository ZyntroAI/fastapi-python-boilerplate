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
from __future__ import annotations

from typing import Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
)


class LoginRequest(BaseModel):
    """Email-based authentication request."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    email: EmailStr

    password: str = Field(
        min_length=1,
        max_length=1024,
    )


class TokenResponse(BaseModel):
    """OAuth2 Bearer token response."""

    model_config = ConfigDict(
        extra="forbid",
    )

    access_token: str = Field(
        min_length=1,
    )

    token_type: Literal["bearer"] = "bearer"

    expires_in: int = Field(
        gt=0,
        description="Access token lifetime in seconds",
    )


class TokenPayload(BaseModel):
    """Verified JWT access token claims."""

    model_config = ConfigDict(
        extra="forbid",
    )

    sub: str = Field(
        min_length=1,
        description="User or agent identifier",
    )

    tenant_id: UUID

    roles: list[str] = Field(
        default_factory=list,
    )

    scopes: list[str] = Field(
        default_factory=list,
    )

    agent_id: UUID | None = None

    iat: int = Field(
        ge=0,
    )

    exp: int = Field(
        ge=0,
    )

    @field_validator("sub")
    @classmethod
    def validate_subject(cls, value: str) -> str:

        if not value.strip():
            raise ValueError(
                "JWT subject cannot be empty"
            )

        return value
