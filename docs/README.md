# FastAPI Python Boilerplate

Async FastAPI boilerplate built with SQLAlchemy 2.x (PostgreSQL + Row-Level Security), PyJWT authentication, Redis-backed rate limiting, structured JSON logging, and pooled outbound HTTP / Anthropic clients.

Repository: https://github.com/ZyntroAI/fastapi-python-boilerplate

## Features

- **Application Factory & Lifespan**: `app/main.py` (`create_app()`) with centralized resource management in `app/lifespan.py` (database engine, Redis, shared `httpx.AsyncClient`, `ClaudeClient`, Slack/Webhook integrations, and hook registry).
- **Async PostgreSQL & RLS**: Single `DeclarativeBase` and engine factory in `app/db/session.py` with transaction-local `set_config` for Row-Level Security and statement timeouts in one round trip.
- **Fail-Closed Authentication**: Unified PyJWT signing/verification in `app/core/security.py`, immutable `Principal` in `app/auth/principal.py`, and `CurrentPrincipal` / `SessionDep` / `require_roles` dependencies in `app/api/deps.py`.
- **Atomic Rate Limiting**: `app/api/rate_limit.py` resolves client IPs only through trusted proxies and uses an atomic Redis `INCR` + `EXPIRE NX` pipeline.
- **Structured JSON Logging**: Stdlib-only `app/logging_config.py` configured once at startup, including Uvicorn logger propagation.
- **Centralized Constants & Config**: Typed Pydantic v2 `Settings` in `app/config.py` and shared constants under `app/constants/`.

## Project Structure

```text
app/
├── __init__.py
├── main.py                  # create_app() factory and module-level `app`
├── lifespan.py              # startup / shutdown lifecycle for shared clients
├── config.py                # Pydantic v2 Settings and get_settings()
├── logging_config.py        # structured JSON logging setup
├── api/
│   ├── deps.py              # CurrentPrincipal, SessionDep, require_roles, state getters
│   ├── exception_handlers.py
│   ├── rate_limit.py        # atomic Redis rate limiter + trusted proxy IP resolver
│   └── v1/
│       ├── api.py           # mounts v1 routers without duplicate prefixes
│       └── endpoints/
│           ├── auth.py      # /auth/login, /auth/session
│           └── users.py     # /users/me, /users/{user_id}
├── auth/
│   └── principal.py         # immutable Principal dataclass (user_id, tenant_id, roles, scopes)
├── constants/
│   ├── __init__.py
│   ├── api_paths.py
│   ├── auth.py
│   ├── db.py
│   └── http.py
├── core/
│   ├── exceptions.py        # AppError, NotFoundError, ConflictError
│   └── security.py          # PyJWT create/decode + bcrypt password hashing
├── db/
│   └── session.py           # canonical Base, engine, sessionmaker, tenant_session
├── models/
│   └── user.py              # User ORM model (id, email, hashed_password, is_active)
├── schemas/
│   ├── auth.py              # LoginRequest, TokenResponse, TokenPayload
│   └── user.py              # UserCreate, UserUpdate, UserResponse
└── services/
    └── claude_client.py     # pooled async Claude REST / SSE client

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
