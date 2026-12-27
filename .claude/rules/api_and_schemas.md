---
paths:
  - "app/**/routers/**/*.py"
  - "app/**/schemas/**/*.py"
---

- Keep routers thin: Pydantic v2 validation, auth/tenant dependency injection, service delegation, and typed response models.
- Never return raw exception messages, stack traces, or unredacted request payloads in error responses.
- Log with `structlog` using bound context keys; scrub tokens, cookies, and PII before logging.
