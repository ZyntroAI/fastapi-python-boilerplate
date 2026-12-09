# FastAPI Coding Guidelines (Vibe-Coding Edition)
 
Scope: `app/` and `services/` only. Frontend assets and database migrations are out of scope unless explicitly requested.
 
---
 
## 1. Layering
 
| Layer | Responsibility | Must NOT |
|---|---|---|
| `app/routers/` | Parse input, call a service, return a schema | Call SDKs, run queries, branch on business rules |
| `services/` | Business logic and all external I/O (LLM providers, Supabase, Redis, third-party APIs) | Import FastAPI or touch `Request` objects |
| `app/schemas/` | Pydantic v2 request and response models | Return ORM rows, raw dicts, or upstream payloads |
| `app/core/config.py` | Single `Settings` class built on pydantic-settings | Scatter `os.getenv` calls across the codebase |
 
```python
# app/routers/chat.py
@router.post("/messages", response_model=MessageOut, status_code=201)
async def create_message(
    payload: MessageIn,
    svc: Annotated[ChatService, Depends(get_chat_service)],
) -> MessageOut:
    return await svc.create_message(payload)
```
 
```python
# app/core/config.py
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
 
    groq_api_key: SecretStr
    cors_origins: list[str] = []
```
 
---
 
## 2. Async Rules
 
- Never call a blocking client inside `async def`. Use `httpx.AsyncClient`, or wrap the call in `asyncio.to_thread`.
- Create shared clients once in `lifespan`, store them on `app.state`, and reuse them. Never build a client inside a route handler (GL012).
- Never discard a task. Keep a reference and await or cancel it (GL014).
- For fan-out calls, use `asyncio.gather` behind an `asyncio.Semaphore` to cap concurrency.
 
```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.http = httpx.AsyncClient(timeout=10.0)
    try:
        yield
    finally:
        await app.state.http.aclose()
```
 
---
 
## 3. Contracts
 
- Every route declares `response_model` and an explicit `status_code`.
- Constrain inputs with `Field(...)`: `min_length`, `max_length`, `ge`, `le`.
- Every list endpoint is paginated, with `limit` capped server-side (for example, `le=100`).
 
---
 
## 4. Errors
 
- Define one domain exception hierarchy in `services/`.
- Map domain exceptions to HTTP responses in one place, using `@app.exception_handler`.
- No bare `except:` and no `except Exception: pass`. Log and re-raise, or raise a typed error.
- Use one error body shape across all endpoints.
- Every LLM or SDK call in `services/` sits in a `try` that catches typed exceptions and raises a domain error. One exception handler maps that error to HTTP (GL019).
 
---
 
## 5. Security
 
- Secrets come only from environment variables, typed as `SecretStr`. Keep `.env` in `.gitignore`.
- Authentication is a dependency (`Depends(get_current_user)`), applied at the router level. Do not copy it into each endpoint.
- CORS origins come from config. Never combine `"*"` with credentials.
- Do not log tokens, passwords, or full request bodies.
- No hardcoded secret literals in code, defaults, or keyword arguments. Load them from `Settings` (GL015).
- Protected routes use one API-key dependency. It fails closed (503) when no key is configured, and it compares keys with `hmac.compare_digest`, never with `==` (GL020).
 
---
 
## 6. Performance
 
- Stream LLM output with `StreamingResponse` or SSE instead of buffering the full response.
- Avoid N+1 queries. Use joins or batch reads.
- Cache idempotent external reads in Redis with an explicit TTL.
- Every HTTP and LLM client gets an explicit `timeout` (GL011). Redis clients set `socket_timeout` and `socket_connect_timeout`.
- Async generators that do I/O wrap their body in `try/finally`, so the upstream connection closes on client disconnect (GL013).
- LLM SDK clients get an explicit `max_retries` (GL016).
- SSE responses send `Cache-Control: no-cache` and `X-Accel-Buffering: no`, so ingress proxies do not buffer the stream (GL017).
- Long-lived SSE streams send a keep-alive comment while idle. Consume the source in a producer task, connected to the response loop by a bounded queue, and cancel that task in `finally`. Never cancel a generator through `asyncio.wait_for`, because that can finish the generator early. After cancelling a task, await it with `asyncio.gather(task, return_exceptions=True)`. Do not wrap the await in `suppress(CancelledError)`, because that also swallows a cancellation from outside, such as shutdown (GL018). The same applies to `except CancelledError` without a `raise`.
 
---
 
## 7. Vibe-Coding Guardrails
 
- **One concern per change.** If a diff touches routing, services, and schemas together, split it.
- **Read every generated block before accepting it.** Generated code often uses outdated APIs, such as v1-style `.dict()` where v2 uses `.model_dump()`. Check calls against the pinned FastAPI and Pydantic versions.
- **Search before creating.** Grep for an existing helper before writing a new one.
- **Delete dead code** instead of commenting it out.
- **Keep prompts, model names, and thresholds in config**, not inline strings.
- **Ask the model to list its assumptions** before running anything.
 
---
 
## 8. Merge Gate
 
```bash
ruff check . && ruff format --check . && mypy app services && pytest -q
```
 
- Test `services/` directly with plain unit tests.
- Test routes with `app.dependency_overrides` to swap in fakes.
 
---
 
## 8. Operations
 
- Liveness and readiness are separate, public endpoints. Liveness never calls an external service. Readiness reports each dependency and answers 503 when one is missing.
- Every response carries `X-Request-ID`. The middleware keeps a safe incoming id and generates one otherwise. A logging filter writes it into each record.
- Use a pure ASGI middleware for anything that wraps streaming responses. `BaseHTTPMiddleware` buffers bodies.
- Test the failure path against a real server. Restart Redis in an integration test, and assert that the listener recovers and delivers again.
- Fan-out across replicas uses Redis pub/sub. Each replica runs one listener, and readiness fails when that listener is not subscribed, so delivery cannot stop on one replica without the orchestrator noticing.
- Browsers never hold the API key. A backend exchanges it for a short-lived, room-bound stream ticket, and `EventSource` carries that ticket in its query string.
 
## Review Checklist
 
- [ ] Router contains no external calls or queries
- [ ] All I/O lives in `services/`
- [ ] `response_model` is set, and no raw dicts are returned
- [ ] No blocking calls on async paths
- [ ] Secrets are read from `Settings`
- [ ] List endpoints are paginated
- [ ] New service logic has tests
 
---
 
Bracketed rule IDs (GL001–GL015) are enforced by `guidelines/checker.py`. See `README.md` for the full map.
 
## Rule Cross-Reference
 
Each checker rule belongs to one section above. The README rule table gives the full text.
 
| Section | Rules |
|---|---|
| Merge gate | GL000 |
| 1. Layering | GL002, GL005, GL007, GL009 |
| 2. Async rules | GL006, GL012, GL014, GL018 |
| 3. Contracts | GL003, GL004, GL008 |
| 4. Errors | GL001, GL019 |
| 5. Security | GL002, GL015, GL020 |
| 6. Performance | GL011, GL013, GL016, GL017 |
| 7. Vibe-coding guardrails | GL010 |
 
 
