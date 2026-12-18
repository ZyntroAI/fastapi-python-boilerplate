# Deployment Guide

> Project: ZyntroAI FastAPI Python Boilerplate  
> Version: 1.0.0 | Status: Draft — verify target platform and manifests

## 1. Purpose
Provide a controlled deployment framework for development, UAT, and production. คู่มือนี้กำหนดขั้นตอนเตรียมและปล่อยระบบโดยแยกสภาพแวดล้อมอย่างชัดเจน

## 2. Deployment Readiness
Before deployment:
- Confirm the target commit and release version.
- Confirm CI checks required by branch protection have passed.
- Review dependency and container scan results.
- Verify environment variables and secret references.
- Confirm database migration and rollback strategy.
- Confirm health/readiness probes and resource limits.
- Confirm monitoring and an accountable operator.

## 3. Environment Separation
| Environment | Purpose | Access |
|---|---|---|
| Development | Integration and early validation | Restricted engineering access |
| UAT | Acceptance testing | Approved testers |
| Production | Live service | Protected deployment approval |

Use separate credentials, databases, and infrastructure boundaries. Never reuse production secrets in lower environments.

## 4. Container Guidance
Use the repository's Dockerfile as the source of truth. Recommended checks:
- Run as a non-root user where feasible.
- Pin or control base-image updates.
- Use a `.dockerignore`.
- Avoid copying `.env`, credentials, caches, and test artifacts.
- Expose only the required application port.
- Configure health checks and graceful shutdown.
- Scan the built image before release.

## 5. Release Procedure
1. Select an approved immutable commit or tag.
2. Build the artifact once and record its digest.
3. Run automated tests and security checks.
4. Publish the artifact to the approved registry.
5. Deploy to the selected protected environment.
6. Verify readiness, logs, metrics, and key user flows.
7. Record release metadata and operator approval.

Do not rebuild a different artifact between validation and production promotion unless the release process explicitly verifies equivalence.

## 6. Database Migrations
- Review migration scripts before deployment.
- Prefer backward-compatible expand/contract changes.
- Back up data when risk warrants it.
- Define migration ownership and execution order.
- Do not assume a migration can be safely reversed.
- Verify application compatibility with both pre- and post-migration states.

## 7. Rollback
Rollback criteria should include failed readiness, elevated error rates, data-integrity risk, or a critical regression. Revert to a known-good artifact and follow the database recovery plan where schema changes are involved.

## 8. Post-Deployment Verification
- [ ] Deployment reports success.
- [ ] Health and readiness checks pass.
- [ ] Error rate and latency remain within expected bounds.
- [ ] Critical API flows work.
- [ ] No secrets appear in logs.
- [ ] Release record contains commit and artifact digest.

## 9. Related Documents
- [Configuration](../CONFIGURATION.md)
- [Security Architecture](../security/SECURITY_ARCHITECTURE.md)
- [Operations Runbook](../operations/OPERATIONS_RUNBOOK.md)
