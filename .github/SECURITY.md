# Security Policy

## Supported Versions

Security fixes are applied to the latest commit on the `main` branch.

| Branch / Version | Supported |
|---|---|
| `main` (latest) | Yes |
| Older commits / forks | No |

## Reporting a Vulnerability

Please do **not** open a public GitHub issue for security vulnerabilities.

Instead, report vulnerabilities privately via GitHub Security Advisories:
- https://github.com/ZyntroAI/fastapi-python-boilerplate/security/advisories/new

*(Or replace this line with your dedicated security contact email if preferred.)*

When submitting a report, please include:
- A clear description of the vulnerability and its potential impact.
- Affected file path(s), endpoint(s), or configuration settings.
- Steps to reproduce or a minimal proof of concept (without including real user data or secrets).

We aim to acknowledge reports within 48 hours and provide status updates as we investigate and prepare a fix.

## Security Expectations for Deployments

When running this boilerplate in production, operators are responsible for:

- **Secrets Management**: Never commit `.env` files or API keys to Git. Use a secrets manager or runtime environment variables, and rotate any credentials that may have been exposed in Git history.
- **Authentication & Fail-Closed Defaults**: Set a strong `SECRET_KEY` and keep `DEBUG=false`. Do not bypass `CurrentPrincipal` or accept client-supplied `X-Tenant-Id` headers on authenticated routes.
- **Rate Limiting & Proxies**: Configure `REDIS_URL` (enforced at startup when `DEBUG=false`) and set `TRUSTED_PROXY_SET` accurately so `X-Forwarded-For` cannot be spoofed.
- **CORS & Static Files**: Set explicit origins in `CORS_ORIGINS` (never `["*"]` with `allow_credentials=True`). Do not place uploads, reports, or sensitive files inside `app/static/`.
- **Database Isolation**: Ensure PostgreSQL Row-Level Security policies (`migrations/rls_policies.sql`) are applied to production and test databases, and never run with a superuser role that bypasses RLS.
