# API Reference

> Project: ZyntroAI FastAPI Python Boilerplate  
> Version: 1.0.0 | Status: Draft — generated API schema is authoritative

## 1. Purpose
Describe how to discover and maintain the HTTP API contract. เอกสารนี้กำหนดวิธีตรวจสอบและดูแลสัญญา API โดยยึด OpenAPI ที่สร้างจากแอปจริงเป็นหลัก

## 2. Source of Truth
The actual FastAPI route declarations, Pydantic schemas, dependencies, and generated OpenAPI document are authoritative. Do not invent endpoints or claim an endpoint exists without verifying the source.

When enabled, common discovery paths are:
- `/openapi.json`
- `/docs`
- `/redoc`

Confirm these paths and whether they are enabled in each environment.

## 3. Endpoint Inventory Template
Populate this table from implemented routes:

| Method | Path | Purpose | Auth | Status |
|---|---|---|---|---|
| `GET` | `/health` | Health probe | Verify | Verify |
| `GET` | `/ready` | Readiness probe | Verify | Verify |

The rows above are examples only. Remove entries that are not implemented.

## 4. Contract Standards
- Use explicit request and response Pydantic models.
- Declare response models and HTTP status codes.
- Validate all untrusted input.
- Apply pagination limits to collection endpoints.
- Use stable error response shapes.
- Avoid leaking stack traces, credentials, internal hostnames, or provider payloads.
- Version routes when a breaking compatibility change requires it.

## 5. Authentication and Authorization
For each protected endpoint, document:
- Authentication mechanism.
- Required role, scope, or permission.
- Tenant ownership requirements.
- Expected `401` and `403` behavior.
- Rate-limit policy, if implemented.

Never place real tokens or API keys in examples.

## 6. Error Contract Template
| HTTP status | Meaning | Client action |
|---|---|---|
| `400` | Invalid request or domain constraint | Correct request |
| `401` | Authentication required/invalid | Authenticate |
| `403` | Authenticated but not permitted | Check permission |
| `404` | Resource not found or not visible | Verify identifier |
| `422` | Schema validation failure | Correct input |
| `429` | Rate limit exceeded | Retry according to policy |
| `500` | Unexpected server error | Report correlation ID |

Actual status mappings must match implemented exception handlers.

## 7. API Change Checklist
- [ ] Update schemas and route implementation.
- [ ] Add contract and authorization tests.
- [ ] Inspect generated OpenAPI diff.
- [ ] Document compatibility and deprecation.
- [ ] Update SDK/client examples where relevant.

## 8. Related Documents
- [Configuration](CONFIGURATION.md)
- [Testing](TESTING.md)
- [Security Architecture](security/SECURITY_ARCHITECTURE.md)
