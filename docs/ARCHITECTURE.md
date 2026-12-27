# Architecture

Snapshot: v19 (`fastapi-app-cleaned-v19`). This document describes the code as it is in the snapshot.
Items marked **Gap** are open. Items marked **Risk** need a decision before production.

---

## 1. Purpose

A multi-tenant FastAPI backend for AI-backed features. It provides:

- Tenant data isolation (row-level security on tenant data).
- Authenticated user sessions with immediate revocation.
- Metered API access through API keys, with monthly request and token quotas.
- Subscription billing through Stripe.
- Admin operations with an audit trail and CSV export.

Out of scope for this repository: frontend code, the legacy modules listed in section 3, and database
migrations (see section 19).

---

## 2. System context

```
 Browser / CLI ──JWT──┐                          ┌──> PostgreSQL
                      │                          │      users, items (RLS), admin_audit_log,
 API client ──X-API-Key──┐                       │      api_keys, subscriptions, stripe_webhook_events
                         │   FastAPI app         │
 Stripe ──webhook──────> ├── /api/v1/* ──────────┼──> Redis
                         │   /health             │      auth state, token revocation, rate limits,
 Stripe API <────────────┤                       │      monthly usage and token counters
                         │                       │
 Anthropic Messages API <┘ (httpx, ClaudeClient) └──> Slack / outbound webhook (optional, from config)
```

---

## 3. Repository layout

### 3.1 Live code (reachable from `app.main`, 50 modules)

| Package | Responsibility |
|---|---|
| `app/main.py` | `create_app()`: CORS, `/health`, mounts the API router |
| `app/lifespan.py` | Creates and closes engine, Redis, HTTP clients, hook registry, integrations |
| `app/config.py` | `Settings` (pydantic-settings). Every operational value is read from the environment. |
| `app/api/` | Router assembly (`api.py`), dependencies (`deps.py`), rate limiting (`rate_limit.py`), API key auth (`api_key_auth.py`), problem+json handlers (`exception_handlers.py`) |
| `app/api/v1/endpoints/` | Route modules: `auth`, `logout`, `signup`, `users`, `items`, `claude`, `public_claude`, `api_keys`, `billing`, `admin_users`, `health` |
| `app/auth/principal.py` | `Principal`: the verified identity attached to a request |
| `app/core/security.py` | JWT issue and decode, password hashing |
| `app/core/exceptions.py` | `AppError` and its subclasses (stable error codes) |
| `app/db/session.py` | Engine, session factory, tenant-scoped sessions (`tenant_session`, `get_tenant_db`) |
| `app/models/` | `user`, `item`, `audit`, `api_key`, `billing` |
| `app/schemas/` | Pydantic request and response models |
| `app/services/` | `auth_state`, `user_admin`, `audit_export`, `usage_meter`, `token_meter`, `plans`, `claude`, `claude_client`, `api_key_service`, `billing_service`, `item_service` |
| `app/hooks/` | `HookRegistry`, `HookEvent` (built at startup, see section 15) |
| `app/integrations/` | Slack and outbound webhook clients (optional, see section 15) |
| `app/logging_config.py` | JSON log formatter |

### 3.2 Test-only modules (not reachable from `app.main`)

`app/zk_verification/`, `app/quarantine/`, `app/semantic_eval/`, and `app/models/job_audit.py`. Tests import them.
The live application does not.

### 3.3 Not wired (about 155 modules)

Legacy packages from the original boilerplate, for example `agents`, `orchestrator`, `adapters`,
`observatory`, `workflow_builder`, `prefetch`, `sandbox`. They are not imported by `app.main`. They do not
produce pyright errors, so they were kept. Most have no tests. They are candidates for removal (section 20).

Also present and unmounted: `app/middleware/access_log.py`, `request_context.py`, `security_headers.py`.
`app.main` mounts only CORS.

---

## 4. Runtime composition

### 4.1 Application factory (`app/main.py`)

1. `FastAPI(lifespan=lifespan)`.
2. `CORSMiddleware`. Origins come from the `CORS_ORIGINS` environment variable (comma separated, default
   `http://localhost:3000`). Credentials are allowed. Methods: GET, POST, PATCH, DELETE, OPTIONS. Headers:
   Authorization, Content-Type, X-CSRF-Token.
