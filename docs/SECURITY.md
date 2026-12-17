ZyntroAI — Security Engineering Standards

Project: fastapi-python-boilerplate
Document Version: 1.0.0
Classification: Engineering Security Policy

---

1. Purpose

This document defines security requirements for application development, infrastructure, dependencies, AI agent execution, and deployment.

เอกสารนี้กำหนดมาตรฐานความปลอดภัยของระบบ ZyntroAI ครอบคลุม Backend, Frontend, Database, AI Runtime, Docker และ GitHub Actions

2. Security Principles

1. Least Privilege.
2. Defense in Depth.
3. Secure by Default.
4. Zero Trust.
5. Tenant Isolation.
6. Secrets Management.
7. Input Validation.
8. Auditability.
9. Secure Dependency Management.
10. Continuous Security Monitoring.

3. Security Scope

Component| Security Requirements
FastAPI| Authentication and authorization
React| Secure client-side handling
PostgreSQL| Access control and RLS
Redis| Authentication and network restrictions
AI Runtime| Tool permissions and execution isolation
Docker| Minimal and secure images
Kubernetes| RBAC and workload isolation
GitHub Actions| Least-privilege permissions
Dependencies| Vulnerability monitoring
Secrets| Secure storage and rotation

4. Secrets Management

4.1 Prohibited Practices

Never commit:

- API keys.
- Database passwords.
- JWT signing secrets.
- Provider credentials.
- Production ".env" files.
- Private keys.
- Access tokens.

4.2 Approved Secret Sources

Environment| Recommended Source
Local| Untracked ".env"
GitHub Actions| GitHub Secrets
Development| Environment-scoped secrets
UAT| Protected environment secrets
Production| Secret Manager / Kubernetes Secrets

4.3 Secret Rotation

When a credential is exposed:

1. Revoke the exposed credential.
2. Generate a replacement.
3. Update the authorized secret store.
4. Inspect Git history and affected logs.
5. Review possible unauthorized access.
6. Record the incident.
7. Verify the affected integration.

Removing a secret from the current file does not remove it from Git history.

5. Authentication and Authorization

Authentication must validate the identity of the caller.

Authorization must determine whether the caller can access a specific resource.

Recommended controls:

- JWT signature validation.
- Expiration validation.
- Issuer and audience validation where applicable.
- Role-based access control.
- Tenant-aware authorization.
- Rate limiting.
- Secure error handling.

Never trust a tenant identifier supplied by a client without validating its relationship to the authenticated principal.

6. Database Security

Production database requirements:

- PostgreSQL with encrypted network connections where applicable.
- Dedicated application database users.
- Restricted database privileges.
- Parameterized queries.
- Secure migration permissions.
- Backup protection.
- Tenant-aware data access.

Row-Level Security

For multi-tenant deployments, PostgreSQL RLS should be enabled and tested.

Example policy concept:

ALTER TABLE tasks ENABLE ROW LEVEL SECURITY;

ALTER TABLE tasks FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation
ON tasks
USING (
    tenant_id = current_setting('app.tenant_id', true)::uuid
)
WITH CHECK (
    tenant_id = current_setting('app.tenant_id', true)::uuid
);

This is an illustrative policy. Production implementation must also address connection pooling, transaction-scoped tenant context, missing tenant values, privileged database roles, and policy testing.

7. API Security

Required controls:

- Request schema validation.
- Response data filtering.
- Authentication middleware.
- Authorization dependencies.
- Rate limiting.
- Request size limits.
- Secure CORS configuration.
- Exception handling.
- Request timeouts.

Avoid exposing internal stack traces or sensitive configuration through API responses.

8. AI Agent Runtime Security

AI agent execution requires additional security boundaries.

Tool Security

Every tool adapter should define:

- Allowed operations.
- Required permissions.
- Input schema.
- Execution timeout.
- Output validation.
- Error handling.
- Audit events.

Agent Execution Controls

- Do not expose unrestricted system access.
- Do not allow arbitrary privileged commands.
- Validate tool arguments.
- Apply tenant-aware authorization.
- Limit execution duration.
- Bound retries.
- Record execution history.
- Require human approval for sensitive operations.

Provider Security

- Store provider credentials securely.
- Do not expose API keys to frontend clients.
- Apply request timeouts.
- Use provider-specific retry policies.
- Handle provider errors without leaking secrets.

9. Dependency Security

Use automated dependency monitoring.

Recommended tools:

Tool| Purpose
Dependabot| Dependency update alerts
pip-audit| Python vulnerability detection
Dependency Review| Pull Request dependency review
CodeQL| Static code analysis
Bandit| Python security linting
Trivy| Container and filesystem scanning

All dependency updates should be reviewed and tested before merging.

10. Docker and Kubernetes Security

Docker

- Use trusted base images.
- Pin image versions.
- Avoid root execution.
- Exclude unnecessary files.
- Scan container images.
- Avoid embedding secrets in image layers.

Kubernetes

- Apply RBAC.
- Use restricted service accounts.
- Configure resource requests and limits.
- Restrict network access.
- Use security contexts.
- Store secrets outside source code.
- Apply workload isolation.

11. GitHub Actions Security

Workflow requirements:

permissions:
  contents: read

Additional permissions must be explicitly granted per job.

Required practices:

- Pin third-party actions to verified commit SHAs.
- Avoid excessive permissions.
- Restrict production deployment environments.
- Protect privileged workflows from untrusted pull request code.
- Avoid secret exposure in logs.
- Use short-lived credentials where supported.
- Verify release artifacts.

12. Security Validation

Run applicable checks:

ruff check .

bandit -r app

pip-audit

pytest

Also validate:

- CodeQL results.
- Secret scanning alerts.
- Dependency Review findings.
- Docker image scan results.
- Kubernetes configuration.
- Authentication and authorization tests.

13. Vulnerability Severity

Severity| Required Response
Critical| Immediate containment and remediation
High| Prioritized remediation
Medium| Scheduled remediation
Low| Track and address through maintenance

Response deadlines should be defined by the organization's vulnerability management policy.

14. Incident Response

Security incident handling:

Detection
   |
   v
Triage
   |
   v
Containment
   |
   v
Investigation
   |
   v
Remediation
   |
   v
Recovery
   |
   v
Post-Incident Review

Document:

- Incident identifier.
- Affected services.
- Detection source.
- Impact assessment.
- Containment actions.
- Remediation.
- Recovery verification.
- Lessons learned.

15. Security Review Checklist

- [ ] No committed secrets.
- [ ] Authentication enforced.
- [ ] Authorization validated.
- [ ] Tenant isolation tested.
- [ ] Input validation implemented.
- [ ] Dependencies reviewed.
- [ ] Security scans completed.
- [ ] Docker configuration reviewed.
- [ ] Workflow permissions restricted.
- [ ] Audit logging enabled where required.
- [ ] Backup and recovery strategy documented.

16. Reporting Vulnerabilities

Report vulnerabilities through:

https://github.com/ZyntroAI/fastapi-python-boilerplate/security/advisories

Do not publish exploitable vulnerability details in public issues before coordinated disclosure.

---

Maintained by ZyntroAI Security Engineering

This document describes security requirements and recommended controls. Compliance must be verified through implementation, testing, and operational evidence.
