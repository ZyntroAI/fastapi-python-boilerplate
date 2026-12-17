ADR-0001: Modular Backend Architecture

- Status: Proposed
- Date: 2026-12-17
- Decision Owners: ZyntroAI Engineering
- Category: Backend Architecture

Context

The repository contains multiple application modules and potentially overlapping FastAPI entry points.

This can create:

- Duplicate application initialization.
- Configuration inconsistencies.
- Circular imports.
- Unclear deployment targets.
- Inconsistent test coverage.

Decision

Adopt a modular backend architecture with one primary FastAPI application entry point.

Primary entry point:

"app/main.py"

Separate responsibilities into:

Layer| Responsibility
API| HTTP routing
Core| Configuration and shared infrastructure
Services| Business logic
Repositories| Data access
Models| Database entities
Schemas| Validation
Middleware| Request processing
Runtime| Background agent execution
Observability| Metrics and telemetry

Target Structure

app/
├── main.py
├── core/
├── api/
├── auth/
├── db/
├── models/
├── schemas/
├── repositories/
├── services/
├── middleware/
├── engine/
├── worker/
├── adapters/
└── observability/

Consequences

Positive

- Clear module ownership.
- Improved maintainability.
- Easier unit testing.
- Reduced duplication.
- Predictable application startup.

Negative

- Existing imports may require migration.
- Duplicate modules need investigation.
- Migration may require compatibility tests.

Implementation Strategy

1. Identify the active FastAPI application.
2. Map imports and dependencies.
3. Identify duplicate functionality.
4. Centralize configuration.
5. Consolidate routers.
6. Add regression tests.
7. Update Docker entry points.
8. Remove obsolete modules only after verification.

Alternatives Considered

Multiple Independent Applications

Rejected as the default architecture because the repository currently targets a unified application platform.

Separate services remain possible when independently deployable boundaries are justified.

Unstructured Monolith

Rejected because it makes module responsibilities and testing boundaries difficult to maintain.

Verification

- [ ] Primary entry point identified.
- [ ] Import dependencies reviewed.
- [ ] Application startup tested.
- [ ] API regression tests passed.
- [ ] Docker entry point verified.
- [ ] Documentation updated.

References

- docs/ARCHITECTURE.md
- FastAPI: https://fastapi.tiangolo.com/

---

Decision: Proposed — requires implementation and verification.
