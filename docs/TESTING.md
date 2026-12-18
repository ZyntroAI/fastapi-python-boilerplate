# Testing Strategy

> Project: ZyntroAI FastAPI Python Boilerplate  
> Version: 1.0.0 | Status: Draft — align commands with CI workflows

## 1. Purpose
Define repeatable validation for application behavior, API contracts, security, and reliability. กำหนดแนวทางทดสอบที่ทำซ้ำได้สำหรับฟังก์ชัน API ความปลอดภัย และความเสถียร

## 2. Test Layers
| Layer | Scope | Typical tooling |
|---|---|---|
| Unit | Pure functions and service rules | pytest |
| API | Routes, schemas, dependencies | pytest + FastAPI TestClient/HTTPX |
| Integration | Database, Redis, external adapters | pytest + isolated services |
| Security | AuthZ, validation, tenant boundaries | pytest + security scanners |
| Contract | OpenAPI and request/response compatibility | OpenAPI validation |
| Container | Image startup and runtime behavior | Docker-based checks |

Use only tools present in the dependency manifests or CI configuration.

## 3. Test Design
- Tests must be deterministic and isolated.
- Avoid depending on execution order or external production services.
- Use fixtures for repeatable setup and teardown.
- Mock external providers at the adapter boundary.
- Test success, validation failure, permission denial, timeout, and dependency failure.
- Ensure tests do not use real secrets or personal data.

## 4. Example Commands
Commands are illustrative; confirm the project's configured tools:
```bash
pytest
ruff check .
ruff format --check .
mypy app
```
Do not report a check as passed unless it was executed and its exit status was successful.

## 5. Coverage
Coverage thresholds should be configured in the test tooling and enforced by CI only after maintainers agree on a baseline. Prefer meaningful branch and failure-path coverage over a percentage-only target.

## 6. Security Test Cases
- Unauthenticated access to protected routes.
- Authenticated user lacking required permission.
- Cross-tenant resource access attempt.
- Invalid and oversized input.
- Secret redaction in logs and error responses.
- API-key comparison and missing-key fail-closed behavior, where applicable.
- Dependency and container vulnerability checks.

## 7. CI Quality Gate
The required checks must be defined by actual branch protection and workflow configuration. A recommended gate includes lint, formatting, type checking, unit tests, integration tests, dependency review, secret scanning, and container validation where relevant.

## 8. Failure Reporting
A useful test report records:
- Commit SHA and workflow run.
- Python and dependency versions.
- Test command and exit status.
- Failed test identifiers and concise error summaries.
- Artifact/report location.
Never include credentials or sensitive payloads.

## 9. Related Documents
- [Development](DEVELOPMENT.md)
- [CI/CD Standards](CI_CD.md)
- [Security Architecture](security/SECURITY_ARCHITECTURE.md)
