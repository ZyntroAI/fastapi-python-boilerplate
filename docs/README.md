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
```

## Quick Start

### 1. Create a virtual environment and install dependencies

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Key variables (see `.env.example` for the full list):

| Variable | Description | Default |
|---|---|---|
| `DEBUG` | Enable debug mode (relaxes `REDIS_URL` startup check) | `true` (`.env.example`) / `false` (code) |
| `API_V1_STR` | Prefix for v1 API routes | `/api/v1` |
| `CORS_ORIGINS` | Comma-separated allowed origins | `http://localhost:3000` |
| `SECRET_KEY` | JWT signing secret (unset returns `503` on token-bearing requests) | `None` |
| `ALGORITHM` | JWT signing algorithm | `HS256` |
| `DATABASE_URL` | PostgreSQL DSN (auto-mapped to `postgresql+asyncpg://`) | `postgresql+asyncpg://postgres:postgres@localhost:5432/app` |
| `DB_POOL_SIZE` / `DB_MAX_OVERFLOW` | Per-worker pool size (`10 + 10 = 20`; 4 workers stay under Postgres default 100) | `10` / `10` |
| `REDIS_URL` | Redis URL (required at startup when `DEBUG=false`) | `None` |
| `TRUSTED_PROXY_SET` | JSON array of trusted proxy IPs for `X-Forwarded-For` | `[]` |
| `ANTHROPIC_API_KEY` | Optional API key to initialize `app.state.anthropic` | `None` |

### 3. Run database migrations & start the server

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

For Docker deployments, the entrypoint runs:

```bash
uvicorn app.main:app
```

## Core Endpoints

| Method | Path | Auth | Notes |
|---|---|---|---|
| `GET` | `/health` | Public | Liveness check (`{"status": "ok"}`) |
| `POST` | `/api/v1/auth/login` | Public (rate-limited) | Issues JWT (`sub`, `tenant_id`, `roles`, `scopes`) |
| `POST` | `/api/v1/auth/session` | Bearer | Emits `auth.session_created` hook for verified tenant |
| `GET` | `/api/v1/users/me` | Bearer | Current authenticated user |
| `GET` | `/api/v1/users/{user_id}` | Bearer (owner only) | Returns user if `user_id == principal.user_id` |
| `PATCH` | `/api/v1/users/{user_id}` | Bearer (owner only) | Updates user (`extra="forbid"`) |
| `GET` | `/api/v1/items` | Bearer | Tenant-scoped paginated items |

OpenAPI docs are available at `/docs` and `/openapi.json`.

## Testing & Linting

```bash
python3 -m compileall -q app
pytest
pytest --cov=app --cov-report=term-missing
ruff format . && ruff check .
mypy app
```

- Use `httpx.AsyncClient(transport=ASGITransport(app=app), base_url="http://test")` (required by `httpx` 0.29+).
- For PostgreSQL RLS isolation tests, apply `migrations/rls_policies.sql` to the test database (`Base.metadata.create_all` does not create RLS policies).

## Production Checklist

- Never commit `.env` to Git (use `.env.example` and rotate any leaked keys).
- Set `DEBUG=false`, a strong `SECRET_KEY`, `REDIS_URL`, explicit `CORS_ORIGINS`, and `TRUSTED_PROXY_SET`.
- Ensure the `users` table (or membership lookup) provides `tenant_id` before enabling `/api/v1/auth/login` in production (otherwise `/login` fails closed with `503`).
- Verify `anthropic_version` in `app/services/claude_client.py` and keep `pytest` / `pytest-asyncio` versions compatible in dev dependencies.
- See `ai.context.md` for architecture conventions and coding rules.
