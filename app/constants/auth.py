CLAIM_SUB = "sub"
CLAIM_TENANT_ID = "tenant_id"
CLAIM_ROLES = "roles"
CLAIM_SCOPES = "scopes"
CLAIM_AGENT_ID = "agent_id"

SENSITIVE_FIELDS = frozenset({
    "password",
    "token",
    "access_token",
    "refresh_token",
})
