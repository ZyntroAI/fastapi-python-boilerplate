ADR-0004: Multi-Tenant Isolation Strategy

- Status: Proposed
- Date: 2026-12-17
- Decision Owners: ZyntroAI Engineering
- Category: Security Architecture

Context

ZyntroAI supports a multi-tenant application model.

Different tenants must not access each other's:

- User records.
- Tasks.
- Agent execution history.
- Approval records.
- Tool credentials.
- Outbox events.
- Audit records.

Application-level filtering alone is insufficient as the only production security boundary.

Decision

Adopt defense-in-depth tenant isolation.

The strategy combines:

1. Authentication.
2. Tenant-aware authorization.
3. Repository-level tenant filtering.
4. PostgreSQL Row-Level Security.
5. Worker tenant context.
6. Tenant-aware audit logging.

Identity Resolution

Incoming Request
      |
      v
Authentication
      |
      v
Actor Identity
      |
      v
Tenant Membership Validation
      |
      v
Authorized Tenant Context
      |
      v
Database Transaction
      |
      v
Tenant-Scoped Operations

Tenant identity must be derived from a trusted and validated identity context.

Database Isolation

PostgreSQL RLS should enforce tenant access policies.

Example:

ALTER TABLE tasks ENABLE ROW LEVEL SECURITY;

ALTER TABLE tasks FORCE ROW LEVEL SECURITY;

Example policy:

CREATE POLICY tenant_isolation
ON tasks
USING (
    tenant_id = current_setting(
        'app.tenant_id',
        true
    )::uuid
)
WITH CHECK (
    tenant_id = current_setting(
        'app.tenant_id',
        true
    )::uuid
);

Tenant context should be transaction-scoped when using pooled database connections.

Production implementation must ensure that:

- Missing tenant context denies access.
- Application roles do not bypass RLS.
- Tenant context cannot leak between pooled connections.
- Background workers establish their own trusted tenant context.
- Every tenant-owned table has appropriate policies.

Worker Isolation

Workers must:

- Load tenant context from trusted task records.
- Validate task ownership.
- Restrict tool access to authorized tenant resources.
- Prevent cross-tenant execution.
- Record tenant identifiers in execution audit events.

API Security

All tenant-owned resources must validate tenant authorization before access.

Never rely exclusively on a client-supplied "tenant_id".

Testing Requirements

Isolation tests must include:

1. Tenant A accessing Tenant A data.
2. Tenant B accessing Tenant B data.
3. Tenant A attempting to access Tenant B data.
4. Missing tenant context.
5. Invalid tenant context.
6. Worker execution across tenant boundaries.
7. Outbox event access.
8. Connection pool tenant-context reset.

Alternatives Considered

Application-Level Filtering Only

Rejected as the sole production protection because an omitted filter can expose cross-tenant data.

Separate Database per Tenant

Not selected as the default because it increases operational complexity.

It may be appropriate for dedicated enterprise deployments.

Consequences

Positive

- Stronger data isolation.
- Defense in depth.
- Centralized database enforcement.
- Improved auditability.

Negative

- Requires careful connection management.
- More complex integration tests.
- Requires migration and policy governance.
- Privileged database access needs additional controls.

Verification

- [ ] Tenant identity validation implemented.
- [ ] Repository filters tested.
- [ ] PostgreSQL RLS enabled.
- [ ] RLS policies reviewed.
- [ ] Connection pool context isolation tested.
- [ ] Worker isolation validated.
- [ ] Cross-tenant negative tests passed.
- [ ] Audit events include tenant context.

References

- docs/SECURITY.md
- docs/ARCHITECTURE.md
- https://www.postgresql.org/docs/current/ddl-rowsecurity.html

---

Decision: Proposed — requires implementation and verification.
