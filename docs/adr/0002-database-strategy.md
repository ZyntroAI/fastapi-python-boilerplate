ADR-0002: Database Strategy

- Status: Proposed
- Date: 2026-12-17
- Decision Owners: ZyntroAI Engineering
- Category: Data Architecture

Context

The platform requires persistent storage for:

- Application data.
- User and tenant information.
- Agent tasks.
- Execution history.
- Approval records.
- Transactional outbox events.

Database consistency and transaction reliability are essential for durable task execution.

Decision

Use PostgreSQL as the primary production database.

Recommended technologies:

Component| Technology
Database| PostgreSQL 14+
ORM| SQLAlchemy
Migration| Alembic
Configuration| Pydantic Settings
Cache| Redis (optional)
Testing| Pytest

Database Responsibilities

PostgreSQL is the authoritative source of truth for durable application and runtime state.

Redis must not become the only storage location for tasks that require durable recovery.

Transaction Strategy

Operations requiring atomic persistence should use database transactions.

Example:

BEGIN
  |
  +-- Insert Task
  |
  +-- Insert Outbox Event
  |
COMMIT

If either operation fails, the transaction must roll back.

Migration Strategy

All schema changes must use Alembic migrations.

alembic revision --autogenerate -m "describe_change"

alembic upgrade head

Production migrations require review and backup considerations.

Connection Management

Use centralized database configuration.

Recommended controls:

- Connection pooling.
- Pool pre-ping.
- Connection timeout.
- Transaction management.
- Safe session lifecycle.
- Database health checks.

Alternatives Considered

SQLite

Suitable for limited local experimentation and selected unit tests.

Not the recommended production database for this multi-tenant runtime.

Redis as Primary Storage

Rejected because the system requires durable relational transactions and auditability.

Consequences

Positive

- Transactional consistency.
- Mature relational database.
- Strong indexing capabilities.
- PostgreSQL RLS support.
- Reliable persistence for agent tasks.

Negative

- Database operations require migration management.
- Connection pools require operational tuning.
- Production requires backup and recovery procedures.

Verification

- [ ] PostgreSQL connection validated.
- [ ] Alembic migrations tested.
- [ ] Transaction boundaries reviewed.
- [ ] Connection pooling configured.
- [ ] Backup strategy documented.
- [ ] Tenant isolation tests implemented.

References

- docs/ARCHITECTURE.md
- https://www.postgresql.org/docs/
- https://docs.sqlalchemy.org/
- https://alembic.sqlalchemy.org/

---

Decision: Proposed — requires implementation and verification.
