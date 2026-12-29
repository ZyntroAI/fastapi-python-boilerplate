# app/db/models/__init__.py

from app.db.models.user import User
from app.db.models.role import Role
from app.db.models.permission import Permission

__all__ = [
    "User",
    "Role",
    "Permission",
]
