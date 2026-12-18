from __future__ import annotations

from typing import Final

CLAIM_SUB: Final = "sub"
CLAIM_TENANT_ID: Final = "tenant_id"
CLAIM_ROLES: Final = "roles"
CLAIM_SCOPES: Final = "scopes"
CLAIM_AGENT_ID: Final = "agent_id"

SENSITIVE_FIELDS: Final = frozenset({
    "password",
    "token",
    "access_token",
    "refresh_token",
})