3. `GET /health` returns status only.
4. `include_router(api_router, prefix=settings.api_v1_str)`. The default prefix is `/api/v1`.

### 4.2 Lifespan (`app/lifespan.py`)

Startup order:

1. If `debug` is false and `REDIS_URL` is not set, startup fails with `RuntimeError`.
2. Build the engine (`build_engine`) and the session factory (`build_sessionmaker`:
   `expire_on_commit=False`, `autoflush=False`).
3. Create the Redis client (`decode_responses=True`) when `REDIS_URL` is set.
4. Create the shared `httpx.AsyncClient` and the Anthropic `ClaudeClient`.
5. Build the `HookRegistry`, and the Slack and webhook integrations when they are configured.
6. Store everything on `app.state`.

Shutdown closes the Redis client and disposes the engine.

`app.state` keys: `settings`, `engine`, `session_factory`, `redis`, `http`, `anthropic`, `hook_registry`,
`slack_integration`, `webhook_integration`.

### 4.3 Router assembly (`app/api/v1/api.py`)

Included in this order: auth, signup, items, users (prefix `/users`), claude, api_keys, billing,
public_claude, logout, admin_users.

---

## 5. Request lifecycle

```
request
  │
  ├─ CORS (app level)
  │
  ├─ route dependencies, in declaration order:
  │     CurrentPrincipal = get_active_principal
  │        ├─ get_current_principal   Bearer token → decode → Principal; sets request.state.tenant_id
  │        ├─ get_db                  session for the state check (connection opened only on first query)
  │        └─ read_auth_snapshot      one Redis MGET: revocation, session cutoff, cached user state
  │     SessionDep = get_tenant_db    tenant-scoped session (set_config inside every transaction)
  │     rate-limit dependency         Redis fixed window (IP or admin identity)
  │
  ├─ endpoint → service (business rules; raises AppError)
  ├─ commit (performed inside the service that writes)
  └─ response, or an exception handler → problem+json
```

For a route that uses both `CurrentPrincipal` and `SessionDep`, the request has two sessions: one for the auth
state (`get_db`) and one tenant-scoped session. A cache hit on the auth snapshot never opens a connection.

---

## 6. Authentication

### 6.1 Tokens

`create_access_token` issues an HS256 JWT (`algorithm` is configurable). Claims:

| Claim | Meaning |
|---|---|
| `sub` | user id (integer) |
| `tenant_id` | tenant the token was issued for |
| `jti` | random token id, used for revocation |
| `iat` | issued at (seconds) |
| `iat_ms` | issued at (milliseconds), compared with the session cutoff |
| `exp` | expiry. Default TTL is 15 minutes (`ACCESS_TOKEN_TTL_SECONDS = 900`). |

`decode_access_token` requires `exp`, `iat`, `iat_ms`, `jti`, `sub`. A token without them is rejected.

The token's `roles` and `scopes` claims are parsed into `Principal`, but they are not used for authorization.
Roles come from the database state (section 7).

### 6.2 Checks on every authenticated request (`get_active_principal`, in order)

1. **Token revoked:** `auth:token_revoked:{jti}` exists → 401.
2. **Session cutoff:** `auth:user_revoked_before:{user_id}` exists and the token's `iat_ms` is earlier → 401 "Session has been revoked".
3. **User active:** `auth:user_active:{user_id}` holds the cached state (`active`, `tenant_id`, `roles`). On a miss, the state is loaded from the database and written back (write-through). Cache TTL: `user_status_cache_ttl_seconds` (default 30). 0 disables the cache. An inactive user → 401.
4. **Tenant binding:** the user's current `tenant_id` must equal the token's `tenant_id`. A NULL tenant is rejected. If a user is moved to another tenant, existing tokens stop working.
5. **Roles:** replaced with the roles from the state (`Principal` is copied with `roles=state.roles`).

Steps 1 to 3 use one Redis round trip (MGET). Redis errors during this step are reported, and the request fails.

### 6.3 Logout

