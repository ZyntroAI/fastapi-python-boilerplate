from __future__ import annotations

from fastapi import HTTPException, status

from app.api.deps import CurrentPrincipal
from app.auth.principal import Principal


class RequirePermission:
    def __init__(self, permission: str) -> None:
        self.permission = permission

    def __call__(self, principal: CurrentPrincipal) -> Principal:
        if not principal.has_scope(self.permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission denied",
            )
        return principal
