## Summary
<!-- What changed and why, in 1-3 lines -->

## Scope
- [ ] Only `app/` and `services/` touched
- [ ] No frontend assets or migrations changed (or explained below)

## Checklist
- [ ] A1 No blocking calls in `async def`
- [ ] A2 Clients created in `lifespan`
- [ ] D1 No N+1 queries
- [ ] D2 Lists are paginated
- [ ] P1 `response_model` on every endpoint
- [ ] S2 No secrets in code or logs
- [ ] Q1 Tests added or updated
- [ ] Q2 `ruff` and `mypy` pass
- [ ] R1 No duplicated code (`python tools/check_duplicates.py` passes)

## How to test
<!-- Commands or steps -->

## Performance impact
<!-- Before/after numbers, or "none" -->