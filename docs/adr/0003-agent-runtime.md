ADR-0003: Durable Multi-Tenant Agent Runtime

- Status: Proposed
- Date: 2026-12-17
- Decision Owners: ZyntroAI Engineering
- Category: AI Runtime Architecture

Context

AI agent execution requires more than a simple asynchronous function call.

The platform needs:

- Persistent task state.
- Worker coordination.
- Retry and recovery.
- Idempotent submission.
- Human approval.
- Execution history.
- Provider integrations.
- Deterministic evaluation.

Decision

Adopt a durable task-oriented agent runtime.

The runtime owns task state and execution lifecycle.

External AI providers are treated as execution dependencies, not authoritative task-state stores.

Runtime Architecture

API Submission
      |
      v
Task Service
      |
      v
Idempotency Validation
      |
      v
Persistent Task State
      |
      v
Worker Scheduler
      |
      v
Lease Acquisition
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
      +----> Retry
      |
      +----> Human Approval
      |
      v
Transactional Outbox
      |
      v
Execution Journal
      |
      v
Final State

Core Components

Component| Responsibility
Task Service| Task creation
State Machine| Lifecycle enforcement
Worker| Background execution
Lease Manager| Worker ownership
Retry Manager| Bounded retry
Planner| Task planning
Skill Executor| Tool execution
Validator| Output validation
Approval Service| Human approval
Outbox| Reliable event delivery
Journal| Execution history

Reliability Requirements

Idempotency

Repeated submissions with the same tenant-scoped idempotency key must not create duplicate logical tasks.

Worker Leases

Workers must acquire leases before executing tasks.

Lease ownership must be validated when finalizing task state.

Heartbeat

Workers must renew leases before expiration.

Retry

Retry behavior must use:

- Maximum attempt limits.
- Exponential backoff.
- Retryable error classification.
- Task timeouts.

Event Delivery

Task state and corresponding outbox events must be persisted atomically when they represent one logical transaction.

Event consumers must tolerate duplicate delivery.

Security Requirements

- Tenant-aware task authorization.
- Restricted tool execution.
- Provider credential isolation.
- Input and output validation.
- Human approval for sensitive operations.
- Audit logging.
- Bounded resource consumption.

Alternatives Considered

Direct Synchronous Provider Calls

Rejected as the primary execution model because it does not provide sufficient durable recovery and worker coordination.

In-Memory Task Queue

Rejected for durable workloads because process restarts can lose task state.

Consequences

Positive

- Recoverable execution.
- Better auditability.
- Controlled retry behavior.
- Provider independence.
- Improved operational visibility.

Negative

- More complex state management.
- Requires reliable database transactions.
- Requires worker lifecycle management.
- Requires replay and concurrency testing.

Verification

- [ ] Task persistence implemented.
- [ ] Idempotency tested.
- [ ] Lease ownership tested.
- [ ] Heartbeat tested.
- [ ] Retry limits tested.
- [ ] Outbox transaction tested.
- [ ] Worker recovery tested.
- [ ] Approval flow tested.
- [ ] Execution history validated.

References

- docs/ARCHITECTURE.md
- https://fastapi.tiangolo.com/
- https://www.postgresql.org/docs/

---

Decision: Proposed — requires implementation and verification.