- `POST /api/v1/auth/logout` revokes the current `jti` for the token's remaining lifetime.
- `POST /api/v1/auth/logout-all` writes the session cutoff for the user with TTL 900 s. Every token issued
  before that time stops working.
- Deactivating a user, or changing their tenant, calls `invalidate_user_active` after the commit, so the
  cached state is refreshed immediately.

---

## 7. Authorization

- `require_roles(*roles)` builds a dependency that checks `Principal.roles`.
- `AdminPrincipal` is `require_roles("admin")`.
- Roles are stored as a comma-separated string in `users.roles_csv`.
- Roles that an admin may assign are set in `admin_assignable_roles` (default `support,admin`). Any other role
  returns 422 `role_not_assignable`.
- An admin cannot deactivate their own account or remove their own admin role (409).
- User-scoped routes (`/users/{user_id}`) allow only the user themselves. There is no admin override there.

---

## 8. Multi-tenancy and data isolation

### 8.1 Tenant model

- A tenant is created at signup. One signup creates one tenant.
- `users.tenant_id` is nullable, indexed, and not unique. Several users can share a tenant.
- Every token carries the tenant id. Every authenticated request verifies it against the user's current tenant
  (section 6.2, step 4).

### 8.2 How a tenant-scoped session is built

`tenant_session(session_factory, tenant_id)` opens a session. An `after_begin` listener runs in every
transaction:

- `set_config('app.current_tenant_id', <tenant>, true)`: the value is transaction-local.
- `set_config('statement_timeout', <ms>, true)`: `db_statement_timeout_ms`, default 15000.

PostgreSQL row-level security policies read `current_setting('app.current_tenant_id', true)`.

### 8.3 Which routes use which session

| Route group | Session dependency | Isolation mechanism |
|---|---|---|
| `items` (all) | `SessionDep` (tenant) | RLS on `items` **Risk:** the policy is defined in test setup only (section 8.4) |
| `users/me`, `users/{id}` | `SessionDep` (tenant) | Self-only check in the endpoint. No RLS: `users` is not an RLS table. |
| `api-keys` | `get_db` | Service-level filter by tenant |
| `billing` | `get_db` | Service-level filter by tenant |
| `auth`, `logout`, `signup` | `get_db` | Not tenant-scoped (login and signup) |
| `admin/*` | `get_db` | Not tenant-scoped. The admin role is global (see section 20). |
| `claude`, `public/claude` | none, or API key context | Per-user or per-key metering |

### 8.4 RLS status **Risk**

- The RLS policy for `items` (ENABLE and FORCE ROW LEVEL SECURITY, `USING` and `WITH CHECK` on
  `app.current_tenant_id`, grants) exists only in the test setup (`app/tests/conftest.py`).
- No migration in this repository creates it.
- Production must run as a role that is neither superuser nor `BYPASSRLS`. Otherwise the policy does nothing.
- Tests cover this: `app/tests/test_rls_items.py` runs as the non-superuser role, and a deliberately weakened
  policy is caught by four tests.

### 8.5 Dormant helpers **Risk**

`get_request_tenant_db` (reads the tenant from the `X-Tenant-Id` header) and `get_current_tenant_id` are
defined in `app/api/deps.py` but no route uses them. Header-selected tenants are a cross-tenant risk if one is
wired in later. Recommended action: delete them.

---

## 9. Rate limiting

Implementation: `enforce_rate_limit` in `app/api/rate_limit.py`. It is a Redis fixed window:
`INCR` and `EXPIRE NX` in one pipeline. Keys: `rl:{scope}:{identity}`. Requires Redis 7.0 or later.

| Scope | Applied to | Identity | Default limit |
|---|---|---|---|
| `auth_login` (via `rate_limit_by_ip`) | `POST /api/v1/auth/login` | client IP (trusted proxy aware) | 10 per 60 s |
| `auth_register` (via `rate_limit_by_ip`) | `POST /api/v1/auth/register` | client IP | 5 per 60 s |
| IP-based (via `rate_limit_by_ip`) | `POST /api/v1/claude/chat/stream` | client IP | set in the route code |
| `admin_mutation` | the five admin mutation routes | `user:{admin id}` | 30 per 60 s (`ADMIN_MUTATION_RATE_LIMIT`) |
| `admin_export` | `admin/audit-log/export` | `user:{admin id}` | 10 per 60 s (`ADMIN_EXPORT_RATE_LIMIT`) |

