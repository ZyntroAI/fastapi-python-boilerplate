---
name: check-ci
description: Run Ruff, Pyright strict mode, Alembic drift check, and targeted Pytest before finishing.
---

1. Run `ruff check .` and `ruff format --check .`.
2. Run `pyright`.
3. Run `pytest -q` (or the smallest suite covering modified modules).
4. Summarize any remaining failures or skipped checks—do not claim green if a command was skipped.
