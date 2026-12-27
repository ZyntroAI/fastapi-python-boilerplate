# Configuration

This document describes every setting the application reads. It matches snapshot v19.
The source of truth is `app/config.py` (class `Settings`). Where a value is read outside `Settings`, this
document says so.

---

## 1. How configuration is loaded

`Settings` is a pydantic-settings class. It reads values from these sources, highest priority first:

1. Process environment variables.
2. A `.env` file in the current working directory (UTF-8).
3. The default in `app/config.py`.

Rules:

- The environment variable name is the field name in UPPER_SNAKE_CASE. Names are case-insensitive.
- Unknown variables are ignored.
- `get_settings()` is cached. Call it, or read `request.app.state.settings` through `get_app_settings(request)`.
- `app/config.py` also creates a module-level object `settings = get_settings()` at import time. It exists for old
  imports. Do not use it in new code.
- Validation runs when the module is first imported. An invalid value stops the process at startup.
- Nothing in the application loads the `.env` file into `os.environ`. See section 4.

---

## 2. What must be set

| Setting | Local development | Production | If missing |
|---|---|---|---|
| `DEBUG` | `true` is fine | `false` | With `false`, startup requires `REDIS_URL`. With `true`, SQL is echoed to the log and the rate limiter is skipped when Redis is absent. |
| `REDIS_URL` | optional | required | With `DEBUG=false`, startup fails: `REDIS_URL is required when debug=False`. |
| `SECRET_KEY` | required for login and any authenticated call | required | Authenticated routes return 503 `Authentication secret is not configured`. A key shorter than 32 bytes gives the same 503 with a length message. |
| `DATABASE_URL` | the default works for a local Postgres | required | The default uses development credentials. Always override it outside a developer machine. |
| `CORS_ORIGINS` | your frontend origin | your real frontend origins | Defaults to `http://localhost:3000`. See section 4 before setting it. |
| `ANTHROPIC_API_KEY` | only if you test AI routes | required if AI routes are used | `/api/v1/claude/chat/stream` and `/api/v1/public/claude/messages` return 503 `AI provider not configured`. |
| `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, `STRIPE_PRICE_PRO`, `STRIPE_PRICE_BUSINESS` | only if you test billing | required if billing is used | Checkout and webhook return 503 `billing_not_configured`. |

---

## 3. Reference

Types and constraints are the ones enforced by pydantic. "Default" is the value used when the variable is not set.

### 3.1 Application

| Variable | Type | Default | Description |
|---|---|---|---|
| `APP_NAME` | string | `fastapi-boilerplate` | Application title in the OpenAPI document. |
| `API_V1_STR` | string | `/api/v1` | URL prefix of the v1 router. |
| `DEBUG` | bool | `false` | Relaxes the Redis requirement (section 2), enables SQL echo, and lets the rate limiter pass when Redis is absent. Do not use in production. |

### 3.2 Security

| Variable | Type | Default | Description |
|---|---|---|---|
| `SECRET_KEY` | string | none | HMAC key for signing JWT access tokens. At least 32 bytes in UTF-8. Generate a random value, for example `python -c "import secrets; print(secrets.token_urlsafe(48))"`. Keep it out of git. |
| `ALGORITHM` | string | `HS256` | JWT algorithm. Allowed: `HS256`, `HS384`, `HS512`. Any other value makes token operations fail with 503. |

Access tokens last 15 minutes. This is fixed in code (`ACCESS_TOKEN_TTL_SECONDS`).

### 3.3 Database

| Variable | Type | Default | Description |
|---|---|---|---|
| `DATABASE_URL` | string | `postgresql+asyncpg://postgres:postgres@localhost:5432/app` | Database URL. Accepts `postgresql://`, `postgres://`, `postgresql+psycopg://`, `postgresql+asyncpg://`, and `sqlite:///`. The code rewrites them to the async driver (`asyncpg` or `aiosqlite`). |
| `DB_POOL_SIZE` | int, at least 1 | `10` | Connections kept in the pool. |
| `DB_MAX_OVERFLOW` | int, at least 0 | `10` | Extra connections allowed above the pool size. |
| `DB_POOL_TIMEOUT` | int seconds, at least 1 | `30` | Wait time for a free connection. |
| `DB_POOL_RECYCLE` | int seconds, at least 60 | `3600` | Connections older than this are replaced. |
| `DB_POOL_PRE_PING` | bool | `true` | Check each connection before use. |
| `DB_RLS_TENANT_PARAM` | string, form `schema.name` (lowercase letters and underscores) | `app.current_tenant_id` | PostgreSQL setting name that the row-level security policies read. It must match the policy in your migrations. If the two differ, tenant isolation stops working. |
| `DB_STATEMENT_TIMEOUT_MS` | int, at least 100 | `15000` | Statement timeout applied to every transaction (milliseconds). To make it effectively unlimited, set a large value. |