- Over limit: 429, code `rate_limited`, header `Retry-After` (seconds until the window resets).
- Redis missing or failing: **fail-closed** by default (503 `rate_limiter_unavailable`). With
  `debug=true` and no Redis, the limit is skipped. `ADMIN_RATE_LIMIT_FAIL_OPEN=true` makes the admin limits
  fail-open. A limit of 0 disables that scope.
- Admin limits are checked after the role check, so a non-admin request gets 403 and does not use budget.

---

## 10. Metering, plans and billing

### 10.1 Plans

Three plans: `free`, `pro`, `business`. Each has a monthly request quota and a monthly token quota, set in
configuration (`quota_*`, `token_quota_*`). Defaults:

| Plan | Requests / month | Tokens / month |
|---|---|---|
| free | 100 | 200,000 |
| pro | 10,000 | 5,000,000 |
| business | 100,000 | 50,000,000 |

`plans.effective_plan` maps the stored plan and the subscription status to the plan used for quotas.

### 10.2 API keys

- `ApiKeyService` issues keys with the prefix `zk_live_`. The plaintext is returned once. Only the SHA-256 hash
  (`key_hash`, unique) and a short display prefix are stored. Keys are revoked by setting `revoked_at`.
- `require_api_key` (`app/api/api_key_auth.py`) resolves the key to a tenant. The public endpoint authenticates with `ApiKeyDep`, and applies request and token metering inside the endpoint.
- `usage_meter.consume_request` counts requests per tenant per calendar month in Redis (`INCR`, with expiry set
  to `usage_ttl_seconds`). It reports whether the count is within quota. The endpoint raises `QuotaExceededError`
  (429 `quota_exceeded`) when it is not.
- `token_meter` controls the token budget around each upstream call:
  - `reserve` estimates the input tokens (characters divided by `token_estimate_chars_per_token`, plus
    `PER_MESSAGE_OVERHEAD_TOKENS` per message, plus `max_tokens`) and reserves that amount before the call. The
    endpoint refuses the call with `quota_exceeded` when the reservation does not fit the remaining monthly quota.
  - `settle` replaces the reservation with the real usage reported by the upstream API.
  - If the upstream call fails, the reservation is refunded. If usage is missing, the reservation is charged.

### 10.3 Billing (Stripe)

- `POST /api/v1/billing/checkout`: `create_checkout_session` gets or creates the Stripe customer, then creates a
  Checkout session with `client_reference_id` set to the tenant.
- `POST /api/v1/billing/webhook`:
  1. Verify the signature (`stripe_webhook_secret`). Invalid → 400 `webhook_rejected`.
  2. Insert the event id into `stripe_webhook_events` (primary key) in the same transaction as the update.
     A repeated event is a no-op.
  3. Apply the event: update `subscriptions` (plan, status, `current_period_end`). The plan is derived from the
     price id (`stripe_price_pro`, `stripe_price_business`). Canceled or deleted subscriptions fall back to free.
- If Stripe settings are missing, the webhook returns 503 `billing_not_configured`.

---

## 11. AI integration (Anthropic)

- `ClaudeClient` (httpx, created in the lifespan) talks to the Messages API. The Anthropic SDK is not used.
- `ClaudeService.complete` returns `ClaudeCompletion` with the text and token counts. `billable_tokens` is
  input + cache creation + cache read + output.
- `ClaudeService.stream` yields text deltas. Usage is not returned on the stream path, so streaming requests
  are not token-metered in this version.
- Errors from the upstream API are converted to `UpstreamAIError(kind)`. Each kind maps to an HTTP status
  (`UPSTREAM_HTTP_STATUS`): `invalid_request` 400, `rate_limited` 429, `timeout` 504, `unreachable` 503,
  `upstream_error` 502. The error codes are `ai_<kind>`.
- Input limit: messages and system prompt together must not exceed `MAX_TOTAL_INPUT_CHARS` (50,000). The check
  runs before the upstream call.
- Streaming: the first chunk is read before the response starts. If it fails, the client gets an HTTP status.
  Failures after the first chunk arrive as an SSE `error` event.

