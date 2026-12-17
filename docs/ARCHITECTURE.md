ZyntroAI — System Architecture

Project: fastapi-python-boilerplate
Organization: ZyntroAI
Document Version: 1.0.0
Architecture: Modular Monolith + Extensible Agent Runtime

---

1. Purpose

This document defines the system architecture, module responsibilities, application boundaries, and integration principles of the ZyntroAI platform.

เอกสารนี้กำหนดมาตรฐานสถาปัตยกรรมระบบ โครงสร้างโมดูล หน้าที่ของแต่ละส่วน และแนวทางการเชื่อมต่อระหว่างบริการ

2. Architecture Overview

The platform consists of five logical layers.

                 ZyntroAI Platform
                        |
        +---------------+---------------+
        |               |               |
     Frontend        Backend         External
        |               |             Services
     React UI        FastAPI             |
     TypeScript      REST API         AI Providers
     Tailwind        Auth             GitHub API
     ShadCN UI       Validation       Webhooks
        |               |
        +-------+-------+
                |
          Application Layer
                |
       +--------+---------+
       |        |         |
    Services Repositories Runtime
       |        |         |
       +--------+---------+
                |
         Infrastructure
                |
      PostgreSQL / Redis
      Docker / Kubernetes
      Prometheus / OTEL

3. Architectural Principles

3.1 Separation of Concerns

Each module must have a clearly defined responsibility.

- API: HTTP communication.
- Services: Business logic.
- Repositories: Data access.
- Models: Database entities.
- Schemas: Request and response validation.
- Core: Shared configuration and security.
- Runtime: Agent task execution.

3.2 Single Application Entry Point

The primary application entry point should be:

"app/main.py"

Additional FastAPI applications must only exist when they represent intentionally separate services.

Avoid duplicate application initialization.

3.3 Configuration Centralization

Application configuration should be managed through one Pydantic Settings implementation.

All modules must consume the same settings interface.

3.4 Dependency Direction

API
 |
 v
Services
 |
 v
Repositories
 |
 v
Database

Business logic must not depend directly on HTTP request objects.

Repositories must not contain HTTP response logic.

4. Backend Architecture

Recommended structure:

app/
├── main.py
│
├── core/
│   ├── config.py
│   ├── security.py
│   ├── logging.py
│   └── exceptions.py
│
├── api/
│   └── v1/
│       ├── router.py
│       └── endpoints/
│
├── auth/
├── db/
├── models/
├── schemas/
├── repositories/
├── services/
├── middleware/
│
├── engine/
│   ├── state_machine.py
│   ├── repository.py
│   ├── task_service.py
│   └── outbox.py
│
├── worker/
├── adapters/
├── gateway/
└── observability/

This structure is a target architecture. Existing modules must be inspected before moving or renaming files.

5. Frontend Architecture

frontend/
└── src/
    ├── components/
    │   └── ui/
    ├── lib/
    │   ├── layout/
    │   └── utils.ts
    ├── pages/
    ├── hooks/
    ├── services/
    └── types/

Responsibilities:

- Components: Reusable UI.
- Pages: Route-level views.
- Hooks: Shared React logic.
- Services: API communication.
- Types: Shared TypeScript definitions.
- Layout: Application layout.

TypeScript strict mode is recommended.

6. Agent Runtime Architecture

The durable runtime is responsible for task execution and recovery.

Task Submission
      |
      v
Authentication
      |
      v
Tenant Resolution
      |
      v
Idempotency Validation
      |
      v
Task Persistence
      |
      v
Worker Lease
      |
      v
Planner
      |
      v
Skill Executor
      |
      v
Validator
      |
      +----> Retry / Recovery
      |
      v
Transactional Outbox
      |
      v
Execution Journal
      |
      v
Final Task State

Core Runtime Modules

Module| Responsibility
"state_machine"| Task state transitions
"repository"| Persistence and lease ownership
"task_service"| Task submission
"outbox"| Reliable event delivery
"worker"| Background execution
"adapters"| External service integrations
"gateway"| Tool registration and discovery
"observability"| Metrics and telemetry

Task States

QUEUED
RUNNING
RETRYING
WAITING_APPROVAL
COMPLETED
FAILED
CANCELLED

Only explicitly permitted transitions should be implemented.

7. Multi-Tenant Architecture

Production tenant isolation must be enforced at multiple layers.

1. Authenticate the actor.
2. Resolve the tenant identity.
3. Scope all database queries.
4. Enforce PostgreSQL Row-Level Security.
5. Validate worker tenant context.
6. Record tenant-aware audit events.

Tenant identifiers must never be trusted solely from unvalidated client input.

8. Database Architecture

PostgreSQL is the recommended production database.

Components:

- SQLAlchemy ORM.
- Alembic migrations.
- Transaction boundaries.
- Tenant-aware queries.
- PostgreSQL Row-Level Security.

Redis may be used for caching and other explicitly designed ephemeral workloads.

Durable task state must remain in the authoritative persistent store.

9. Integration Architecture

External integrations must be isolated behind adapters.

Examples:

app/adapters/
├── github.py
├── manus.py
└── providers/

Adapters should implement:

- Authentication.
- Request validation.
- Timeout handling.
- Error normalization.
- Retry classification.
- Structured logging.

Never expose provider credentials to the frontend.

10. Observability

The architecture should support:

- Structured application logs.
- Prometheus metrics.
- OpenTelemetry traces.
- Worker heartbeat monitoring.
- Task execution history.
- Error tracking.

11. Architecture Change Policy

Before changing architecture:

1. Inspect current module dependencies.
2. Identify affected entry points.
3. Identify affected tests.
4. Document migration requirements.
5. Preserve public API compatibility where possible.
6. Implement changes incrementally.
7. Run regression tests.

12. Architecture Decision Records

Significant architecture decisions should be documented under:

"docs/adr/"

Recommended format:

docs/adr/
├── 0001-modular-backend.md
├── 0002-database-strategy.md
├── 0003-agent-runtime.md
└── 0004-tenant-isolation.md

13. References

- FastAPI: https://fastapi.tiangolo.com/
- PostgreSQL: https://www.postgresql.org/docs/
- SQLAlchemy: https://docs.sqlalchemy.org/
- Alembic: https://alembic.sqlalchemy.org/
- React: https://react.dev/
- Kubernetes: https://kubernetes.io/docs/

---

Maintained by ZyntroAI Engineering

Architecture changes must remain consistent with the actual implementation and verified deployment configuration.