### 3.4 Redis and rate limiting

| Variable | Type | Default | Description |
|---|---|---|---|
| `REDIS_URL` | string | none | Redis URL, for example `redis://host:6379/0`. Redis 7.0 or later. Used for the auth state cache, token revocation, rate limits, and usage counters. Required when `DEBUG=false`. |
| `TRUSTED_PROXY_SET` | JSON array of strings | `[]` | Addresses of proxies you control. `X-Forwarded-For` is trusted only when the direct peer is in this list. Example: `["10.0.0.5"]`. The comparison is exact string matching. CIDR ranges are not interpreted. A comma-separated value fails at startup (section 7). |
| `RATE_LIMIT_PER_MINUTE` | int, at least 1 | `60` | **Not used by any code.** Remove it from deployment files. |
| `ADMIN_MUTATION_RATE_LIMIT` | int, at least 0 | `30` | Admin changes (activate, deactivate, tenant move, role grant and revoke) per admin per window. `0` disables. |
| `ADMIN_MUTATION_RATE_WINDOW_SECONDS` | int, at least 1 | `60` | Window for the mutation limit. |
| `ADMIN_EXPORT_RATE_LIMIT` | int, at least 0 | `10` | Audit CSV exports per admin per window. `0` disables. |
| `ADMIN_EXPORT_RATE_WINDOW_SECONDS` | int, at least 1 | `60` | Window for the export limit. |
| `ADMIN_RATE_LIMIT_FAIL_OPEN` | bool | `false` | If `true`, the admin limits let requests through when Redis is missing or failing. If `false`, those requests get 503 `rate_limiter_unavailable`. |

The login limit (10 per 60 seconds), the register limit (5 per 60 seconds), and the limit on the chat stream
route are set in the route code. They are not configurable here.

### 3.5 Admin and audit

| Variable | Type | Default | Description |
|---|---|---|---|
| `ADMIN_ASSIGNABLE_ROLES` | comma-separated string | `support,admin` | Roles an admin may grant. Any other role returns 422 `role_not_assignable`. |
| `AUDIT_EXPORT_MAX_ROWS` | int, 1 to 500000 | `50000` | Maximum rows in one CSV export. A larger result is refused with 422 `export_too_large`. It is never truncated. |

### 3.6 AI provider (Anthropic)

| Variable | Type | Default | Description |
|---|---|---|---|
| `ANTHROPIC_API_KEY` | string | none | Enables the Anthropic client. Without it, the Claude routes return 503 `AI provider not configured`. |
| `ANTHROPIC_DEFAULT_MODEL` | string | `claude-sonnet-4-6` | Model used by the Claude service when this variable is empty or unset. |

Fixed in code, not configurable: the base URL `https://api.anthropic.com`, the connect timeout (5 seconds), and
the read timeout (120 seconds).

### 3.7 Token metering

| Variable | Type | Default | Description |
|---|---|---|---|
| `TOKEN_QUOTA_FREE` | int, at least 0 | `200000` | Monthly token budget on the free plan. |
| `TOKEN_QUOTA_PRO` | int, at least 0 | `5000000` | Monthly token budget on the pro plan. |
| `TOKEN_QUOTA_BUSINESS` | int, at least 0 | `50000000` | Monthly token budget on the business plan. |
| `TOKEN_ESTIMATE_CHARS_PER_TOKEN` | float, greater than 0 | `1.0` | Used to reserve tokens before a call (input characters divided by this value). A lower value reserves more. The excess is refunded when the real usage is known. |

### 3.8 Request quotas and counters

| Variable | Type | Default | Description |
|---|---|---|---|
| `QUOTA_FREE` | int, at least 0 | `100` | Monthly API requests on the free plan. |
| `QUOTA_PRO` | int, at least 0 | `10000` | Monthly API requests on the pro plan. |
| `QUOTA_BUSINESS` | int, at least 0 | `100000` | Monthly API requests on the business plan. |
| `USAGE_TTL_SECONDS` | int, at least 3600 | `3456000` (40 days) | Expiry of the monthly request counter in Redis. |