---

## 12. Admin, audit and export

### 12.1 Admin mutations

Routes (all require the `admin` role):

- `POST /api/v1/admin/users/{id}/activate`
- `POST /api/v1/admin/users/{id}/deactivate`
- `POST /api/v1/admin/users/{id}/tenant`
- `POST /api/v1/admin/users/{id}/roles`
- `DELETE /api/v1/admin/users/{id}/roles/{role}`

Flow for each mutation (`app/services/user_admin.py`):

1. Rate-limit check (`admin_mutation`).
2. Validate the change (self-protection, assignable roles).
3. Update the user and write an `admin_audit_log` row in the same transaction. Commit.
4. After the commit, update the Redis auth cache. If that fails, return 503 "Change saved, but the auth cache
   could not be updated. Retry the same request." The database change is already committed. The retry is
   idempotent.

### 12.2 Audit log

- `GET /api/v1/admin/audit-log`: newest first. Filters: `target_user_id`, `actor_user_id`, `action`.
  Cursor: `before_id`. Limit: 1 to 200.
- `GET /api/v1/admin/users/{id}/audit-log`: the same, for one target user.
- `action` must be in the allowlist (`AUDIT_ACTIONS`). Other values → 422 `unknown_audit_action`.

### 12.3 CSV export

`GET /api/v1/admin/audit-log/export` returns all rows that match the filters, oldest first, as
`text/csv; charset=utf-8` (RFC 4180, CRLF).

- Filters: `target_user_id`, `actor_user_id`, `action`, `created_from`, `created_to` (inclusive range; values
  without a timezone are UTC).
- Columns: `id`, `created_at`, `actor_user_id`, `action`, `target_user_id`, `details`.
- No silent truncation. If more rows match than `AUDIT_EXPORT_MAX_ROWS`, the response is 422 `export_too_large`
  and no file is returned.
- Each successful export writes an `audit.export` row in the same transaction. It stores the row count and the
  filters. The file does not include that row.
- Cells starting with `= + - @`, tab, or CR get a leading single quote (spreadsheet formula injection defence).
- Response headers: `Content-Disposition: attachment; filename="admin-audit-log-<UTC>.csv"` and `Cache-Control: no-store`.

---

## 13. Errors and response contract

All errors use RFC 9457 `application/problem+json`. Fields: `type`, `title`, `status`, `detail`, `instance`,
`code`. Some errors add `extra` values (for example `max_rows`) and headers (for example `Retry-After`).

- `AppError` (base) carries `status_code`, `error_type`, `title`, `code`, `extra`, `headers`. Each subclass declares
  its own `code`.
- Handlers (`app/api/exception_handlers.py`):
  - `AppError` → its own status and code.
  - `HTTPException` → `http_error`.
  - `RequestValidationError` → `validation_error` (422).
  - Database errors (`SQLAlchemyError`) → `database_error` (503).
  - Anything else → `internal_error` (500). The response does not include internal details.
- Codes are lowercase snake_case and stable. The full list is in `ERROR_CODES_v18.md`. The v17 additions are in
  `RATE_LIMITS_v17.md`.

**Gap:** 401 and 403 from the authentication dependencies use the generic `http_error` code. There are no
`unauthenticated` or `forbidden` codes yet.

---

## 14. Data model

| Table | Model | Key columns and constraints |
|---|---|---|
| `users` | `user.py` | `id`; `email` (unique, indexed); `hashed_password`; `is_active`; `tenant_id` (nullable, indexed, not unique); `roles_csv` (default `''`); `created_at` |
| `items` | `item.py` | Tenant-scoped. RLS policy: test setup only (section 8.4). |
| `admin_audit_log` | `audit.py` | `id`; `actor_user_id` (indexed); `action` (String 64); `target_user_id` (nullable); `details` (Text, JSON); `created_at`. **Gap:** `created_at` has no index. |
| `api_keys` | `api_key.py` | `id`; `tenant_id`; `name`; `prefix`; `key_hash` (unique, SHA-256); `created_at`; `revoked_at` |
| `subscriptions` | `billing.py` | `id`; `tenant_id` (unique); `stripe_customer_id` (unique, nullable); `stripe_subscription_id`; `plan` (default `free`); `status` (default `inactive`); `current_period_end`; `updated_at` |
| `stripe_webhook_events` | `billing.py` | `event_id` (primary key); `event_type`; `received_at` |

