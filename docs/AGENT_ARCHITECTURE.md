# Agent Runtime Architecture

> Project: ZyntroAI FastAPI Python Boilerplate  
> Version: 1.0.0 | Status: Draft — implement only components verified in source

## 1. Purpose
Describe a safe, observable architecture for asynchronous agent tasks. เอกสารนี้อธิบายแนวทาง Agent Runtime ที่รองรับการติดตามสถานะ การตรวจสอบผล และการกู้คืนงาน

## 2. Logical Execution Flow
```text
Client
  |
Authentication + Tenant Resolution
  |
Request Validation + Idempotency
  |
Task Persistence / Queue
  |
Worker Lease
  |
Planner
  |
Skill / Tool Executor
  |
Validator
  |---- retry / recovery (bounded)
  |
Result Persistence + Event Journal
  |
Client Status / Notification
```
This is a target logical flow. It does not assert that every component is currently implemented.

## 3. Component Responsibilities
| Component | Responsibility |
|---|---|
| API layer | Accept task requests and expose status |
| Planner | Convert an approved request into a bounded plan |
| Queue | Schedule work and manage backpressure |
| Worker | Claim and execute eligible tasks |
| Skill executor | Invoke explicitly registered capabilities |
| Validator | Check output against declared constraints |
| State machine | Enforce valid task transitions |
| Journal | Record task lifecycle and execution metadata |
| Adapter | Isolate external provider/tool protocols |

## 4. Task State Model
Suggested states:
`QUEUED`, `RUNNING`, `WAITING_APPROVAL`, `RETRYING`, `COMPLETED`, `FAILED`, `CANCELLED`.

Define allowed transitions centrally. Reject invalid transitions and make terminal states immutable unless an explicit administrative correction workflow exists.

## 5. Reliability Requirements
- Persist task identity and state before acknowledging durable submission.
- Use idempotency keys for duplicate submissions.
- Use worker leases or equivalent ownership to prevent concurrent execution.
- Bound retries and use backoff with jitter.
- Define task deadlines, cancellation, and timeout behavior.
- Persist events reliably; consider a transactional outbox when database/event consistency requires it.
- Make recovery behavior explicit after worker restart.

## 6. Security Requirements
- Authenticate the submitting actor.
- Bind every task to a verified tenant or owner.
- Authorize each skill/tool invocation.
- Treat model output and tool responses as untrusted.
- Apply allowlists, timeouts, payload limits, and rate limits.
- Require approval for high-impact actions.
- Redact credentials and sensitive content from traces.

## 7. Observability
Record task ID, correlation ID, tenant-safe identifier, state transition, timestamps, attempt number, and outcome. Avoid logging full prompts, secrets, or personal data by default.

## 8. Testing
Test state transitions, duplicate submission, lease expiry, worker restart, timeout, cancellation, retry exhaustion, tenant isolation, and malformed tool output.

## 9. Related Documents
- [Testing](../TESTING.md)
- [Security Architecture](../security/SECURITY_ARCHITECTURE.md)
- [Operations Runbook](../operations/OPERATIONS_RUNBOOK.md)
