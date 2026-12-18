# app/auth/principal.py
"""
Principal = verified identity + immutable tenant context.
NEVER construct from request body — always from verified token/session.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Self
from uuid import UUID


def _parse_user_id(raw: Any) -> int | UUID:
    if isinstance(raw, bool):
        raise ValueError("Invalid sub claim")
    if isinstance(raw, int):
        return raw
    if isinstance(raw, UUID):
        return raw
    if isinstance(raw, str):
        value = raw.strip()
        if value.isdigit():
            return int(value)
        return UUID(value)
    raise ValueError(f"Invalid sub claim type: {type(raw).__name__}")


@dataclass(frozen=True)
class Principal:
    """Immutable authenticated identity context."""

    user_id: int | UUID
    tenant_id: UUID
    roles: frozenset[str] = field(default_factory=frozenset)
    scopes: frozenset[str] = field(default_factory=frozenset)
    agent_id: UUID | None = None  # For service principals

    def has_role(self, role: str) -> bool:
        return role in self.roles

    def has_scope(self, scope: str) -> bool:
        return scope in self.scopes

    def assert_tenant(self, resource_tenant_id: UUID | str) -> None:
        if str(self.tenant_id) != str(resource_tenant_id):
            raise PermissionError(
                f"Cross-tenant access denied: principal={self.tenant_id}, "
                f"resource={resource_tenant_id}"
            )

    @classmethod
    def from_verified_claims(cls, claims: dict[str, Any]) -> Self:
        """
        Build Principal from VERIFIED token claims ONLY.
        Caller MUST validate signature, expiry, issuer, audience first.
        """
        sub = claims.get("sub")
        tenant_id = claims.get("tenant_id")
        if sub is None or sub == "" or not tenant_id:
            raise ValueError("Missing required claims")

        return cls(
            user_id=_parse_user_id(sub),
            tenant_id=UUID(str(tenant_id)),
            roles=frozenset(claims.get("roles", [])),
            scopes=frozenset(claims.get("scopes", [])),
            agent_id=UUID(str(claims["agent_id"])) if claims.get("agent_id") else None,
        )