`job_audit.py` defines `job_audit_logs`. The live application does not import it.

**Gap:** the schema has no migrations in this repository (section 19).

---

## 15. Hooks and integrations

- `HookRegistry` is created in the lifespan and stored on `app.state.hook_registry`.
- `HookEvent` is an enum of event names.
- `register_default_hooks` loads hook classes by module name (`app.hooks.<name>`) or from legacy hyphenated
  files. A hook is accepted if it subclasses `BaseHook`.
- `SlackIntegration` and `WebhookIntegration` are always constructed. Their behavior depends on the settings they receive.
  With no Slack settings, the mode is `unconfigured`, and `send_message` raises `RuntimeError`. Callers must check the mode first.
  See `CONFIGURATION.md` section 3.11.

**Gap:** this document does not list which routes emit hook events. Check the endpoints before relying on hooks.

---

## 16. Observability

- Logs are JSON (`app/logging_config.py`). Rate-limit events are logged as `rate_limit_fail_open` and
  `rate_limit_fail_closed` with the scope and reason.
- `/health` returns status. There is no readiness probe in the live application.
- **Gap:** the request-id middleware (`app/middleware/request_context.py`) is not mounted, so log lines do not
  carry a request id.

---

## 17. Configuration reference

All values come from the environment through `Settings` (`app/config.py`), except `CORS_ORIGINS`, which
`app/main.py` reads directly.

| Group | Keys (defaults) |
|---|---|
| App | `app_name`, `debug` (false), `api_v1_str` (`/api/v1`) |
| Auth | `secret_key` (required), `algorithm` (HS256), `user_status_cache_ttl_seconds` (30) |
| Database | `database_url`, `db_pool_size` (10), `db_max_overflow` (10), `db_pool_timeout` (30), `db_pool_recycle` (3600), `db_pool_pre_ping` (true), `db_rls_tenant_param` (`app.current_tenant_id`), `db_statement_timeout_ms` (15000) |
| Redis and proxies | `redis_url` (required when `debug` is false), `trusted_proxy_set` (empty) |
| Rate limits | `rate_limit_per_minute` (60, **unused**, see section 20), `admin_mutation_rate_limit` (30), `admin_mutation_rate_window_seconds` (60), `admin_rate_limit_fail_open` (false), `admin_export_rate_limit` (10), `admin_export_rate_window_seconds` (60) |
| Admin and audit | `admin_assignable_roles` (`support,admin`), `audit_export_max_rows` (50000) |
| AI | `anthropic_api_key`, `anthropic_default_model` |
| Integrations | `slack_webhook_url`, `slack_bot_token`, `slack_default_channel`, `webhook_signing_secret` |
| Billing | `stripe_secret_key`, `stripe_webhook_secret`, `stripe_price_pro`, `stripe_price_business`, `billing_success_url`, `billing_cancel_url` |
| Quotas | `quota_free` (100), `quota_pro` (10000), `quota_business` (100000), `usage_ttl_seconds` (40 days), `token_quota_free` (200000), `token_quota_pro` (5000000), `token_quota_business` (50000000), `token_estimate_chars_per_token` (1.0) |
| Deployment | `CORS_ORIGINS` (default `http://localhost:3000`) |

---

## 18. Testing

- Location: `app/tests/`, about 30 modules.
- Database: PostgreSQL. RLS tests run as a non-superuser role.
- Redis: `fakeredis` in the tests. The application runs against a real Redis when started.
- HTTP: `httpx.AsyncClient` with `ASGITransport`.
- Current result: 142 passed, 2 failed.
  - `test_api.py::test_me_unauthenticated` calls `/api/v1/me`. The real route is `/api/v1/users/me`. **Gap:** the test path is wrong.
  - `test_api.py::test_profile` calls `/api/v1/profile`. No such route exists. **Gap:** decide whether to implement it or delete the test.
