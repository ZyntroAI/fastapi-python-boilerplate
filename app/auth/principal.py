# app/auth/principal.py
"""
Principal = verified identity + immutable tenant context.
NEVER construct from request body — always from verified token/session.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Self
from uuid import UUID

@dataclass(frozen=True)
class Principal:
    """Immutable authenticated identity context."""
    user_id: UUID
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
    def from_verified_claims(cls, claims: dict) -> Self:
        """
        Build Principal from VERIFIED token claims ONLY.
        Caller MUST validate signature, expiry, issuer, audience first.
        """
        required = {"sub", "tenant_id"}
        if not all(k in claims for k in required):
            raise ValueError("Missing required claims")

        return cls(
            user_id=UUID(claims["sub"]),
            tenant_id=UUID(claims["tenant_id"]),
            roles=frozenset(claims.get("roles", [])),
            scopes=frozenset(claims.get("scopes", [])),
            agent_id=UUID(claims["agent_id"]) if claims.get("agent_id") else None,
        )
