Security Policy

Project: ZyntroAI FastAPI Python Boilerplate
Organization: ZyntroAI
Policy Version: 1.0.0

1. Supported Versions

Security fixes are prioritized for actively maintained versions.

Version| Support
main| Active development
Latest stable release| Security updates
Older releases| Best effort

Support status must be updated when releases are published or maintenance policies change.

2. Reporting a Vulnerability

If you discover a security vulnerability, please report it privately.

GitHub Private Vulnerability Reporting:

https://github.com/ZyntroAI/fastapi-python-boilerplate/security/advisories/new

Do not disclose exploitable vulnerability details through public GitHub Issues.

3. Report Information

Please include:

- Vulnerability description.
- Affected component.
- Affected version or commit.
- Security impact.
- Reproduction steps.
- Proof of concept, if safe to provide.
- Suggested remediation, if available.

Do not include real credentials, personal data, or production secrets in reports.

4. Response Process

Private Report
      |
      v
Acknowledgement
      |
      v
Security Triage
      |
      v
Impact Assessment
      |
      v
Remediation
      |
      v
Security Validation
      |
      v
Coordinated Disclosure
      |
      v
Release

5. Severity Classification

Severity| Priority
Critical| Immediate investigation
High| High-priority remediation
Medium| Scheduled remediation
Low| Routine maintenance

Actual remediation deadlines depend on impact, exploitability, and operational risk.

6. Security Scope

This policy covers:

- FastAPI backend.
- React frontend.
- Authentication and authorization.
- PostgreSQL and Redis.
- AI agent runtime.
- External tool adapters.
- Docker images.
- Kubernetes configurations.
- GitHub Actions.
- Third-party dependencies.

7. Security Practices

The project recommends:

- CodeQL analysis.
- Dependabot alerts.
- Dependency Review.
- Secret Scanning.
- Bandit.
- pip-audit.
- Trivy.
- Least-privilege GitHub Actions permissions.
- Secure secret management.
- Tenant isolation testing.

8. Disclosure Policy

Please allow maintainers reasonable time to investigate and remediate reported vulnerabilities before public disclosure.

Coordinated disclosure should avoid exposing users to unnecessary risk.

9. References

- GitHub Security Advisories: https://docs.github.com/code-security/security-advisories
- GitHub Private Vulnerability Reporting: https://docs.github.com/code-security/security-advisories/working-with-repository-security-advisories/configuring-private-vulnerability-reporting-for-a-repository
- OWASP: https://owasp.org/

---

Maintained by ZyntroAI Security Engineering
