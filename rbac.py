from enum import StrEnum

from fastapi import Depends, HTTPException, status
from sqlalchemy import (
    Column,
    ForeignKey,
    Integer,
    String,
    Table,
)
from sqlalchemy.orm import (
    declarative_base,
    relationship,
)

Base = declarative_base()

# =========================
# Permission Model
# =========================

class Permission(Base):
    __tablename__ = "permissions"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)


# =========================
# Role Model
# =========================

role_permissions = Table(
    "role_permissions",
    Base.metadata,
    Column(
        "role_id",
        ForeignKey("roles.id"),
        primary_key=True,
    ),
    Column(
        "permission_id",
        ForeignKey("permissions.id"),
        primary_key=True,
    ),
)


class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)

    permissions = relationship(
        "Permission",
        secondary=role_permissions,
        lazy="joined",
    )


# =========================
# User Model
# =========================

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)

    role_id = Column(
        Integer,
        ForeignKey("roles.id"),
        nullable=False,
    )

    role = relationship(
        "Role",
        lazy="joined",
    )


# =========================
# Permission Enum
# =========================

class PermissionEnum(StrEnum):
    USER_VIEW = "user:view"
    USER_CREATE = "user:create"
    USER_UPDATE = "user:update"
    USER_DELETE = "user:delete"

    ROLE_MANAGE = "role:manage"

    PROFILE_VIEW = "profile:view"
    PROFILE_UPDATE = "profile:update"

    REPORT_VIEW = "report:view"


# =========================
# Current User Dependency
# =========================

def get_current_user() -> User:
    """
    Replace with JWT authentication logic.
    """
    raise NotImplementedError


# =========================
# RBAC Dependency
# =========================

class RequirePermission:
    def __init__(self, permission: str):
        self.permission = permission

    def __call__(
        self,
        user: User = Depends(get_current_user),
    ) -> User:

        if user.role.name == "super_admin":
            return user

        permissions = {
            permission.name
            for permission in user.role.permissions
        }

        if self.permission not in permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission denied",
            )

        return user


# =========================
# Helper Function
# =========================

def has_permission(
    user: User,
    permission: str,
) -> bool:

    if user.role.name == "super_admin":
        return True

    permissions = {
        p.name
        for p in user.role.permissions
    }

    return permission in permissions


# =========================
# Default Roles
# =========================

DEFAULT_ROLES = {
    "super_admin": [
        PermissionEnum.USER_VIEW,
        PermissionEnum.USER_CREATE,
        PermissionEnum.USER_UPDATE,
        PermissionEnum.USER_DELETE,
        PermissionEnum.ROLE_MANAGE,
        PermissionEnum.REPORT_VIEW,
    ],
    "admin": [
        PermissionEnum.USER_VIEW,
        PermissionEnum.USER_CREATE,
        PermissionEnum.USER_UPDATE,
    ],
    "user": [
        PermissionEnum.PROFILE_VIEW,
        PermissionEnum.PROFILE_UPDATE,
    ],
}