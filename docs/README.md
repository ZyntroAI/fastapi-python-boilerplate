# Documentation Index

> Project: ZyntroAI FastAPI Python Boilerplate  
> Version: 1.0.0 | Status: Active documentation baseline  
> Language: Thai + English

## Purpose
This directory is the entry point for engineers maintaining, extending, testing, securing, and operating the project. เอกสารชุดนี้เป็นศูนย์กลางความรู้สำหรับนักพัฒนา ผู้ดูแลระบบ และผู้ตรวจสอบความปลอดภัย

## Documentation Map

| Document | Purpose |
|---|---|
| [Getting Started](GETTING_STARTED.md) | Set up and run the project |
| [Configuration](CONFIGURATION.md) | Environment variables and settings |
| [Development](DEVELOPMENT.md) | Local development conventions |
| [API Reference](API_REFERENCE.md) | API discovery and contract policy |
| [Testing](TESTING.md) | Test strategy and quality gates |
| [Security Architecture](security/SECURITY_ARCHITECTURE.md) | Security boundaries and controls |
| [Deployment](deployment/DEPLOYMENT.md) | Deployment preparation and procedure |
| [Agent Architecture](agents/AGENT_ARCHITECTURE.md) | Agent runtime concepts and boundaries |
| [Operations Runbook](operations/OPERATIONS_RUNBOOK.md) | Operational checks and incident triage |

## Source of Truth
- Runtime behavior: implemented source code and automated tests.
- API contract: generated OpenAPI schema and route definitions.
- Dependencies: committed dependency manifests and lockfiles.
- CI behavior: workflows currently present under `.github/workflows/`.
- Deployment behavior: checked-in Docker/Kubernetes/deployment configuration.

Do not document a proposed component as implemented. Mark unverified guidance as `Draft` or `Planned`.

## Status Definitions
- **Active** — verified against the current repository.
- **Draft** — requires maintainer verification.
- **Planned** — proposed; not yet implemented.
- **Deprecated** — retained for historical context; replacement must be linked.

## Contribution Rules
1. Update documentation in the same pull request as behavior or configuration changes.
2. Include tested commands and expected outcomes.
3. Never include real credentials, personal data, or production secrets.
4. Keep examples consistent with the supported Python version and dependency manager.
5. Link related documents rather than duplicating long procedures.

## Change Log
| Version | Change |
|---|---|
| 1.0.0 | Initial documentation pack |
