
from fastapi import Depends, HTTPException, status

from app.api.deps import get_current_user


class RequirePermission:
    def __init__(self, permission: str):
        self.permission = permission

    def __call__(
        self,
        user=Depends(get_current_user)
    ):
        permissions = {
            p.name
            for p in user.role.permissions
        }

        if self.permission not in permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission denied"
            )

        return user