---
description: Deterministic unit and integration testing standards
applyTo: "**/*.{test,spec}.{ts,tsx},tests/**/*.py"
---

# Test Files

- Follow Arrange / Act / Assert structure and name tests after observable behavior, not internal implementation details.
- Reuse shared factories and fixtures (e.g., `tests/fixtures/` or `conftest.py`) instead of copy-pasting setup blocks.
- Mock external network, clock, and third-party billing boundaries; keep tests deterministic and free of real sleeps.
- When fixing a bug, add a regression test that fails before the fix and passes after.
- Avoid snapshot tests for large or volatile payloads; assert explicit fields or contracts instead.