### 3.9 Auth state cache

| Variable | Type | Default | Description |
|---|---|---|---|
| `USER_STATUS_CACHE_TTL_SECONDS` | int, at least 0 | `30` | How long a user's status (active, tenant, roles) stays cached in Redis. `0` turns the cache off, and every request reads the database. Deactivation clears the cache at once, and token revocation does not depend on this value. |

### 3.10 Billing (Stripe)

| Variable | Type | Default | Description |
|---|---|---|---|
| `STRIPE_SECRET_KEY` | string | none | Secret key for Customer and Checkout Session calls. Without it, checkout returns 503 `billing_not_configured`. |
| `STRIPE_WEBHOOK_SECRET` | string | none | Verifies webhook signatures. Without it, the webhook returns 503 `billing_not_configured`. A bad signature returns 400 `webhook_rejected`. |
| `STRIPE_PRICE_PRO` | string (Stripe price id) | none | Maps this price to the pro plan. |
| `STRIPE_PRICE_BUSINESS` | string (Stripe price id) | none | Maps this price to the business plan. |
| `BILLING_SUCCESS_URL` | URL | `http://localhost:3000/billing/success` | Redirect after a successful checkout. |
| `BILLING_CANCEL_URL` | URL | `http://localhost:3000/billing/cancel` | Redirect when the customer cancels. |

### 3.11 Integrations (optional)

| Variable | Type | Default | Description |
|---|---|---|---|
| `SLACK_WEBHOOK_URL` | string | none | Slack incoming webhook. When set, messages go here. |
| `SLACK_BOT_TOKEN` | string | none | Slack bot token. Needs a channel, from `SLACK_DEFAULT_CHANNEL` or from the call. |
| `SLACK_DEFAULT_CHANNEL` | string | none | Channel used with the bot token. |
| `WEBHOOK_SIGNING_SECRET` | string | none | Signing secret for the outbound webhook client. |

The Slack client is always created. With no settings, its mode is `unconfigured`, and `send_message` raises
`RuntimeError`. Callers must check the mode before sending.

---

## 4. Values read outside `Settings`

- **`CORS_ORIGINS`** is read in `app/main.py` with `os.getenv`. It is not a `Settings` field. Because nothing loads
  `.env` into `os.environ`, a value that exists only in `.env` is never seen. The origin then falls back to
  `http://localhost:3000`. Set `CORS_ORIGINS` as a real environment variable, or move it into `Settings` (section 7).
  Format: comma-separated list, with no spaces needed.

---

## 5. Format rules

| Kind | Rule | Example |
|---|---|---|
| Booleans | `true` or `false` (pydantic also accepts `1`, `0`, `yes`, `no`) | `DEBUG=false` |
| Durations | Seconds, unless the name ends in `_MS` (milliseconds) | `DB_POOL_TIMEOUT=30` |
| JSON arrays | Required for `TRUSTED_PROXY_SET` | `TRUSTED_PROXY_SET=["10.0.0.5","10.0.0.6"]` |
| Comma lists | `ADMIN_ASSIGNABLE_ROLES`, `CORS_ORIGINS` | `ADMIN_ASSIGNABLE_ROLES=support,admin` |
| Quoting | Quote values that contain `#`, spaces, or `$` | `SECRET_KEY="a#b c"` |

---

## 6. Example `.env` for development

Placeholders only. Replace every value. Never commit a real `.env` file. `.dockerignore` already excludes it from
images, but it does not stop it from being tracked by git.

