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
# 🔍 รายงานตรวจสอบโครงสร้างโปรเจกต์ ZyntroAI

**Repository:** [ZyntroAI/fastapi-python-boilerplate](https://github.com/ZyntroAI/fastapi-python-boilerplate)  
**Branch:** `main`  
**ประเภท:** Python / FastAPI / AI Backend  
**วันที่ตรวจสอบ:** 17 ธันวาคม 2026

## 📋 สรุปผลการตรวจสอบ

ผมตรวจสอบโครงสร้างโฟลเดอร์หลัก ไฟล์เริ่มต้นระบบ การตั้งค่า API ฐานข้อมูล Docker การทดสอบ และ GitHub Actions จาก Repository จริงแล้ว

### 🚨 ข้อสรุปสำคัญ

**โปรเจกต์มีองค์ประกอบของระบบขนาดใหญ่ แต่โครงสร้างปัจจุบันยังไม่พร้อมสำหรับการนำขึ้นใช้งานจริงโดยไม่แก้ไข**

พบปัญหาสำคัญ ได้แก่

- มีจุดเริ่มต้น FastAPI หลายแห่ง
- โครงสร้าง Backend ซ้ำซ้อน
- มีข้อผิดพลาดที่ทำให้ระบบเริ่มทำงานไม่ได้
- การตั้งค่าระหว่างโมดูลไม่ตรงกัน
- มีไฟล์สภาพแวดล้อมที่ต้องตรวจสอบความปลอดภัย
- มี GitHub Actions หลายชุดที่ควรจัดระเบียบใหม่

ข้อสรุปนี้มาจากการตรวจสอบโครงสร้างและการอ่านโค้ดบางส่วน ยังไม่ได้รันการทดสอบทั้งหมดของ Repository

---

# 1. วิเคราะห์โครงสร้างโปรเจกต์

## 1.1 โครงสร้างหลักที่พบ

| โฟลเดอร์ | หน้าที่ที่คาดหมาย | ผลตรวจสอบ |
|---|---|---|
| `app/` | ระบบ FastAPI หลัก | ⚠️ มีโมดูลจำนวนมาก |
| `backend/` | ระบบ Backend อีกชุด | ⚠️ ซ้ำซ้อนกับ app |
| `src/` | ซอร์สโค้ดและส่วนประกอบ | ⚠️ มี app อีกชุด |
| `frontend/` | ส่วนติดต่อผู้ใช้งาน | ✅ มีโครงสร้างแยก |
| `tests/` | ทดสอบระบบ | ✅ มีชุดทดสอบหลายประเภท |
| `alembic/` | จัดการการเปลี่ยนแปลงฐานข้อมูล | ✅ มีอยู่ |
| `config/` | การตั้งค่าระบบ | ⚠️ ต้องตรวจสอบความซ้ำซ้อน |
| `docker/` | การทำงานผ่าน Container | ✅ มีอยู่ |
| `k8s/` | การติดตั้งบน Kubernetes | ✅ มีอยู่ |
| `.github/` | ระบบอัตโนมัติบน GitHub | ⚠️ มี Workflow หลายชุด |
| `docs/` | เอกสารประกอบ | ✅ มีอยู่ |

ข้อมูลจากโครงสร้าง Repository ที่ตรวจสอบโดยตรง [1]()[2]()[3]()[4]()

### 🔴 ปัญหา: โครงสร้าง Backend ซ้ำซ้อน

พบตำแหน่งที่เกี่ยวข้องกับแอปพลิเคชัน เช่น

```text
main.py
app/main.py
backend/app/main.py
src/app/
```

จุดนี้สำคัญมาก เพราะผู้พัฒนาอาจไม่ทราบว่าไฟล์ไหนเป็นจุดเริ่มต้นระบบจริง

**คำแนะนำ:** เลือก FastAPI Application หลักเพียงชุดเดียว แล้วกำหนดหน้าที่ของโมดูลอื่นให้ชัดเจน

---

# 2. ตรวจสอบจุดเริ่มต้นระบบ FastAPI

## 🔴 Critical: พบข้อผิดพลาดใน API Router

ไฟล์ที่เกี่ยวข้อง:

`app/api/v1/api.py`

พบโค้ดลักษณะนี้:

```python
from fastapi import APIRouter

from app.api.v1.endpoints import auth, users
from app.api.v1.endpoints import auth, items, users

api_router.include_router(items.router)

api_router = APIRouter()
```

### ปัญหา

มีการเรียกใช้ `api_router` ก่อนประกาศตัวแปร

จึงมีโอกาสเกิดข้อผิดพลาด:

```text
NameError: name 'api_router' is not defined
```

นี่เป็นข้อผิดพลาดที่ยืนยันได้จากลำดับคำสั่งในไฟล์ [5]()

### ✅ วิธีแก้ไขที่แนะนำ

```python
from fastapi import APIRouter

from app.api.v1.endpoints import auth, items, users

api_router = APIRouter()

api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentication"],
)

api_router.include_router(
    users.router,
    prefix="/users",
    tags=["Users"],
)

api_router.include_router(
    items.router,
    prefix="/items",
    tags=["Items"],
)
```

ตัวอย่างนี้เป็นแนวทางแก้ไขที่ต้องตรวจสอบเส้นทางภายใน `items.router` ก่อนนำไปใช้ เพื่อไม่ให้เกิดเส้นทางซ้ำ

---

# 3. ตรวจสอบระบบ Configuration

## 🔴 Critical: ชื่อตัวแปรการตั้งค่าไม่สอดคล้องกัน

ตรวจสอบไฟล์:

- `app/config.py`
- `app/main.py`
- `app/lifespan.py`
- `app/db/session.py`

พบข้อขัดแย้งดังนี้

| จุดเรียกใช้งาน | สิ่งที่พบ | ปัญหา |
|---|---|---|
| `app/main.py` | `settings.is_production` | ไม่มีใน Settings ที่อ่าน |
| `app/lifespan.py` | `settings.redis_url` | ไม่มีใน Settings ที่อ่าน |
| `app/lifespan.py` | `settings.anthropic_api_key` | ไม่มีใน Settings ที่อ่าน |
| `app/lifespan.py` | `settings.anthropic_timeout_seconds` | ไม่มีใน Settings ที่อ่าน |
| `app/db/session.py` | `settings.database_url` | Settings ประกาศ `DATABASE_URL` |
| `app/db/session.py` | `settings.db_pool_pre_ping` | ไม่มีใน Settings ที่อ่าน |

นี่เป็นปัญหาระดับโครงสร้าง ไม่ใช่เพียงเรื่องการจัดรูปแบบโค้ด [6]()[7]()[8]()[9]()

### แนวทางแก้ไข

ผมแนะนำให้สร้างมาตรฐาน Configuration เพียงชุดเดียว เช่น

```python
from pydantic import SecretStr
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    environment: str = "local"

    database_url: str
    secret_key: SecretStr

    redis_url: str | None = None
    anthropic_api_key: SecretStr | None = None

    anthropic_timeout_seconds: float = 30.0

    db_pool_size: int = 20
    db_max_overflow: int = 10
    db_pool_timeout: int = 30
    db_pool_recycle: int = 3600
    db_pool_pre_ping: bool = True

    @property
    def is_production(self) -> bool:
        return self.environment == "production"
```

**สำคัญ:** ต้องปรับชื่อที่เรียกใช้ในโมดูลต่าง ๆ ให้ตรงกันทั้งหมด ไม่ควรเปลี่ยนเฉพาะไฟล์ Configuration

---

# 4. ตรวจสอบระบบ Backend

พบว่ามี Backend อย่างน้อยสองชุดที่สร้าง FastAPI Application แยกจากกัน

### ชุดที่ 1

`app/main.py`

มีการประกอบระบบผ่าน:

- `create_app()`
- ระบบจัดการอายุการทำงานของแอป
- API Router
- CORS
- Exception Handler
- Health Check

โดยรวมเป็นแนวทางการออกแบบที่ดี [6]()

### ชุดที่ 2

`backend/app/main.py`

มีการสร้าง:

```python
app = FastAPI()
```

พร้อมการตั้งค่า Sentry และระบบบันทึกการทำงาน [10]()

### ⚠️ ความเสี่ยง

การมีแอปสองชุดไม่ใช่ข้อผิดพลาดเสมอไป หากตั้งใจทำหลายบริการ

แต่ถ้าเป็นบริการเดียวกัน จะทำให้:

1. การตั้งค่าระบบไม่ตรงกัน
2. การทดสอบครอบคลุมผิดแอป
3. การติดตั้งใช้งานเลือกไฟล์ผิด
4. การแก้ไขระบบต้องแก้หลายตำแหน่ง

**คำแนะนำ:** ใช้ `app/main.py` เป็นจุดเริ่มต้นหลักตาม Dockerfile ปัจจุบัน และพิจารณาย้ายส่วน Observability จาก Backend อีกชุดเข้ามาอย่างเป็นระบบ

---

# 5. ตรวจสอบ Docker และฐานข้อมูล

## 🟠 สิ่งที่ทำได้ดี

Dockerfile ใช้:

```dockerfile
FROM python:3.12-slim
```

และกำหนดคำสั่งเริ่มต้นเป็น:

```dockerfile
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

จึงสอดคล้องกับการเลือก `app/main.py` เป็นจุดเริ่มต้นหลัก [11]()

## 🔴 ปัญหาที่ควรแก้

ใน `docker-compose.yml` มีการตั้งค่า `SECRET_KEY` เป็นค่าตัวอย่างที่มีความยาวไม่ถึง 32 ตัวอักษร ขณะที่ `app/config.py` กำหนดความยาวขั้นต่ำไว้ 32 ตัวอักษร

จึงมีความเสี่ยงที่ระบบจะตรวจสอบการตั้งค่าไม่ผ่าน

นอกจากนี้ยังพบ:

- รหัสผ่านฐานข้อมูลตัวอย่าง
- การใช้ `--reload` ในคำสั่งเริ่มระบบ
- การเปิดพอร์ตฐานข้อมูลออกมาที่เครื่อง Host
- การใช้ Volume เชื่อมซอร์สโค้ดเข้า Container

การตั้งค่าเหล่านี้เหมาะกับการพัฒนาในเครื่องมากกว่าระบบ Production [12]()[7]()

### คำแนะนำ

ควรแยกเป็น:

- `compose.yaml` สำหรับโครงสร้างพื้นฐานร่วม
- `compose.dev.yaml` สำหรับการพัฒนา
- `compose.prod.yaml` สำหรับระบบใช้งานจริง

โดยให้ระบบ Production รับรหัสผ่านและกุญแจลับผ่านระบบจัดการ Secrets

---

# 6. ตรวจสอบความปลอดภัย

## 🔴 Priority 0: ไฟล์สภาพแวดล้อม

พบไฟล์ที่ต้องตรวจสอบ ได้แก่

- `.env`
- `.env.local`
- `.env.test`
- `frontend/.env`
- `frontend/.env.production`

ไฟล์เหล่านี้ปรากฏในรายการไฟล์ของ Repository [1]()[13]()[14]()

**ผมยังไม่ได้ยืนยันว่าภายในมีรหัสผ่านหรือกุญแจ API จริงหรือไม่**

อย่างไรก็ตาม ควรดำเนินการดังนี้:

1. ตรวจสอบว่ามีข้อมูลลับจริงหรือไม่
2. หากพบข้อมูลลับ ให้ยกเลิกและออกกุญแจใหม่
3. ลบข้อมูลลับออกจากไฟล์ที่ติดตามด้วย Git
4. ตรวจสอบประวัติ Commit
5. ใช้ GitHub Secrets สำหรับระบบอัตโนมัติ
6. เปิด Secret Scanning และตรวจสอบผล

การเพิ่ม `.env` ใน `.gitignore` ไม่ได้ลบไฟล์ที่เคยถูกบันทึกในประวัติ Git แล้ว

---

# 7. ตรวจสอบระบบทดสอบ

พบไฟล์ทดสอบหลายกลุ่ม ได้แก่

- `tests/unit/`
- `tests/api/`
- `tests/e2e/`
- `tests/security/`
- `backend/tests/`
- `app/tests/`

รวมถึงไฟล์สำหรับทดสอบ Authentication, Rate Limiting, AI Agent และบริการอื่น ๆ [15]()[16]()[3]()

### ✅ ข้อดี

มีการเตรียมโครงสร้างรองรับการทดสอบหลายระดับ

### ⚠️ สิ่งที่ต้องแก้

ไฟล์ `pyproject.toml` กำหนด:

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
```

จึงควรตรวจสอบว่าการทดสอบภายใต้ `app/tests/` และ `backend/tests/` ถูกเรียกใช้งานครบตามที่ต้องการหรือไม่ [17]()

### แนวทางที่แนะนำ

จัดชุดทดสอบให้ชัดเจน:

- `tests/unit/` ทดสอบฟังก์ชัน
- `tests/integration/` ทดสอบการเชื่อมต่อบริการ
- `tests/api/` ทดสอบ API
- `tests/security/` ทดสอบเงื่อนไขด้านความปลอดภัย
- `tests/e2e/` ทดสอบการทำงานตั้งแต่ต้นจนจบ

---

# 8. ตรวจสอบ GitHub Actions

พบ Workflow หลายชุด เช่น

- `ci.yml`
- `ci_v2.yml`
- `codeql.yml`
- `codeql-analysis.yml`
- `codeql-analysis_v2.yml`
- `test.yml`
- `test_v2.yml`
- `deploy.yml`
- `deploy-production.yml`

การมีหลายไฟล์ไม่ได้หมายความว่าผิด แต่ควรตรวจสอบว่ามีหน้าที่ซ้ำกันหรือไม่ [18]()[19]()

## 🔴 พบปัญหาความเข้ากันได้ของ Python

ใน `pyproject.toml` กำหนด:

```toml
requires-python = ">=3.12"
```

แต่ Workflow `ci.yml` ทดสอบ:

```yaml
python-version: ["3.11", "3.12", "3.13"]
```

Python 3.11 จึงไม่ตรงกับเวอร์ชันขั้นต่ำที่โปรเจกต์ประกาศรองรับ [17]()[20]()

### แนวทางแก้ไข

ปรับรายการเวอร์ชันที่ทดสอบให้ตรงกับนโยบายการรองรับ Python ของโปรเจกต์

และรวมการตรวจสอบหลักให้เป็นระบบเดียว ได้แก่:

1. Ruff ตรวจสอบรูปแบบและข้อผิดพลาดของโค้ด
2. Mypy ตรวจสอบชนิดข้อมูล
3. Pytest ทดสอบการทำงาน
4. CodeQL ตรวจสอบปัญหาตามกฎ
5. Dependency Review ตรวจสอบแพ็กเกจ
6. Docker Build ตรวจสอบการสร้าง Container

---

# 9. โครงสร้างโปรเจกต์ที่ผมแนะนำ

สำหรับ ZyntroAI ผมแนะนำให้กำหนดโครงสร้างเป้าหมายดังนี้

```text
fastapi-python-boilerplate/
│
├── app/
│   ├── main.py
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
│   ├── models/
│   ├── schemas/
│   ├── services/
│   ├── repositories/
│   ├── db/
│   ├── middleware/
│   │
│   └── ai/
│       ├── agents/
│       ├── providers/
│       ├── tools/
│       └── workflows/
│
├── frontend/
│   ├── src/
│   └── package.json
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── api/
│   ├── security/
│   └── e2e/
│
├── alembic/
├── docker/
├── k8s/
├── scripts/
├── docs/
│
├── .github/
│   └── workflows/
│
├── pyproject.toml
├── requirements.txt
├── Dockerfile
├── compose.yaml
├── .env.example
└── README.md
```

นี่เป็น **โครงสร้างเป้าหมายที่เสนอ** ไม่ใช่โครงสร้างที่ Repository มีครบในปัจจุบัน

การย้ายไฟล์ต้องตรวจสอบการอ้างอิงระหว่างโมดูลก่อน ไม่ควรย้ายทั้งหมดพร้อมกัน เพราะเสี่ยงทำให้บริการเดิมใช้งานไม่ได้

---

# 10. แผนแก้ไขเรียงตามความสำคัญ

| ลำดับ | งาน | ความสำคัญ |
|---|---|---|
| 1 | ตรวจสอบไฟล์ข้อมูลลับที่ติดตามด้วย Git | 🔴 วิกฤต |
| 2 | แก้ `app/api/v1/api.py` | 🔴 วิกฤต |
| 3 | แก้ความไม่ตรงกันของ Settings | 🔴 วิกฤต |
| 4 | ยืนยันจุดเริ่มต้น FastAPI หลัก | 🔴 สูง |
| 5 | แก้การตั้งค่า Docker Compose | 🔴 สูง |
| 6 | รวมและจัดระเบียบ Backend | 🟠 สูง |
| 7 | จัดโครงสร้าง Tests | 🟠 กลาง |
| 8 | รวม GitHub Actions ที่ซ้ำซ้อน | 🟠 กลาง |
| 9 | เพิ่มการตรวจสอบ Code Coverage | 🟡 กลาง |
| 10 | ปรับเอกสารและคู่มือติดตั้ง | 🟡 กลาง |

## 🏁 ข้อสรุป

**ZyntroAI มีโครงสร้างพื้นฐานหลายส่วนที่ดี แต่ปัญหาหลักคือความไม่สอดคล้องกันระหว่างโมดูล**

สิ่งที่ควรทำก่อนคือทำให้แอปหลักเริ่มทำงานได้อย่างถูกต้อง ปรับการตั้งค่าให้ตรงกัน และตรวจสอบความปลอดภัยของ Repository

### สถานะการตรวจสอบ

✅ ตรวจสอบโครงสร้างหลัก  
✅ ตรวจสอบ FastAPI Entry Points  
✅ ตรวจสอบ API Router  
✅ ตรวจสอบ Configuration และฐานข้อมูล  
✅ ตรวจสอบ Docker  
✅ ตรวจสอบโครงสร้าง Tests  
✅ ตรวจสอบ GitHub Actions บางส่วน  
⚠️ ยังไม่ได้รัน Test Suite ทั้งหมด  
⚠️ ยังไม่ได้ตรวจสอบซอร์สโค้ดทุกไฟล์  
⚠️ ยังไม่ได้ยืนยันผล Code Coverage หรือสถานะ Workflow ที่รันจริง  

**คำแนะนำสุดท้าย:** เริ่มแก้เฉพาะปัญหาวิกฤตโดยแยกเป็น Pull Request ขนาดเล็ก ตรวจสอบผลทดสอบแต่ละชุดก่อนรวมโค้ด แล้วจึงดำเนินการปรับโครงสร้างครั้งใหญ่ครับ
