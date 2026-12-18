# AI Context & Architecture Guidelines (FastAPI)

## Project Overview
- **Framework**: FastAPI (Python 3.11+)
- **Architecture**: Async RESTful API (`Router -> Service -> Model`) with PostgreSQL Row-Level Security (RLS)
- **Entrypoint**: `app/main.py` (`create_app()` factory exposing `app = create_app()`)
- **Database**: PostgreSQL with SQLAlchemy 2.x Async (`sqlalchemy[asyncio]`, `asyncpg`) & Alembic migrations (`migrations/rls_policies.sql` for RLS policies)
- **State & Shared Resources**: Managed exclusively in `app/lifespan.py` (`engine`, `session_factory`, `redis`, `http`, `anthropic`, `slack_integration`, `webhook_integration`, `hook_registry`)

## Canonical Modules (Single Source of Truth)
Do **not** create duplicate modules or alternate shims for these:
- **Config**: `app/config.py` — use `get_settings()` (all attribute names are lowercase `snake_case`; declare every field read by code so `extra="ignore"` does not drop env vars)
- **Database & RLS**: `app/db/session.py` — sole owner of `Base` (`DeclarativeBase`), `build_engine`, `build_sessionmaker`, `tenant_session`, `get_db`, `get_tenant_db`, and the single `after_begin` listener (combine `set_config` calls into 1 round trip; guard for PostgreSQL dialect)
- **Auth & JWT**:
  - `app/core/security.py` — **PyJWT only** (do not use `python-jose`); sole owner of `create_access_token`, `decode_access_token`, `verify_password`, `get_password_hash`
  - `app/auth/principal.py` — immutable `Principal` dataclass (`user_id: int | UUID`, `tenant_id: UUID`, `roles`, `scopes`, `agent_id`)
  - `app/api/deps.py` — `CurrentPrincipal`, `SessionDep`, `require_roles`, and `get_*` state getters (always use `getattr(request.app.state, ..., None)` for optional/test-safe access)
- **Rate Limiting**: `app/api/rate_limit.py` — trusted-proxy IP resolution + atomic Redis `INCR` / `EXPIRE NX` pipeline (no in-memory limiters)
- **Constants**: `app/constants/` (`api_paths.py`, `auth.py`, `db.py`, `http.py`) — avoid scattering magic strings like `"rls_tenant_id"`
- **Exceptions**: classes in `app/core/exceptions.py`, FastAPI handlers registered via `register_exception_handlers(app)` in `app/api/exception_handlers.py`
- **Logging**: `app/logging_config.py` — call `setup_logging()` once in `create_app()` (structured JSON, propagates Uvicorn loggers)
- **External Clients**: `app/services/claude_client.py` (`ClaudeClient`) and shared `app.state.http` (`httpx.AsyncClient`)

## Key Project Commands
- **Start Dev Server**: `uvicorn app.main:app --reload`
- **Run Tests**: `pytest`
- **Run Tests with Coverage**: `pytest --cov=app --cov-report=term-missing`
- **Format & Lint Code**: `ruff format . && ruff check . --fix`
- **Type Check**: `mypy app`
- **Database Migrations**:
  - Create migration: `alembic revision --autogenerate -m "description"`
  - Apply migrations: `alembic upgrade head`

## Architecture & Security Rules
- **Fail-Closed Auth**:
  - Check for missing Bearer token first (`401`), then verify `secret_key` is configured (`503`).
  - Always derive `tenant_id` from `CurrentPrincipal.tenant_id` — never trust a client-supplied `X-Tenant-Id` header on authenticated routes.
  - Enforce `REDIS_URL` on startup when `debug=False` (do not silently fail open on rate limiting).
- **Schemas vs Models**:
  - Keep Pydantic v2 schemas (`app/schemas/`) separate from ORM models (`app/models/`).
  - Use `model_config = ConfigDict(extra="forbid")` on create/update/auth request schemas and `ConfigDict(from_attributes=True)` on response schemas.
- **No Double Prefixes**:
  - `app/main.py` mounts `api_router` under `settings.api_v1_str` (`/api/v1`). Define each router's prefix in **one** place only (either on the router or in `include_router`, never both).
- **Async & Performance**:
  - Never run blocking calls (`subprocess.run`, sync `bcrypt`, sync Redis/DB) inside `async def` — use `asyncio.create_subprocess_exec`, `asyncio.to_thread`, and async drivers.
  - Reuse `app.state.http` and `app.state.anthropic`; never instantiate `httpx.AsyncClient` per request.
  - Size DB pools for worker count (`db_pool_size=10, db_max_overflow=10` keeps 4 workers at 80 < Postgres default 100).
- **Secrets & Environment**:
  - Never commit `.env`; maintain `.env.example` with valid `python-dotenv` syntax (no inline `(Secret)` / `(Optional)` annotations).
  - Do not store uploads, secrets, or internal reports under `app/static/`.

## Code Style & Formatting Rules
- **Formatting**: 4 spaces indentation, max line length 88 chars (Ruff standard).
- **Imports**: Always use full package paths (`from app....`, never bare local imports like `from db import ...`), ordered: stdlib → third-party → `app.*`. Start files with `from __future__ import annotations`.
- **Type Hints**: Required on all function arguments and return types (use `X | Y`, `list[...]`, `dict[...]` — Python 3.11+ syntax).
- **Naming**: `snake_case` for functions/variables/modules, `PascalCase` for classes/models/exceptions, `UPPER_SNAKE_CASE` for constants.
- **Pydantic v2**: Use `model_config = ConfigDict(...)` instead of legacy `class Config:`.

## Testing Rules
- Place tests under `tests/` mirroring `app/` layout.
- Use `httpx.AsyncClient(transport=ASGITransport(app=app), base_url="http://test")` (do not pass `app=` directly; removed in httpx 0.29+).
- Remember `ASGITransport` does not run `lifespan` — use `getattr(request.app.state, ..., None)` fallbacks where needed.
- For RLS isolation tests, apply `migrations/rls_policies.sql` to the test PostgreSQL database (`Base.metadata.create_all` does not create RLS policies).
- Use `User(email=...)` (the `User` model has no `username` or `role` column).
- Keep `pytest` and `pytest-asyncio` versions compatible in dependencies.
