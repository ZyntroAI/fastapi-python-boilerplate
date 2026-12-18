# Development Guide

> Project: ZyntroAI FastAPI Python Boilerplate  
> Version: 1.0.0 | Status: Active baseline — verify project-specific commands

## 1. Engineering Principles
- Preserve existing working architecture unless a change is explicitly approved.
- Keep HTTP concerns in routers, business rules in services, and persistence in repositories.
- Use Pydantic schemas for request/response contracts.
- Prefer typed, small, testable functions.
- Avoid blocking I/O inside `async def`; use async clients or a deliberate thread offload.
- Keep configuration centralized.

## 2. Typical Backend Boundaries
```text
Client
  |
API Router  -> request parsing, dependencies, response schema
  |
Service     -> business rules and orchestration
  |
Repository  -> persistence operations
  |
Database
```
Treat this as a boundary guide, not an instruction to move files. Follow the current repository layout.

## 3. Implementation Checklist
- [ ] Confirm issue scope and acceptance criteria.
- [ ] Inspect related modules and existing patterns.
- [ ] Identify API, schema, database, and configuration impacts.
- [ ] Implement the smallest compatible change.
- [ ] Add or update unit/integration tests.
- [ ] Run formatter, linter, type checks, and tests available in the repo.
- [ ] Update docs and examples.
- [ ] Review logs, secrets, permissions, and error behavior.

## 4. Async and Resource Management
- Use explicit timeouts for outbound HTTP, database, Redis, and LLM calls.
- Reuse long-lived clients through application lifespan where appropriate.
- Close clients and connections during shutdown.
- Bound fan-out concurrency with semaphores or queue limits.
- Retain and await background tasks; define cancellation behavior.

## 5. API Conventions
- Declare response models and status codes.
- Validate lengths, ranges, and pagination limits.
- Use consistent error response structures.
- Keep authentication and authorization in reusable dependencies.
- Avoid returning raw upstream provider payloads.

## 6. Git and Pull Requests
Use the repository's established branch and commit conventions. PR descriptions should include:
- Summary and motivation.
- Implementation details.
- Tests and exact commands executed.
- Configuration or migration impacts.
- Security and operational considerations.
- Rollback notes for risky changes.

## 7. Code Review Checklist
- Correctness and compatibility
- Input validation and authorization
- Tenant/data isolation where applicable
- Timeout, retry, and cancellation behavior
- Logging and sensitive-data redaction
- Test coverage and failure cases
- Documentation accuracy

## 8. Related Documents
- [Coding Guidelines](../CODING_GUIDELINES.md)
- [Testing](TESTING.md)
- [Pull Request standards](governance/PULL_REQUESTS.md) (planned)
