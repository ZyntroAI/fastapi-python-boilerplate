ผมปรับ README.md ใหม่ให้เป็นเอกสารหลักของ Repository โดยรวม 3 ส่วนเข้าด้วยกัน ได้แก่

* FastAPI + React/TypeScript Boilerplate — Full-stack application architecture

* ZyntroAI Manus Runtime — Durable Multi-Tenant AI Agent Orchestration

* DevSecOps & CI/CD — Automated testing, security scanning, Docker และ deployment

ปรับเนื้อหาให้เป็นมาตรฐาน GitHub Repository Documentation รองรับทั้ง Developer, AI Coding Agents และ Contributors

# ZyntroAI FastAPI Python Boilerplate

[![Docker Build](https://github.com/ZyntroAI/fastapi-python-boilerplate/actions/workflows/docker-build.yml/badge.svg)](https://github.com/ZyntroAI/fastapi-python-boilerplate/actions/workflows/docker-build.yml)
[![CodeQL](https://github.com/ZyntroAI/fastapi-python-boilerplate/actions/workflows/codeql.yml/badge.svg)](https://github.com/ZyntroAI/fastapi-python-boilerplate/actions/workflows/codeql.yml)
[![CI](https://github.com/ZyntroAI/fastapi-python-boilerplate/actions/workflows/ci.yml/badge.svg)](https://github.com/ZyntroAI/fastapi-python-boilerplate/actions/workflows/ci.yml)
[![License](https://img.shields.io/github/license/ZyntroAI/fastapi-python-boilerplate)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-61DAFB.svg)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-Strict-3178C6.svg)](https://www.typescriptlang.org/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg)](https://www.docker.com/)

**Production-oriented Full-Stack Platform & Durable Multi-Tenant AI Agent Runtime**

A modular development platform by **ZyntroAI**, combining FastAPI, React, TypeScript, PostgreSQL, Docker, and AI agent orchestration.

Designed to provide a maintainable foundation for building secure APIs, scalable applications, and durable AI-powered workflows.

แพลตฟอร์ม Full-Stack สำหรับพัฒนาระบบ Backend, Frontend และ AI Agent โดยเน้น Modular Architecture, Security, Reliability และ Automated DevSecOps.

---

## Table of Contents

- [Overview](#overview)
- [Core Capabilities](#core-capabilities)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Requirements](#requirements)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [API Documentation](#api-documentation)
- [AI Agent Runtime](#ai-agent-runtime)
- [Frontend Development](#frontend-development)
- [Database and Migrations](#database-and-migrations)
- [Docker Deployment](#docker-deployment)
- [CI/CD and DevSecOps](#cicd-and-devsecops)
- [Testing and Quality](#testing-and-quality)
- [Security](#security)
- [Monitoring and Observability](#monitoring-and-observability)
- [Development Guidelines](#development-guidelines)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

---

# 1. Overview

## English

ZyntroAI FastAPI Python Boilerplate is a modular full-stack foundation for developing modern web applications and AI-powered backend services.

The platform combines:

- FastAPI REST API architecture.
- React and TypeScript frontend.
- PostgreSQL database integration.
- JWT-based authentication.
- Docker containerization.
- Automated CI/CD pipelines.
- Security scanning and dependency analysis.
- Durable multi-tenant AI agent execution.
- Task orchestration, retry, recovery, and evaluation.

The repository is designed to support both conventional application development and advanced AI agent workflows.

## ภาษาไทย

ZyntroAI FastAPI Python Boilerplate เป็นโครงสร้างพื้นฐานสำหรับพัฒนาระบบ Web Application และ AI Backend โดยแยกส่วนประกอบออกเป็นโมดูล สามารถพัฒนา ทดสอบ และติดตั้งใช้งานได้อย่างเป็นระบบ

เป้าหมายหลักคือการสร้างแพลตฟอร์มที่สามารถขยายไปสู่ระบบ AI Agent, Multi-Tenant Services และ Production Deployment ได้ในอนาคต

---

# 2. Core Capabilities

| Component | Description |
|---|---|
| FastAPI Backend | Modular REST API |
| React Frontend | Modern user interface |
| TypeScript | Static type safety |
| Authentication | JWT Bearer Token |
| PostgreSQL | Persistent relational storage |
| SQLAlchemy | Database ORM |
| Alembic | Database migrations |
| AI Agent Runtime | Durable task orchestration |
| Task Queue | Asynchronous execution |
| Transactional Outbox | Reliable event delivery |
| Approval Workflow | Human-in-the-loop control |
| Docker | Containerized deployment |
| Kubernetes | Container orchestration |
| GitHub Actions | CI/CD automation |
| DevSecOps | Automated security validation |
| Prometheus | Metrics collection |

---

# 3. Architecture

The platform follows a modular architecture with clearly separated responsibilities.

```text
                    ZyntroAI Platform
                           |
          +----------------+----------------+
          |                                 |
     Frontend Layer                    Backend Layer
          |                                 |
     React + TypeScript                 FastAPI
          |                                 |
     ShadCN UI                         API Router
     Tailwind CSS                      Middleware
     Vite                              Authentication
          |                                 |
          +----------------+----------------+
                           |
                    Service Layer
                           |
          +----------------+----------------+
          |                |                |
       Database        AI Runtime       Integration
          |                |                |
      PostgreSQL        Planner          GitHub API
      SQLAlchemy        Task Queue       AI Providers
      Alembic           Worker           Tool Adapters
                        Validator
                        Outbox
                           |
                    Infrastructure
                           |
                 Docker / Kubernetes
                           |
                  GitHub Actions
                           |
                 CI/CD & DevSecOps
```

## Architectural Principles

1. Modular architecture — Separate application responsibilities.
2. Single source of truth — Runtime owns task execution state.
3. Idempotency — Prevent duplicate task execution.
4. Reliability — Lease-based workers and bounded retries.
5. Tenant isolation — Separate tenant data and authorization.
6. Security by design — Validate configuration and protect secrets.
7. Observability — Logs, metrics, traces, and execution journals.
8. Automated quality gates — Validate changes before deployment.

---

# 4. Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12+, FastAPI |
| Frontend | React 18, TypeScript |
| Build Tool | Vite |
| UI Components | ShadCN UI |
| Styling | Tailwind CSS |
| Database | PostgreSQL 14+ |
| ORM | SQLAlchemy |
| Migration | Alembic |
| Authentication | JWT |
| Validation | Pydantic |
| Configuration | Pydantic Settings |
| Testing | Pytest |
| Linting | Ruff |
| Type Checking | Mypy |
| Security | Bandit, CodeQL |
| Container | Docker |
| Orchestration | Kubernetes |
| CI/CD | GitHub Actions |
| Monitoring | Prometheus |
| Optional Cache | Redis |
| Optional Telemetry | OpenTelemetry |

---

# 5. Project Structure

The following is the recommended logical structure. Individual directories and modules should be aligned with the actual implementation before being treated as existing components.

```text
fastapi-python-boilerplate/
│
├── app/
│   ├── main.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   ├── logging.py
│   │   └── exceptions.py
│   │
│   ├── api/
│   │   └── v1/
│   │       ├── router.py
│   │       └── endpoints/
│   │
│   ├── auth/
│   ├── db/
│   ├── models/
│   ├── schemas/
│   ├── repositories/
│   ├── services/
│   │
│   ├── engine/
│   │   ├── state_machine.py
│   │   ├── repository.py
│   │   ├── task_service.py
│   │   └── outbox.py
│   │
│   ├── worker/
│   ├── adapters/
│   ├── gateway/
│   ├── observability/
│   │
│   └── ai/
│       ├── agents/
│       ├── providers/
│       ├── tools/
│       └── workflows/
│
├── backend/
│
├── frontend/
│   └── src/
│       ├── components/
│       │   └── ui/
│       ├── lib/
│       │   ├── layout/
│       │   └── utils.ts
│       └── pages/
│           ├── Dashboard.tsx
│           └── ItemsPage.tsx
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── api/
│   ├── security/
│   └── e2e/
│
├── alembic/
├── migrations/
├── docker/
├── k8s/
├── scripts/
├── config/
├── docs/
│
├── .github/
│   ├── workflows/
│   ├── ISSUE_TEMPLATE/
│   └── PULL_REQUEST_TEMPLATE.md
│
├── .env.example
├── .gitignore
├── Dockerfile
├── compose.yaml
├── pyproject.toml
├── requirements.txt
└── README.md
```

**Note:** Avoid maintaining multiple independent FastAPI entry points unless they represent intentionally separate services.

---

# 6. Requirements

## Backend

- Python 3.12 or newer.
- PostgreSQL 14 or newer for production.
- Redis (optional).
- Docker and Docker Compose.
- Git.

## Frontend

- Node.js 20 or newer.
- npm.
- React 18.
- TypeScript.

## Recommended Development Environment

- Visual Studio Code.
- Python extension.
- Pylance.
- Docker extension.
- GitHub Actions extension.

---

# 7. Installation

## 7.1 Clone Repository

```bash
git clone https://github.com/ZyntroAI/fastapi-python-boilerplate.git

cd fastapi-python-boilerplate
```

## 7.2 Backend Setup

```bash
python -m venv .venv
```

Activate virtual environment.

Linux / macOS:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install --upgrade pip

pip install -e ".[dev,otel]"
```

If the repository uses `requirements.txt` instead:

```bash
pip install -r requirements.txt
```

## 7.3 Frontend Setup

```bash
cd frontend

npm install

npm run dev
```

---

# 8. Configuration

Application settings should be managed through environment variables and Pydantic Settings.

Create a local environment file using the repository's example template:

```bash
cp .env.example .env
```

Example configuration:

```dotenv
ENV=development

DATABASE_URL=postgresql+psycopg://app:password@localhost:5432/zyntroai

SECRET_KEY=replace-with-a-secure-random-secret

REDIS_URL=redis://localhost:6379/0

WORKER_ID=worker-local

WORKER_CONCURRENCY=4

LEASE_SECONDS=60

HEARTBEAT_SECONDS=15

MAX_ATTEMPTS=5

TASK_TIMEOUT_SECONDS=120

GITHUB_TOKEN=

MANUS_WEBHOOK=

MANUS_SECRET=
```

## Configuration Principles

- Never commit real secrets.
- Use `.env.example` for documentation.
- Validate required environment variables during startup.
- Use GitHub Secrets for CI/CD.
- Use Kubernetes Secrets or an approved secret manager for production.
- Reject insecure defaults in production.

**Important:** Example credentials are placeholders and must be replaced. Configuration variable names must match the actual Settings implementation.

---

# 9. Running the Application

## 9.1 Start Backend

```bash
uvicorn app.main:app \
  --host 127.0.0.1 \
  --port 8000 \
  --reload
```

## 9.2 Start Frontend

```bash
cd frontend

npm run dev
```

## 9.3 Start Worker

If the durable runtime worker is implemented:

```bash
python -m app.worker
```

## Local URLs

| Service | URL |
|---|---|
| Backend API | http://127.0.0.1:8000 |
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| Frontend | http://localhost:5173 |
| Prometheus Metrics | http://127.0.0.1:8000/metrics |

---

# 10. API Documentation

FastAPI automatically generates OpenAPI documentation.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/v1/tasks` | Submit agent task |
| GET | `/v1/tasks/{task_id}` | Retrieve task |
| POST | `/v1/approvals/{approval_id}/approve` | Approve task |
| GET | `/metrics` | Prometheus metrics |

The endpoints above describe the intended runtime API contract. Availability depends on the current router implementation.

## Example: Submit Agent Task

```bash
curl -X POST http://127.0.0.1:8000/v1/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "tool_name": "github",
    "arguments": {
      "method": "GET",
      "path": "/repos"
    },
    "idempotency_key": "demo-001",
    "max_attempts": 3
  }'
```

Example response:

```json
{
  "task_id": "example-task-id",
  "status": "queued",
  "idempotency_key": "demo-001"
}
```

---

# 11. ZyntroAI Manus — Durable Multi-Tenant Agent Runtime

The Manus Runtime extends the backend architecture with durable AI task orchestration.

## Core Components

| Module | Responsibility |
|---|---|
| Task Service | Task creation and idempotency |
| State Machine | Task lifecycle transitions |
| Repository | Persistence and lease validation |
| Worker Engine | Background task execution |
| Transactional Outbox | Reliable event delivery |
| Approval Flow | Human approval |
| Tool Adapters | External integrations |
| Gateway Registry | Tool discovery |
| Observability | Metrics and telemetry |

## Execution Architecture

```text
Client Request
      |
      v
Authentication
      |
      v
Tenant Resolution
      |
      v
Task Submission
      |
      v
Idempotency Check
      |
      v
Task Queue
      |
      v
Worker Lease
      |
      v
Planner
      |
      v
Skill / Tool Executor
      |
      v
Validation
      |
      +------> Retry / Recovery
      |
      v
Transactional Outbox
      |
      v
Execution Journal
      |
      v
Completed / Failed
```

## Task Lifecycle

```text
QUEUED
   |
   v
RUNNING
   |
   +----> RETRYING
   |         |
   |         v
   |       RUNNING
   |
   +----> WAITING_APPROVAL
   |         |
   |         v
   |       RUNNING
   |
   +----> COMPLETED
   |
   +----> FAILED
```

## Reliability Features

- Lease-based worker ownership.
- Heartbeat and lease renewal.
- Bounded retry attempts.
- Exponential backoff.
- Task timeout enforcement.
- Idempotent submission.
- Transactional event processing.
- Dead-letter handling.
- Deterministic event replay.
- Multi-tenant data isolation.

## Multi-Tenant Security

Production deployments should enforce tenant isolation at multiple levels:

1. Authentication and authorization.
2. Tenant-scoped database queries.
3. PostgreSQL Row-Level Security.
4. Tenant-aware worker execution.
5. Audit logging.
6. Restricted tool permissions.

---

# 12. Frontend Development

The frontend uses React and TypeScript.

## UI Architecture

- React components.
- ShadCN UI components.
- Tailwind CSS.
- Vite development server.
- Shared layout components.
- Reusable utility functions.

## Example Structure

```text
frontend/src/
│
├── components/
│   └── ui/
│
├── lib/
│   ├── layout/
│   │   └── MainLayout.tsx
│   └── utils.ts
│
└── pages/
    ├── Dashboard.tsx
    └── ItemsPage.tsx
```

## Development Commands

```bash
npm install

npm run dev

npm run build

npm run lint

npx tsc --noEmit
```

Run only scripts that are defined in `frontend/package.json`.

---

# 13. Database and Migrations

PostgreSQL is the recommended production database.

The project uses SQLAlchemy for ORM and Alembic for schema migrations.

## Run Migrations

```bash
alembic upgrade head
```

## Create Migration

```bash
alembic revision --autogenerate -m "add task tables"
```

## Rollback

```bash
alembic downgrade -1
```

Production migrations should be reviewed before deployment.

SQLite may be used for local experimentation where supported, but production runtime deployments should use PostgreSQL.

---

# 14. Docker Deployment

## Build Image

```bash
docker build -t zyntroai-fastapi:latest .
```

## Run Container

```bash
docker run --rm \
  -p 8000:8000 \
  --env-file .env \
  zyntroai-fastapi:latest
```

## Docker Compose

Development:

```bash
docker compose up --build
```

Production:

```bash
docker compose -f docker/compose.prod.yml up -d
```

Use the Compose files that actually exist in the repository.

## Production Requirements

- Non-root container user.
- Pinned dependencies.
- Health checks.
- No development reload mode.
- Externalized secrets.
- Persistent database storage.
- Resource limits.
- Container vulnerability scanning.

---

# 15. CI/CD and DevSecOps

GitHub Actions provides automated validation for repository changes.

See:

[docs/CI_CD.md](docs/CI_CD.md)

## Automated Quality Gates

| Workflow | Responsibility |
|---|---|
| CI | Main integration pipeline |
| Python Matrix | Python compatibility |
| Lint | Ruff linting |
| Type Check | Mypy |
| Test | Pytest |
| Coverage | Test coverage |
| CodeQL | Static security analysis |
| Secret Scan | Secret detection |
| Dependency Review | Dependency risk analysis |
| Docker Build | Container build verification |
| Docker Scan | Container vulnerability scanning |
| Image Attestation | Artifact provenance |
| Deploy Dev | Development deployment |
| Deploy UAT | UAT deployment |
| Release | Versioned release |

The table represents the recommended workflow responsibilities. Actual workflow availability and filenames should be verified in `.github/workflows/`.

## CI/CD Principles

1. Run checks before merging.
2. Require successful tests.
3. Scan dependencies and source code.
4. Apply least-privilege workflow permissions.
5. Protect production environments.
6. Separate development, UAT, and production.
7. Generate and verify build provenance.
8. Keep deployment credentials outside source code.

## Branch Strategy

```text
main
 |
 +---- develop
          |
          +---- feature/*
          |
          +---- fix/*
          |
          +---- security/*
```

Recommended policies:

- `main`: Production-ready code.
- `develop`: Integration branch.
- `feature/*`: New functionality.
- `fix/*`: Bug fixes.
- `security/*`: Security patches.

---

# 16. Testing and Quality

## Python Testing

```bash
pytest
```

## Coverage

```bash
pytest --cov=app --cov-report=term-missing
```

## Ruff

```bash
ruff check .

ruff format --check .
```

## Mypy

```bash
mypy app
```

## Security Analysis

```bash
bandit -r app

pip-audit
```

## Frontend Validation

```bash
cd frontend

npx tsc --noEmit

npm run lint

npm run build
```

## Quality Requirements

- Tests must pass before merging.
- New features should include tests.
- Security-sensitive code must receive review.
- Type checking should be enabled.
- Dependencies should be reviewed.
- Test failures must not be hidden or ignored.

---

# 17. Security

Security is a core engineering requirement.

## Security Controls

| Area | Recommended Control |
|---|---|
| Authentication | JWT validation |
| Authorization | Role and tenant-based access |
| Secrets | GitHub Secrets / Secret Manager |
| Database | PostgreSQL RLS |
| Dependencies | Dependabot / pip-audit |
| Static Analysis | CodeQL / Bandit |
| Container | Trivy |
| CI/CD | Least-privilege permissions |
| API | Input validation and rate limiting |
| Audit | Structured security logs |

## Security Policy

Please report vulnerabilities responsibly.

See:

- [SECURITY.md](SECURITY.md)
- [GitHub Security Advisories](https://github.com/ZyntroAI/fastapi-python-boilerplate/security/advisories)

Never commit:

- API keys.
- JWT secrets.
- Database passwords.
- Provider credentials.
- Production environment files.

---

# 18. Monitoring and Observability

The platform is designed to support application monitoring and AI execution observability.

## Metrics

Recommended metrics include:

- HTTP request count.
- API request latency.
- Task queue depth.
- Task execution duration.
- Task retry count.
- Worker heartbeat.
- Lease expiration.
- Outbox processing failures.
- Provider error rate.
- Approval waiting time.

## Observability Stack

```text
FastAPI
   |
   +---- Structured Logs
   |
   +---- Prometheus Metrics
   |
   +---- OpenTelemetry
   |
   +---- Execution Journal
   |
   +---- Error Monitoring
```

OpenTelemetry integration is optional and requires the corresponding dependencies and exporter configuration.

---

# 19. Development Guidelines

All contributors and AI coding agents should follow these principles.

## Code Quality

- Follow Python PEP 8.
- Use type hints.
- Prefer small, reusable modules.
- Avoid unnecessary duplicated logic.
- Keep configuration centralized.
- Use asynchronous operations appropriately.
- Validate all external inputs.

## Architecture

- Preserve existing working architecture.
- Avoid creating duplicate application entry points.
- Keep API, service, repository, and database responsibilities separate.
- Use migrations for database schema changes.
- Keep tenant boundaries explicit.

## Pull Requests

Every pull request should include:

1. Description of changes.
2. Reason for the changes.
3. Files affected.
4. Tests added or updated.
5. Security implications.
6. Deployment considerations.

## AI Coding Agent Instructions

Before modifying the repository, AI agents should:

1. Read `README.md`.
2. Read `pyproject.toml`.
3. Inspect the existing project structure.
4. Identify the actual FastAPI entry point.
5. Review relevant tests.
6. Check existing GitHub Actions workflows.
7. Preserve existing functionality.
8. Implement the smallest safe change.
9. Run relevant validation commands.
10. Report test results accurately.

Do not claim tests passed unless they have actually been executed successfully.

---

# 20. Roadmap

| Phase | Objective | Status |
|---|---|---|
| Phase 1 | FastAPI Boilerplate | Foundation |
| Phase 2 | Authentication and Database | Development |
| Phase 3 | React and TypeScript Frontend | Development |
| Phase 4 | Docker and Containerization | Development |
| Phase 5 | CI/CD Automation | Development |
| Phase 6 | Security Hardening | In Progress |
| Phase 7 | Durable Agent Runtime | Planned / Integration |
| Phase 8 | Multi-Tenant Isolation | Planned / Integration |
| Phase 9 | Observability and Evaluation | Planned |
| Phase 10 | Kubernetes Production Deployment | Planned |

Roadmap statuses should be updated to reflect verified implementation and release evidence.

---

# 21. Contributing

Contributions are welcome.

Before submitting changes:

```bash
git checkout develop

git pull origin develop

git checkout -b feature/your-feature
```

Run validation:

```bash
ruff check .

ruff format --check .

pytest

mypy app
```

Submit a Pull Request against the appropriate integration branch.

See [CONTRIBUTING.md](CONTRIBUTING.md) for additional guidelines.

---

# 22. License

This project is maintained by **ZyntroAI**.

See the [LICENSE](LICENSE) file for licensing information.

---

# 23. Project Links

| Resource | Link |
|---|---|
| GitHub Repository | https://github.com/ZyntroAI/fastapi-python-boilerplate |
| Issues | https://github.com/ZyntroAI/fastapi-python-boilerplate/issues |
| Pull Requests | https://github.com/ZyntroAI/fastapi-python-boilerplate/pulls |
| Security | https://github.com/ZyntroAI/fastapi-python-boilerplate/security |
| Actions | https://github.com/ZyntroAI/fastapi-python-boilerplate/actions |

---

<p align="center">

**Built with engineering principles by ZyntroAI**

*Modular Architecture · Durable AI Runtime · Security · Automation · Scalability*

</p>

### รายการที่ควรตรวจสอบก่อน Commit

README นี้เป็นเอกสารเป้าหมายที่จัดระเบียบใหม่ โดยมีบางส่วนที่ต้องตรวจสอบกับไฟล์จริงก่อนเผยแพร่

| รายการ              | ไฟล์ที่ต้องตรวจสอบ                    |
| ------------------- | ------------------------------------- |
| FastAPI Entry Point | app/main.py                           |
| Configuration       | app/config.py หรือ app/core/config.py |
| Python Version      | pyproject.toml                        |
| Frontend Scripts    | frontend/package.json                 |
| Docker Compose      | docker/compose.prod.yml               |
| CI Workflow         | .github/workflows/ci.yml              |
| CodeQL Workflow     | .github/workflows/codeql.yml          |
| Security Policy     | SECURITY.md                           |
| License             | LICENSE                               |
| Contribution Guide  | CONTRIBUTING.md                       |

ข้อควรระวัง: Badge ของ CI และ CodeQL จะต้องตรงกับชื่อ Workflow ที่มีอยู่จริงใน Repository ส่วน Roadmap และความสามารถของ Manus Runtime ไม่ควรระบุว่าเสร็จสมบูรณ์จนกว่าจะตรวจสอบ Implementation แล้ว

### ขั้นตอนถัดไปที่แนะนำ

ผมแนะนำให้ดำเนินการต่อโดยสร้างเอกสารประกอบอีก 4 ไฟล์ให้สอดคล้องกับ README:

* `docs/ARCHITECTURE.md` — System Architecture และ Module Responsibilities

* `docs/CI_CD.md` — Workflow Architecture และ Deployment Pipeline

* `docs/SECURITY.md` — Security Controls และ Hardening Checklist

* `CONTRIBUTING.md` — Developer และ AI Agent Contribution Guidelines

ทั้งหมดจะใช้มาตรฐานเอกสารเดียวกัน เพื่อให้ Repository มี Documentation ที่สอดคล้องกับโค้ดจริงและตรวจสอบได้ในระยะยาว
