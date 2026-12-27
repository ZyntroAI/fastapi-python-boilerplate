---
description: Validation, auth, error handling, and response contracts for API routes
applyTo: "src/app/api/**/route.ts,apps/api/src/routes/**/*.ts"
---

# API Routes

- Validate request bodies, query params, and path params with Zod (or your project schema layer) at the boundary before touching DB or domain code.
- Enforce authentication and authorization checks explicitly in every handler; never rely on middleware alone for resource-level ownership.
- Return consistent error shapes and appropriate HTTP status codes; never leak stack traces, raw SQL errors, or internal tokens.
- Delegate business logic to service modules and keep route handlers thin (parse -> authorize -> call service -> serialize).
- Use parameterized queries or ORM builders; never concatenate user input into SQL or shell commands.
