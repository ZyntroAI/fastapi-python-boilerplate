# Operations Runbook

> Project: ZyntroAI FastAPI Python Boilerplate  
> Version: 1.0.0 | Status: Draft — populate service-specific commands and contacts

## 1. Purpose
Provide a repeatable first-response procedure for service health and common operational incidents. คู่มือนี้ช่วยให้ผู้ดูแลระบบตรวจสอบอาการและตอบสนองต่อเหตุขัดข้องอย่างเป็นขั้นตอน

## 2. Operational Safety
- Use approved accounts and least-privilege access.
- Do not paste secrets or personal data into tickets or chat.
- Prefer read-only diagnosis before making changes.
- Record the time, affected environment, commit/release, and actions taken.
- Escalate security incidents through the private process in `SECURITY.md`.

## 3. Initial Triage
1. Confirm the affected environment and user impact.
2. Check deployment status and recent changes.
3. Inspect health/readiness status if implemented.
4. Review error rate, latency, resource saturation, and dependency health.
5. Check application logs using a correlation/request ID.
6. Determine whether the issue is ongoing, intermittent, or resolved.

## 4. Incident Matrix
| Symptom | Initial checks | Escalation |
|---|---|---|
| API unavailable | Process/container, ingress, readiness, recent deploy | Platform/on-call owner |
| High latency | CPU/memory, DB pool, external call latency | Backend/platform owner |
| Database errors | Connectivity, pool exhaustion, migration state | Database owner |
| Redis errors | Connectivity, authentication, memory/evictions | Platform owner |
| Authentication failures | Identity provider status, key rotation, clock skew | Security/identity owner |
| Agent tasks stuck | Queue depth, worker leases, retries, dependency status | Runtime owner |

## 5. Safe Response Procedure
- Preserve diagnostic evidence.
- Avoid destructive commands until impact and recovery path are understood.
- Apply a documented mitigation or rollback with required approval.
- Verify service recovery from the user-facing path.
- Monitor for recurrence.
- Create a follow-up issue with root cause and corrective actions.

## 6. Recovery and Rollback
Use the deployment guide and platform-specific runbooks. Database restoration, destructive data operations, and credential rotation require an approved plan and authorized operator.

## 7. Incident Record Template
```text
Incident ID:
Environment:
Start / End (UTC):
Impact:
Affected release / commit:
Symptoms:
Detection source:
Actions taken:
Recovery verification:
Root cause:
Corrective actions:
Owner:
```

## 8. Routine Checks
- Review failed deployments and recurring alerts.
- Verify backups according to the approved schedule.
- Review dependency and container findings.
- Confirm certificates and credentials are rotated through approved processes.
- Exercise restoration and rollback procedures periodically.

## 9. Related Documents
- [Deployment](../deployment/DEPLOYMENT.md)
- [Security Architecture](../security/SECURITY_ARCHITECTURE.md)
- [CI Runbook](../CI_RUNBOOK.md)
- [Security Policy](../../SECURITY.md)