```dotenv
# Application
APP_NAME=fastapi-boilerplate
API_V1_STR=/api/v1
DEBUG=true
CORS_ORIGINS=http://localhost:3000

# Security (replace with a random value of at least 32 bytes)
SECRET_KEY=replace-with-a-random-value-of-at-least-32-bytes
ALGORITHM=HS256

# Database
DATABASE_URL=postgresql+asyncpg://app_user:change-me@localhost:5432/app
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=10
DB_POOL_TIMEOUT=30
DB_POOL_RECYCLE=3600
DB_POOL_PRE_PING=true
DB_RLS_TENANT_PARAM=app.current_tenant_id
DB_STATEMENT_TIMEOUT_MS=15000

# Redis (required when DEBUG=false)
REDIS_URL=redis://localhost:6379/0
TRUSTED_PROXY_SET=[]

# Rate limits (admin)
ADMIN_MUTATION_RATE_LIMIT=30
ADMIN_MUTATION_RATE_WINDOW_SECONDS=60
ADMIN_EXPORT_RATE_LIMIT=10
ADMIN_EXPORT_RATE_WINDOW_SECONDS=60
ADMIN_RATE_LIMIT_FAIL_OPEN=false

# Admin and audit
ADMIN_ASSIGNABLE_ROLES=support,admin
AUDIT_EXPORT_MAX_ROWS=50000

# AI provider
ANTHROPIC_API_KEY=
ANTHROPIC_DEFAULT_MODEL=claude-sonnet-4-6

# Token metering
TOKEN_QUOTA_FREE=200000
TOKEN_QUOTA_PRO=5000000
TOKEN_QUOTA_BUSINESS=50000000
TOKEN_ESTIMATE_CHARS_PER_TOKEN=1.0

# Request quotas
QUOTA_FREE=100
QUOTA_PRO=10000
QUOTA_BUSINESS=100000
USAGE_TTL_SECONDS=3456000

# Auth cache
USER_STATUS_CACHE_TTL_SECONDS=30

# Billing (Stripe)
STRIPE_SECRET_KEY=
STRIPE_WEBHOOK_SECRET=
STRIPE_PRICE_PRO=
STRIPE_PRICE_BUSINESS=
BILLING_SUCCESS_URL=http://localhost:3000/billing/success
BILLING_CANCEL_URL=http://localhost:3000/billing/cancel

# Integrations (optional)
SLACK_WEBHOOK_URL=
SLACK_BOT_TOKEN=
SLACK_DEFAULT_CHANNEL=
WEBHOOK_SIGNING_SECRET=
```

Do not copy `RATE_LIMIT_PER_MINUTE` into a new file. It has no effect.

---

## 7. Known issues in the current configuration

| # | Issue | Effect | Recommended fix |
|---|---|---|---|
| 1 | `CORS_ORIGINS` is read with `os.getenv`, outside `Settings` | A value only in `.env` is ignored, with no warning | Add a `cors_origins` field to `Settings`, and read it from there |
| 2 | `RATE_LIMIT_PER_MINUTE` is not read anywhere | Misleading in deployment files | Remove the field and its references |
| 3 | `SECRET_KEY` is checked for length only | A placeholder that is long enough is accepted | Reject known placeholder values when `DEBUG=false` |
| 4 | `DATABASE_URL` defaults to development credentials | A missing override quietly uses `postgres:postgres` | Make `DATABASE_URL` required when `DEBUG=false` |
| 5 | `TRUSTED_PROXY_SET` given as CSV fails at startup with a generic `SettingsError` | Hard to diagnose | Add a validator that accepts CSV or JSON and reports a clear error |
| 6 | `TRUSTED_PROXY_SET` does not accept CIDR ranges | Proxies on a subnet must be listed one by one | Accept CIDR with `ipaddress.ip_network` |
| 7 | Anthropic base URL and timeouts are fixed in code | Cannot point to a proxy or change timeouts without a code change | Add `ANTHROPIC_BASE_URL` and `ANTHROPIC_TIMEOUT_SECONDS` |
| 8 | `app/models/config.py` duplicates settings code and is not used by the live app | Confusion about the source of truth | Delete it |
| 9 | `.env` is tracked in git (see `REPO_AUDIT.md`) | Real values may be in history | Remove from git, and rotate the affected values |
| 10 | `.env.example` covers 22 of the 44 fields | New developers miss settings | Replace it with section 6 of this document |

---

## 8. Production checklist

- [ ] `DEBUG=false`
- [ ] `SECRET_KEY` is random, at least 32 bytes, and comes from a secret manager
- [ ] `DATABASE_URL` uses a role that is not superuser and does not have `BYPASSRLS`
- [ ] Row-level security policies are deployed, and `DB_RLS_TENANT_PARAM` matches them
- [ ] `REDIS_URL` is set (Redis 7.0 or later)
- [ ] `CORS_ORIGINS` lists only the real frontend origins
- [ ] `TRUSTED_PROXY_SET` lists only the proxies you control, as a JSON array
- [ ] `ADMIN_RATE_LIMIT_FAIL_OPEN` is a deliberate decision (section 9 of `ARCHITECTURE.md`)
- [ ] `ANTHROPIC_API_KEY` and Stripe values are set only if those features are enabled
- [ ] `RATE_LIMIT_PER_MINUTE` is removed from deployment files
- [ ] No `.env` file is in the image or in git