- End-to-end regression scripts exist outside this repository (SQLite and fakeredis harnesses). They are not part of the snapshot.
- pyright (basic mode, repository as execution root): 0 errors in 235 files.

---

## 19. Deployment checklist

1. Set `SECRET_KEY`, `DATABASE_URL`, `REDIS_URL` (Redis 7.0 or later), and `DEBUG=false`.
2. Write migrations for the schema in section 14. There are none in this repository. Include:
   - `users`: index on `tenant_id`, `roles_csv` NOT NULL with default `''`.
   - `admin_audit_log`, `api_keys`, `subscriptions`, `stripe_webhook_events`.
   - Index on `admin_audit_log.created_at` (recommended, for date-range exports).
   - RLS on `items`: ENABLE and FORCE ROW LEVEL SECURITY, the policy on `current_setting('app.current_tenant_id', true)` for `USING` and `WITH CHECK`, and the grants for the runtime role.
   - `migrations/rls_policies.sql` exists in the repository. It was not reviewed for this document.
3. Create the runtime database role. It must not be superuser and must not have `BYPASSRLS`.
4. Set `CORS_ORIGINS` to the real frontend origins.
5. Set `ANTHROPIC_API_KEY` and the Stripe keys and price ids if those features are enabled. Without Stripe keys,
   the webhook returns 503.
6. Decide on `ADMIN_RATE_LIMIT_FAIL_OPEN` (section 9).
7. Point the health check at `/health`.

---

## 20. Known gaps and risks

| # | Item | Type | Action |
|---|---|---|---|
| 1 | No migrations for the current schema in the repository | Blocker | Write migrations (section 19) |
| 2 | RLS on `items` is defined only in tests | Blocker for tenant isolation | Add to migrations; run as non-superuser |
| 3 | Admin routes are not tenant-scoped; the admin role is global | Design decision | Confirm intent, or add tenant scoping |
| 4 | `get_request_tenant_db` and `get_current_tenant_id` are unused and accept a tenant from a header | Risk | Delete |
| 5 | `/me` and `/profile` tests use wrong or missing paths | Test gap | Fix the path, or implement the route |
| 6 | 401 and 403 use `http_error` | Contract gap | Add `unauthenticated` and `forbidden` codes |
| 7 | `admin_audit_log.created_at` has no index | Performance | Add in a migration |
| 8 | Redis is required for admin mutations and exports, and for IP limits, outside debug mode | Operational | Document in runbooks; decide fail-open for admin |
| 9 | Streaming requests are not token-metered | Billing gap | Decide whether to meter stream usage |
| 10 | Merkle manifest hashes changed in v19 | Compatibility | Regenerate any manifests created before v19 |
| 11 | About 155 modules are not wired into the app | Maintenance | Remove or move to a separate package |
| 12 | `rate_limit_per_minute` is read by nothing | Dead config | Remove |
| 13 | Request-id middleware is not mounted | Observability | Mount it, or remove it |
| 14 | `/api/v1/auth/session` is not described in this document | Documentation | Describe it |

---

## 21. Decisions

| Decision | Reason | Where |
|---|---|---|
| problem+json for every error | One response shape for clients | `exception_handlers.py` |
| Stable lowercase error codes | Clients can match on codes; renaming classes does not break them | `core/exceptions.py`, `ERROR_CODES_v18.md` |
| Token revocation and session cutoff in Redis | Revocation takes effect at once without a database lookup on every request | `services/auth_state.py` |
| Roles read from the database state | Role changes apply without re-login | `api/deps.py` |
| Tenant binding checked on every request | Moving a user to another tenant invalidates their tokens | `api/deps.py` |
| Fail-closed rate limiting | Brute-force protection is not lost silently when Redis fails | `api/rate_limit.py` |
| Admin audit row in the same transaction as the change | A change never happens without its audit row | `services/user_admin.py` |
| Export refuses instead of truncating | A partial export cannot serve as evidence | `services/user_admin.py` |
| Canonical JSON for Merkle hashes | Hashes must not depend on key order or process hash seed | `zk_verification/merkle_manifest.py` |
| Unreachable code removed in v19 | Reduce the surface that must be kept type-correct | `removed_unreachable_v19.zip` |
