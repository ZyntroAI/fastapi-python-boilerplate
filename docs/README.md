I recommend updating `README.md` into a more complete, production-oriented project document while preserving your existing implementation details and architecture.

The revised version will retain the existing FastAPI, SQLAlchemy 2.x, PostgreSQL RLS, PyJWT, Redis, and Anthropic integration details, while improving installation instructions, architecture documentation, API reference, security guidance, development workflow, and deployment readiness.

ผมจะรักษาโครงสร้างและพฤติกรรมที่ระบุไว้ใน README เดิม โดยไม่เพิ่มคำกล่าวอ้างว่า features หรือ tests ทำงานแล้ว หากยังไม่มีหลักฐานยืนยัน

### Updated README.md

# FastAPI Python Boilerplate

**A modular, asynchronous, production-oriented FastAPI foundation for secure Python backend applications.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Async-009688.svg)](https://fastapi.tiangolo.com/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.x-red.svg)](https://www.sqlalchemy.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-RLS-4169E1.svg)](https://www.postgresql.org/)
[![Redis](https://img.shields.io/badge/Redis-Rate%20Limiting-DC382D.svg)](https://redis.io/)
[![License](https://img.shields.io/badge/License-See%20Repository-lightgrey.svg)](LICENSE)

FastAPI Python Boilerplate is a reusable backend foundation built with asynchronous Python, SQLAlchemy 2.x, PostgreSQL Row-Level Security (RLS), PyJWT authentication, Redis-backed rate limiting, structured JSON logging, and pooled outbound HTTP clients.

The architecture emphasizes modularity, secure defaults, resource lifecycle management, tenant isolation, and maintainable application development.

**Repository:** https://github.com/ZyntroAI/fastapi-python-boilerplate

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Requirements](#requirements)
- [Quick Start](#quick-start)
- [Environment Configuration](#environment-configuration)
- [Database & Migrations](#database--migrations)
- [API Reference](#api-reference)
- [Authentication & Authorization](#authentication--authorization)
- [Multi-Tenant Security](#multi-tenant-security)
- [Rate Limiting](#rate-limiting)
- [AI Integration](#ai-integration)
- [Testing & Code Quality](#testing--code-quality)
- [Docker Development](#docker-development)
- [Production Readiness](#production-readiness)
- [Development Guidelines](#development-guidelines)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

This project provides a modular foundation for developing asynchronous REST APIs and backend services.

It uses an application factory pattern, centralized configuration, shared application resources, dependency injection, and explicit lifecycle management.

### Design Principles

| Principle | Description |
|---|---|
| Async-first | Use asynchronous I/O for database and outbound HTTP operations. |
| Modular architecture | Separate API, authentication, database, services, and configuration. |
| Secure by default | Fail-closed authentication and explicit authorization. |
| Tenant isolation | Apply transaction-local PostgreSQL RLS context. |
| Resource efficiency | Reuse database connections and HTTP clients. |
| Type safety | Use Pydantic v2 and typed Python interfaces. |
| Testability | Support isolated application instances and automated tests. |
| Maintainability | Centralize shared configuration and constants. |

---

## Features

### 1. Application Factory & Lifespan

- Application factory using `create_app()` in `app/main.py`.
- Centralized startup and shutdown management in `app/lifespan.py`.
- Shared database engine and session factory.
- Shared Redis connection.
- Pooled `httpx.AsyncClient`.
- Managed `ClaudeClient`.
- Slack and Webhook integrations.
- Application hook registry.

### 2. Async PostgreSQL & Row-Level Security

- SQLAlchemy 2.x asynchronous database access.
- Centralized `DeclarativeBase`.
- Shared async engine factory.
- Transaction-local tenant configuration using PostgreSQL `set_config`.
- Statement timeout configuration.
- Tenant-scoped database sessions.

### 3. Authentication & Authorization

- Unified PyJWT token creation and verification.
- Fail-closed JWT validation.
- Immutable `Principal` dataclass.
- Role-based authorization dependencies.
- User and tenant context propagation.

### 4. Redis Rate Limiting

- Atomic Redis `INCR` and `EXPIRE NX` operations.
- Trusted-proxy-aware client IP resolution.
- Explicit trusted proxy configuration.
- Shared rate-limiting infrastructure.

### 5. Structured Logging

- Standard-library logging.
- Structured JSON output.
- Centralized logging configuration.
- Uvicorn logger propagation.
- Consistent application logging.

### 6. Configuration Management

- Pydantic v2 settings.
- Environment-based configuration.
- Typed configuration values.
- Centralized application constants.

### 7. AI Integration

- Asynchronous Anthropic API client.
- Shared HTTP connection pooling.
- REST and Server-Sent Events (SSE) support.
- Application lifecycle integration.

---

## Architecture

The application follows a layered architecture.

```text
                  API Clients
                       |
                       v
              FastAPI Application
                       |
                 create_app()
                       |
                 Application
                   Lifespan
                       |
          +------------+------------+
          |            |            |
          v            v            v
       Database      Redis      HTTP Clients
          |            |            |
          v            v            v
     PostgreSQL     Rate Limit   External APIs
          |
          v
    Tenant Isolation
       (RLS)

          |
          v
     Application Services
          |
     +----+---------+
     |              |
     v              v
  Auth/JWT       ClaudeClient
```

### Application Layers

| Layer | Responsibility |
|---|---|
| `app/main.py` | Application factory and entry point |
| `app/lifespan.py` | Shared resource lifecycle |
| `app/api/` | HTTP endpoints and dependencies |
| `app/auth/` | Authentication principal |
| `app/core/` | Security and application exceptions |
| `app/db/` | Database engine and session management |
| `app/models/` | SQLAlchemy ORM models |
| `app/schemas/` | Pydantic request and response schemas |
| `app/services/` | External integrations and business services |
| `app/constants/` | Shared application constants |

---

## Project Structure

```text
fastapi-python-boilerplate/
│
├── .agents/
├── .github/
├── .vscode/
│
├── agents/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── lifespan.py
│   ├── config.py
│   ├── logging_config.py
│   │
│   ├── api/
│   │   ├── deps.py
│   │   ├── exception_handlers.py
│   │   ├── rate_limit.py
│   │   └── v1/
│   │       ├── api.py
│   │       └── endpoints/
│   │           ├── auth.py
│   │           └── users.py
│   │
│   ├── auth/
│   │   └── principal.py
│   │
│   ├── constants/
│   │   ├── __init__.py
│   │   ├── api_paths.py
│   │   ├── auth.py
│   │   ├── db.py
│   │   └── http.py
│   │
│   ├── core/
│   │   ├── exceptions.py
│   │   └── security.py
│   │
│   ├── db/
│   │   └── session.py
│   │
│   ├── models/
│   │   └── user.py
│   │
│   ├── schemas/
│   │   ├── auth.py
│   │   └── user.py
│   │
│   └── services/
│       └── claude_client.py
│
├── backend/
├── config/
├── docs/
├── infrastructure/
├── k8s/
├── migrations/
├── monitoring/
├── policy/
├── reports/
├── schemas/
├── scripts/
├── security/
├── skills/
├── tests/
│
├── .env.example
├── .gitignore
├── alembic.ini
├── Dockerfile
├── requirements.txt
└── README.md
```

*Note: The tree highlights the documented application modules and repository-level directories. Individual files may evolve as the project develops.*

---

## Requirements

- Python 3.10 or later.
- PostgreSQL with async driver support.
- Redis for production rate limiting.
- Git.
- pip and virtual environment support.

Optional development and deployment tools:

- Docker and Docker Compose.
- Ruff.
- Mypy.
- Pytest.
- Alembic.

---

## Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/ZyntroAI/fastapi-python-boilerplate.git

cd fastapi-python-boilerplate
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate the environment.

**Linux / macOS / Termux**

```bash
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip

pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and configure the database, authentication, Redis, and external API credentials.

### 5. Apply database migrations

```bash
alembic upgrade head
```

### 6. Start the development server

```bash
uvicorn app.main:app --reload
```

The API will be available at:

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI Schema: http://localhost:8000/openapi.json

---

## Environment Configuration

The following variables describe the primary application configuration.

| Variable | Description | Default |
|---|---|---|
| `DEBUG` | Enables development/debug mode | `true` in example; `false` in code |
| `API_V1_STR` | API version prefix | `/api/v1` |
| `CORS_ORIGINS` | Allowed CORS origins | `http://localhost:3000` |
| `SECRET_KEY` | JWT signing secret | Unset |
| `ALGORITHM` | JWT signing algorithm | `HS256` |
| `DATABASE_URL` | PostgreSQL connection URL | Local PostgreSQL DSN |
| `DB_POOL_SIZE` | Database connection pool size | `10` |
| `DB_MAX_OVERFLOW` | Maximum additional connections | `10` |
| `REDIS_URL` | Redis connection URL | Unset |
| `TRUSTED_PROXY_SET` | JSON array of trusted proxy IPs | `[]` |
| `ANTHROPIC_API_KEY` | Anthropic API credential | Unset |

See `.env.example` for the complete configuration reference.

### Important Configuration Notes

- `SECRET_KEY` must be configured before using JWT-protected endpoints.
- Redis is required during startup when `DEBUG=false`.
- Configure `TRUSTED_PROXY_SET` only with actual trusted proxy addresses.
- Use explicit production CORS origins.
- Never use development credentials in production.
- Keep secrets outside source control.

---

## Database & Migrations

The project uses SQLAlchemy 2.x asynchronous database access with PostgreSQL.

### Database Architecture

- Centralized ORM base class.
- Async SQLAlchemy engine.
- Shared asynchronous session factory.
- Tenant-aware session management.
- Transaction-local PostgreSQL configuration.
- Statement timeout support.

### Migration Commands

Check the current migration revision:

```bash
alembic current
```

Upgrade to the latest migration:

```bash
alembic upgrade head
```

Create a migration:

```bash
alembic revision --autogenerate -m "describe_change"
```

View migration history:

```bash
alembic history
```

Rollback one migration:

```bash
alembic downgrade -1
```

### PostgreSQL RLS

PostgreSQL Row-Level Security is used to enforce tenant-level data isolation.

Apply the project's RLS policies to the test database when running RLS integration tests:

```bash
psql "$TEST_DATABASE_URL" -f migrations/rls_policies.sql
```

`Base.metadata.create_all()` does not automatically create the policies defined in the SQL migration file.

---

## API Reference

### Core Endpoints

| Method | Endpoint | Authentication | Description |
|---|---|---|---|
| `GET` | `/health` | Public | Application liveness |
| `POST` | `/api/v1/auth/login` | Public | Authenticate and issue JWT |
| `POST` | `/api/v1/auth/session` | Bearer | Create authenticated session event |
| `GET` | `/api/v1/users/me` | Bearer | Get current user |
| `GET` | `/api/v1/users/{user_id}` | Owner only | Retrieve user |
| `PATCH` | `/api/v1/users/{user_id}` | Owner only | Update user |
| `GET` | `/api/v1/items` | Bearer | Retrieve tenant-scoped items |

### Health Check

```http
GET /health
```

Example response:

```json
{
  "status": "ok"
}
```

### Authentication

```http
POST /api/v1/auth/login
Content-Type: application/json
```

The login endpoint issues a JWT containing the relevant identity and authorization claims:

- `sub`
- `tenant_id`
- `roles`
- `scopes`

### Authenticated User

```http
GET /api/v1/users/me
Authorization: Bearer <access_token>
```

### OpenAPI Documentation

Interactive API documentation is generated from the FastAPI application.

- Swagger UI: `/docs`
- ReDoc: `/redoc`
- OpenAPI JSON: `/openapi.json`

---

## Authentication & Authorization

The authentication implementation is organized into three primary modules.

| Module | Responsibility |
|---|---|
| `app/core/security.py` | JWT signing, verification, and password hashing |
| `app/auth/principal.py` | Immutable authenticated principal |
| `app/api/deps.py` | Authentication and authorization dependencies |

### Principal Model

The immutable `Principal` represents the authenticated application identity.

It includes:

- User ID.
- Tenant ID.
- Roles.
- Scopes.

### Dependency Injection

The application exposes reusable dependencies:

- `CurrentPrincipal`
- `SessionDep`
- `require_roles`

Authentication and authorization should be enforced at the API boundary and within relevant business operations.

The application uses fail-closed behavior when required authentication configuration or identity information is unavailable.

---

## Multi-Tenant Security

Tenant isolation is implemented using PostgreSQL Row-Level Security and transaction-local tenant context.

### Security Principles

1. Derive tenant identity from verified authentication context.
2. Never trust client-supplied tenant identifiers for authorization.
3. Set tenant context within the database transaction.
4. Use RLS policies to enforce database-level isolation.
5. Ensure session cleanup and transaction rollback.
6. Test cross-tenant access restrictions.
7. Use least-privilege database permissions.

### Important

RLS policies must be configured correctly for the application's database roles.

The application should not rely exclusively on application-level filtering to enforce tenant isolation.

---

## Rate Limiting

Redis-backed rate limiting protects API endpoints against excessive requests.

The implementation in `app/api/rate_limit.py` provides:

- Atomic request counter increments.
- Expiration management.
- Trusted proxy IP resolution.
- Explicit trusted proxy configuration.

Client IP addresses forwarded through HTTP headers must only be trusted when they originate from configured proxies.

---

## AI Integration

The project includes an asynchronous Anthropic client.

**Implementation:** `app/services/claude_client.py`

### Capabilities

- Shared HTTP client infrastructure.
- Asynchronous outbound API requests.
- REST API communication.
- Server-Sent Events (SSE).
- Application lifecycle integration.

### Configuration

```env
ANTHROPIC_API_KEY=your_api_key
```

The Anthropic client is initialized through the application lifecycle when the required configuration is available.

API credentials must be stored securely and must never be committed to Git.

---

## Testing & Code Quality

The project uses automated testing and static analysis to maintain code quality.

### Run Tests

```bash
pytest
```

### Run Tests with Coverage

```bash
pytest --cov=app --cov-report=term-missing
```

### Python Compilation

```bash
python3 -m compileall -q app
```

### Ruff Formatting

```bash
ruff format .
```

### Ruff Linting

```bash
ruff check .
```

### Mypy Type Checking

```bash
mypy app
```

### Recommended Test Categories

| Category | Purpose |
|---|---|
| Unit Tests | Validate individual functions and services |
| Integration Tests | Validate database and Redis integrations |
| API Tests | Validate HTTP endpoints and responses |
| Authentication Tests | Verify JWT validation and authorization |
| RLS Tests | Verify tenant isolation |
| Rate Limit Tests | Verify atomic Redis behavior |
| Lifecycle Tests | Verify startup and shutdown cleanup |

### Testing Notes

Use `httpx.AsyncClient` with `ASGITransport` for asynchronous API tests:

```python
from httpx import ASGITransport, AsyncClient

async with AsyncClient(
    transport=ASGITransport(app=app),
    base_url="http://test",
) as client:
    response = await client.get("/health")
```

For PostgreSQL RLS integration tests, apply `migrations/rls_policies.sql` to the test database.

`Base.metadata.create_all()` does not create PostgreSQL RLS policies.

---

## Docker Development

The repository includes a Dockerfile for containerized application execution.

Build the image:

```bash
docker build -t fastapi-python-boilerplate .
```

Run the container:

```bash
docker run --rm -p 8000:8000 \
  --env-file .env \
  fastapi-python-boilerplate
```

The application entry point is:

```bash
uvicorn app.main:app
```

Ensure PostgreSQL and Redis are reachable from the container through the configured service addresses.

For production deployments, use a non-root container user, controlled image versions, health checks, and appropriate resource limits.

---

## Production Readiness

Before deploying to production, verify the following requirements.

### Application Configuration

- [ ] Set `DEBUG=false`.
- [ ] Configure a strong, randomly generated `SECRET_KEY`.
- [ ] Configure production `DATABASE_URL`.
- [ ] Configure `REDIS_URL`.
- [ ] Configure explicit `CORS_ORIGINS`.
- [ ] Configure `TRUSTED_PROXY_SET`.
- [ ] Validate all required environment variables.

### Database & Security

- [ ] Apply all Alembic migrations.
- [ ] Verify PostgreSQL RLS policies.
- [ ] Verify tenant isolation.
- [ ] Verify database role permissions.
- [ ] Verify JWT expiration and signature validation.
- [ ] Verify password hashing configuration.
- [ ] Verify authorization boundaries.
- [ ] Verify database statement timeouts.

### Infrastructure

- [ ] Configure database connection pool capacity.
- [ ] Configure Redis availability.
- [ ] Configure application health checks.
- [ ] Configure structured application logging.
- [ ] Configure monitoring and alerting.
- [ ] Configure backups and recovery procedures.
- [ ] Configure deployment rollback procedures.

### Supply Chain & CI/CD

- [ ] Enable GitHub Actions CI.
- [ ] Enable CodeQL security analysis.
- [ ] Enable dependency review.
- [ ] Enable secret scanning.
- [ ] Enable container vulnerability scanning.
- [ ] Pin GitHub Actions to trusted versions or immutable commit SHAs.
- [ ] Use least-privilege workflow permissions.
- [ ] Protect production deployment environments.

A checklist item should only be marked complete after its corresponding control has been verified.

---

## Development Guidelines

The project follows a modular development approach.

### Coding Standards

- Use Python type annotations.
- Prefer asynchronous functions for asynchronous I/O.
- Use Pydantic v2 for request and configuration validation.
- Use SQLAlchemy 2.x patterns.
- Keep API handlers focused on HTTP responsibilities.
- Move reusable business logic into services.
- Centralize shared constants.
- Avoid duplicated database engine and session configurations.
- Use dependency injection for shared resources.
- Add automated tests for new functionality.

### Configuration Standards

- Keep environment-specific settings outside source code.
- Use `.env.example` to document required variables.
- Never hardcode credentials.
- Validate critical production configuration at startup.

### Documentation Standards

- Document new modules and public interfaces.
- Update API documentation when endpoints change.
- Document database schema and migration changes.
- Keep architecture documentation synchronized with implementation.

See `ai.context.md` for existing architecture conventions and coding rules.

---

## Contributing

Contributions are welcome.

### Suggested Workflow

1. Fork the repository.
2. Create a feature branch.
3. Implement changes following existing conventions.
4. Add or update automated tests.
5. Run formatting, linting, and type checking.
6. Update relevant documentation.
7. Submit a Pull Request.

### Branch Naming

```text
feature/<feature-name>
fix/<issue-name>
security/<security-improvement>
docs/<documentation-update>
refactor/<module-name>
```

### Pull Request Expectations

- Clear description of the change.
- Relevant test coverage.
- No committed secrets.
- No unrelated architecture changes.
- Updated documentation where applicable.

---

## License

See the repository's `LICENSE` file for licensing terms.

---

## Maintainer

**ZyntroAI**

GitHub: https://github.com/ZyntroAI

Repository: https://github.com/ZyntroAI/fastapi-python-boilerplate

---

**Built with FastAPI, Python, PostgreSQL, Redis, and SQLAlchemy.**

### ข้อเสนอแนะก่อน Merge

ผมแนะนำให้ตรวจสอบ 5 จุดก่อนนำ README นี้ไปใช้จริง:

| Priority | รายการ         | เหตุผล                                       |
| -------- | -------------- | -------------------------------------------- |
| High     | Python version | ตรวจสอบ requires-python กับ requirements.txt |
| High     | Docker         | ตรวจสอบ Dockerfile และ entrypoint จริง       |
| High     | API endpoints  | ตรวจสอบ route registration                   |
| High     | RLS            | ตรวจสอบ migration และ database roles         |
| Medium   | License        | ตรวจสอบไฟล์ LICENSE ก่อนแสดง badge           |

Next recommended step: ปรับ README ให้สอดคล้องกับ `.github/workflows/ci.yml`, `requirements.txt`, `Dockerfile` และโครงสร้าง `.agents/` จริง เพื่อให้เอกสารเป็น Single Source of Truth สำหรับทั้ง Developers และ AI Coding Agents.
