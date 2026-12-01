# FastAPI Coding Standard

Thai version: [docs/th/coding-standard.md](th/coding-standard.md)

Scope: `app/` and `services/`. **MUST** blocks review if skipped. **SHOULD** needs a stated reason to skip.

| Level | ID | Rule | How |
|---|---|---|---|
| MUST | A1 | No blocking calls in `async def` | Use `httpx`/`asyncpg`, or write a plain `def` |
| MUST | A2 | Create clients in `lifespan` | Store on `app.state`, share across requests |
| MUST | D1 | No N+1 queries | `selectinload` or `joinedload` |
| MUST | P1 | `response_model` on every endpoint | Prevents leaks, makes the schema explicit |
| MUST | S2 | Never commit secrets | Read from env via `pydantic-settings` |
| SHOULD | S1 | Protect mutating routes | Add auth via `Depends()` or `dependencies=[...]` |
| SHOULD | L1 | Use logging, not `print()` | `logging.getLogger(__name__)` |
| SHOULD | D2 | Paginate every list | Default `limit=50`, max `200` |
| SHOULD | C1 | Cache hot reads | Redis with TTL; delete key on change |
| SHOULD | B1 | Slow work off the request path | `BackgroundTasks` or a queue (Celery/ARQ) |
| SHOULD | Q1 | Test every new endpoint | `pytest` + `httpx.AsyncClient` |
| SHOULD | R1 | No duplicated code or docs | Extract shared logic into `services/`; `python tools/check_duplicates.py` must pass |

## Examples

```python
# A1 bad
async def rate():
    return requests.get(URL).json()

# A1 good
async def rate():
    async with httpx.AsyncClient() as c:
        return (await c.get(URL)).json()
```

```python
# D1 good
stmt = select(User).options(selectinload(User.orders))
```

## Automated checks

| Rule | Checked by | What it looks for |
|---|---|---|
| A1 | `tools/check_standards.py` | Known blocking calls (`requests.*`, `time.sleep`, `subprocess.*`) inside `async def` |
| A2 | `tools/check_standards.py` | Client constructors inside route handlers, unless used as a `with` context manager |
| D1 | `tools/check_standards.py` | Heuristic: awaited DB call inside a loop. Review manually |
| P1 | `tools/check_standards.py` | Route with no `response_model` and no return annotation |
| S2 | `tools/check_standards.py` | Secret-like names assigned string literals, token-shaped literals |
| D2 | `tools/check_standards.py` | Heuristic: list response with no `limit`/`offset`/`page` parameter (warning) |
| S1 | `tools/check_standards.py` | Heuristic: POST/PUT/PATCH/DELETE route with no `Depends()` (public paths like `/login` are skipped) |
| Q1 | `tools/check_standards.py` | Heuristic: route path never appears under `tests/` |
| L1 | `tools/check_standards.py` | `print()` in application code |
| R1 | `tools/check_duplicates.py` | Repeated blocks, duplicate routes, duplicate docs content |

Suppress one finding with `# noqa: A1` on the reported line, and explain why in the PR.
Run locally: `python tools/check_standards.py` (add `--strict` to fail on SHOULD items too).

## Configuration and adoption

Levels, paths and extra patterns live in `standards.toml`; set a rule to `off`, `SHOULD` or `MUST` per project. To adopt the checker on an existing codebase without fixing everything first, record today's findings and fail only on new ones:

```bash
python tools/check_standards.py --write-baseline standards-baseline.json
```

Commit the baseline file. Later runs pick it up automatically and report how many findings it hides. Use `--explain A1` for the reason behind a rule and `--list-rules` for the full list.

## Review process
1. Author fills the PR template.
2. Reviewer fills the review form and pastes the Markdown result into the PR.
3. Any failed MUST item = changes requested.