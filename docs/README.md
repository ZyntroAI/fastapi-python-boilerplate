## CI/CD Status

[![Docker Build](https://github.com/ZyntroAI/fastapi-python-boilerplate/actions/workflows/docker-build.yml/badge.svg)](https://github.com/ZyntroAI/fastapi-python-boilerplate/actions/workflows/docker-build.yml)

# ZyntroAI Manus — Durable Multi-Tenant Agent Runtime

A durable, multi-tenant agent orchestration runtime that safely executes,
recovers, retries, and evaluates AI agent tasks across providers. This package
(`zyntroai-manus-runtime`) contains the FastAPI submission API, the lease-based
worker engine, the transactional outbox, the approval flow, and tool adapters.

## Core Design Principles

1. **The runtime is the source of truth for task state** — agents never track state externally.
2. **Idempotency everywhere** — repeated submissions cannot duplicate execution.
3. **Atomic inbox → outbox transactions** to prevent lost events.
4. **Deterministic event replay** for debugging, evaluation, and audit.
5. **Strict tenant isolation** — PostgreSQL Row-Level Security in production.
6. **Circuit breakers and bounded retries** to protect against provider outages.

## Project Structure

```text
zyntroai-manus-runtime/
├── app/
│   ├── main.py                 # FastAPI application and routes
│   ├── config.py               # Pydantic settings (env / .env)
│   ├── adapters/               # External tool adapters (GitHub, …)
│   ├── engine/                 # State machine, repository, task service, outbox
│   ├── gateway/registry.py      # Tool registry and discovery
│   ├── observability/metrics.py # Prometheus metrics + optional OTLP export
│   └── auth/                   # Tenant and actor dependencies
├── migrations/                 # Alembic migrations
├── tests/                      # pytest suites (asyncio auto mode)
├── docker/                     # Images and helper entrypoints
└── pyproject.toml
```
fastapi-python-boilerplate/
├── frontend/
│   ├── src/
│   │   ├── components/           ✨ NEW (ShadCN UI)
│   │   │   └── ui/
│   │   ├── lib/
│   │   │   ├── layout/
│   │   │   │   └── MainLayout.tsx ✨ UPDATED
│   │   │   └── utils.ts
│   │   └── pages/
│   │       ├── Dashboard.tsx      ✨ UPDATED
│   │       └── ItemsPage.tsx      ✨ UPDATED
│   ├── tailwind.config.js         ✨ NEW
│   ├── postcss.config.js          ✨ NEW
│   └── components.json
└── ...



| Module | Responsibility |
| --- | --- |
| `app.main` | HTTP API: task submit/get, approvals, health, metrics |
| `app.engine.state_machine` | Valid task transitions and terminal states |
| `app.engine.repository` | Lease-guarded finalization, retries, reads |
| `app.engine.task_service` | Task creation and idempotency handling |
| `app.engine.outbox` | Atomic claim, retry, dead-letter, retention cleanup |
| `app.adapters` | External tool adapters |
| `app.gateway.registry` | Tool registry and discovery listing |
| `app.observability.metrics` | Prometheus metrics plus optional OTLP export |
| `app.config` | Settings loaded from environment variables / `.env` |

## Requirements

- Python ≥ 3.11
- PostgreSQL ≥ 14 for the runtime (SQLite only for local experimentation)
- Redis (optional, for caching)

## Install

```bash
python -m venv .venv

# Linux/macOS
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1

pip install -e ".[dev,otel]"
```

- `dev` adds pytest, pytest-asyncio, ruff, mypy, testcontainers, pip-audit.
- `otel` adds the OpenTelemetry OTLP exporter (optional).

Copy an `.env` template if the repository provides one, then fill in the values;
unknown environment variables are ignored.

## Configuration

Settings load from environment variables first, then a local `.env` file.

| Variable | Purpose | Default |
| --- | --- | --- |
| `DATABASE_URL` / `database_url` | Postgres DSN; non-SQLite required in production | `postgresql+psycopg://manus:manus@localhost:5432/manus` |
| `WORKER_ID` | Worker identity recorded on leases | `worker-local` |
| `WORKER_CONCURRENCY` | Concurrent worker tasks (1–64) | `4` |
| `LEASE_SECONDS` | Task lease duration | `60` |
| `HEARTBEAT_SECONDS` | Lease renewal interval (must be < `LEASE_SECONDS`) | `15` |
| `MAX_ATTEMPTS` | Maximum attempts before failure / dead-letter | `5` |
| `RETRY_BASE_SECONDS`, `RETRY_MAX_SECONDS` | Exponential backoff bounds | `2`, `300` |
| `TASK_TIMEOUT_SECONDS` | Per-task execution timeout | `120` |
| `GITHUB_TOKEN` | Enables the GitHub adapter when set | unset |
| `MANUS_WEBHOOK`, `MANUS_SECRET` | Manus provider adapter credentials | unset |

Production guards: startup rejects the default JWT secret and any SQLite URL
when `ENV=production`.

## Run Locally

**Terminal 1 — API:**

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

- Swagger UI: <http://127.0.0.1:8000/docs>
- ReDoc: <http://127.0.0.1:8000/redoc>

**Terminal 2 — Worker:**

```bash
python -m app.worker
# Expected: worker started, polling the queue and renewing leases.
```

**Submit a task:**

```bash
curl -X POST http://127.0.0.1:8000/v1/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "tool_name": "github",
    "arguments": {"method": "GET", "path": "/repos"},
    "idempotency_key": "demo-001",
    "max_attempts": 3
  }'
```

Response:

```json
{
  "task_id": "7c9e9f2a-…",
  "status": "queued",
  "idempotency_key": "demo-001"
}
```

**Fetch a task:**

```bash
curl http://127.0.0.1:8000/v1/tasks/<TASK_ID>
```

## API Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Liveness probe |
| `POST` | `/v1/tasks` | Submit a task (idempotency key optional) |
| `GET` | `/v1/tasks/{task_id}` | Fetch one task for the caller's tenant |
| `POST` | `/v1/approvals/{approval_id}/approve` | Approve a pending approval |
| `GET` | `/metrics` | Prometheus exposition (see `app.observability.metrics`) |

Tenant and actor identity are resolved in `app.auth.dependencies`; send the
headers required by your authentication setup.

## Tests and Quality Checks

```bash
pytest                      # all tests (asyncio mode: auto)
ruff check .                # lint
ruff format --check .       # formatting check
mypy app                    # type checks
```

## Production Deployment

1. Point `DATABASE_URL` at Postgres and run migrations:

   ```bash
   alembic upgrade head
   ```

2. Start the API and worker with the production compose file:

   ```bash
   docker compose -f docker/compose.prod.yml up -d
   ```

3. Set secrets explicitly (`GITHUB_TOKEN`, provider keys, database password);
   do not rely on `.env` files inside containers.
4. Scrape `/metrics`; call `setup_otlp(...)` with the OTLP endpoint when the
   optional `otel` extra is installed.

## Package Metadata

Keep the package version in `app/__init__.py`:

```python
__version__ = "1.4.0"
```

## Roadmap

- Sprint 1 — Local durable runtime MVP
- Sprint 2 — Leases, retry, recovery
- Sprint 3 — Manus provider integration
- Sprint 3.1 — Durable webhook inbox, approvals
- Sprint 3.2 — Transactional outbox, deterministic replay
- Sprint 4 — PostgreSQL multi-tenant runtime with RLS
- Sprint 5 — Observability, evaluation, production hardening
- Sprint 6 — Horizontal scaling, circuit breakers, multi-provider routing, tenant onboarding
- Release — Production rollout, SLO/SLA monitoring, continuous evaluation
# ⚡ FastAPI + React/TypeScript Boilerplate

Production-ready full-stack boilerplate with authentication, PostgreSQL, and Docker support.

## 📦 Tech Stack
- **Backend:** FastAPI + Python + PostgreSQL + SQLAlchemy
- **Frontend:** React 18 + TypeScript + Vite
- **Auth:** JWT Bearer Tokens
- **Proxy:** Nginx (production)
- **Containerization:** Docker & Docker Compose

## 🚀 Quick Start

### Option A — Local Development
```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Frontend (new terminal)
cd frontend
cp .env.development .env
npm install
npm run dev
## CI/CD

See [docs/CI_CD.md](docs/CI_CD.md) for full pipeline architecture, branch strategy, review guidelines, and troubleshooting.

### Automated Checks

- **Ruff** — Linting (`ruff check .`) and formatting (`ruff format --check .`)
- **Pytest** — Automated unit and integration test suite
- **Coverage** — Test coverage reporting (`pytest --cov`)
- **Docker Build** — Container image build verification
- **Bandit** — Python static security analysis
- **Trivy** — Filesystem and dependency vulnerability scanning (`CRITICAL` and `HIGH` severity)
- **CodeQL** — Deep semantic code analysis for Python security vulnerabilities
- **Auto Label** — Automatic PR labeling based on changed file paths
- **Auto Merge** — Automated squash merge once all required checks pass, reviews are approved, conflicts are resolved, and the `automerge` label is applied
