# Security Architecture

> Project: ZyntroAI FastAPI Python Boilerplate  
> Version: 1.0.0 | Status: Draft — validate against deployed controls

## 1. Purpose
Describe the security boundaries and minimum controls expected across the API, data layer, runtime, integrations, and delivery pipeline. เอกสารนี้กำหนดขอบเขตความปลอดภัยและมาตรการขั้นต่ำของระบบ

## 2. Security Objectives
- Confidentiality: protect credentials and user data.
- Integrity: prevent unauthorized changes and tampering.
- Availability: limit abuse and recover from failures.
- Isolation: prevent cross-user and cross-tenant data access.
- Accountability: produce useful, redacted audit records.

## 3. Trust Boundaries
```text
Untrusted Client
      |
 TLS / Edge Controls
      |
FastAPI Router + Authentication
      |
Authorization + Tenant Scope
      |
Service Layer
      |
Repository / Data Access
      |
Database / Cache

External Providers <--> Isolated Adapters
CI Runner -----------> Build / Scan / Publish
```
This is a logical model. Confirm actual infrastructure and controls before treating it as a deployment diagram.

## 4. Required Controls
| Area | Minimum control |
|---|---|
| Transport | TLS at public ingress |
| Authentication | Centralized identity validation |
| Authorization | Deny by default; verify object ownership |
| Tenant isolation | Scope every tenant-owned query and operation |
| Secrets | Managed secret storage; no committed secrets |
| Input | Schema validation, size limits, safe parsing |
| Outbound calls | Explicit timeouts and destination policy |
| Logging | Structured logs with secret/PII redaction |
| Dependencies | Review and scan dependencies |
| CI/CD | Least-privilege token permissions |
| Containers | Minimal base image and vulnerability review |
| Recovery | Tested backup and restoration procedures |

## 5. Agent and Tool Execution
If agent execution or external tools are enabled:
- Treat prompts, tool output, files, and external responses as untrusted input.
- Use explicit tool allowlists and per-tool authorization.
- Enforce tenant context at every persistence and execution boundary.
- Apply execution timeouts, concurrency limits, and resource budgets.
- Require human approval for high-impact actions.
- Record execution metadata without storing secrets.
- Make retries idempotent where possible.

## 6. Threat Review
Review at least:
- Broken access control and IDOR.
- Injection and unsafe deserialization.
- SSRF through user-controlled URLs or tool parameters.
- Credential leakage and over-privileged tokens.
- Cross-tenant data exposure.
- Replay, duplicate execution, and queue abuse.
- Dependency, image, and CI supply-chain compromise.

## 7. Verification Evidence
For each control, maintain evidence such as tests, workflow results, configuration review, or operational records. A policy statement alone is not proof of implementation.

## 8. Incident Handling
Follow the repository's `SECURITY.md` reporting process. Restrict sensitive incident details to approved private channels.

## 9. Related Documents
- [Security Policy](../../SECURITY.md)
- [Configuration](../CONFIGURATION.md)
- [Testing](../TESTING.md)
