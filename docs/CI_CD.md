ZyntroAI — CI/CD Engineering Standards

Project: fastapi-python-boilerplate
Document Version: 1.0.0
Platform: GitHub Actions
Strategy: Continuous Integration / Continuous Delivery

---

1. Purpose

This document defines automated build, testing, security validation, artifact management, and deployment standards.

เอกสารนี้กำหนดมาตรฐานระบบ CI/CD เพื่อให้ทุกการเปลี่ยนแปลงผ่านการตรวจสอบคุณภาพ ความปลอดภัย และความพร้อมก่อนนำขึ้นใช้งาน

2. CI/CD Architecture

Developer
    |
    v
Feature Branch
    |
    v
Pull Request
    |
    v
GitHub Actions
    |
    +---- Python Matrix
    |
    +---- Ruff
    |
    +---- Mypy
    |
    +---- Pytest
    |
    +---- Coverage
    |
    +---- CodeQL
    |
    +---- Secret Scan
    |
    +---- Dependency Review
    |
    +---- Docker Build
    |
    +---- Container Scan
    |
    v
Quality Gate
    |
    v
Code Review
    |
    v
Merge
    |
    v
Release
    |
    +---- Development
    |
    +---- UAT
    |
    +---- Production

3. Workflow Directory

Recommended organization:

.github/workflows/
│
├── ci.yml
├── python-matrix.yml
├── lint.yml
├── typecheck.yml
├── test.yml
├── coverage.yml
│
├── codeql.yml
├── secret-scan.yml
├── dependency-review.yml
├── security-scan.yml
│
├── docker-build.yml
├── docker-scan.yml
├── image-attestation.yml
│
├── deploy-dev.yml
├── deploy-uat.yml
│
└── release.yml

Only workflows that are actually implemented should be listed as active repository capabilities.

4. Workflow Responsibilities

Workflow| Responsibility
"ci.yml"| Main quality gate
"python-matrix.yml"| Python compatibility
"lint.yml"| Ruff validation
"typecheck.yml"| Mypy
"test.yml"| Pytest
"coverage.yml"| Coverage reporting
"codeql.yml"| Static security analysis
"secret-scan.yml"| Secret detection
"dependency-review.yml"| PR dependency review
"security-scan.yml"| Dependency and source scanning
"docker-build.yml"| Container build
"docker-scan.yml"| Container vulnerability scanning
"image-attestation.yml"| Artifact provenance
"deploy-dev.yml"| Development deployment
"deploy-uat.yml"| UAT deployment
"release.yml"| Release automation

5. Branch Strategy

main
  |
  +---- develop
           |
           +---- feature/*
           |
           +---- fix/*
           |
           +---- security/*
           |
           +---- release/*

Branch Rules

main

- Production-ready code.
- Pull Request required.
- Required status checks.
- Approved review required.
- No direct push.

develop

- Integration branch.
- CI checks required.
- Feature integration.

feature/*

- New functionality.
- Tests required.
- Pull Request required.

security/*

- Security remediation.
- Security-focused review.
- Regression tests required.

6. Python Validation

The supported Python matrix must match "requires-python" in "pyproject.toml".

Example for a project requiring Python 3.12 or newer:

strategy:
  matrix:
    python-version: ["3.12", "3.13"]

Do not test unsupported Python versions as if they were officially supported.

7. Quality Gate

Required checks should include:

ruff check .

ruff format --check .

mypy app

pytest

Optional security checks:

bandit -r app

pip-audit

Frontend checks:

cd frontend

npx tsc --noEmit

npm run lint

npm run build

8. Security Workflow Requirements

GitHub Actions should follow least privilege.

Example:

permissions:
  contents: read

Grant additional permissions only to jobs that need them.

Examples:

permissions:
  contents: read
  security-events: write

For image attestation, use the required permissions for the selected attestation action.

Additional requirements:

- Pin third-party Actions to verified commit SHAs.
- Use concurrency controls.
- Set job timeouts.
- Avoid printing secrets.
- Avoid using untrusted PR input in privileged workflows.
- Separate build and deployment permissions.

9. Docker Pipeline

Recommended process:

1. Validate Dockerfile.
2. Build image.
3. Run image tests.
4. Scan image.
5. Generate provenance.
6. Publish image.
7. Verify provenance before deployment.

Example:

docker build -t zyntroai-fastapi:test .

Container scanning should establish a documented vulnerability policy.

Critical and high vulnerabilities should be reviewed according to the project's security exception policy.

10. Deployment Environments

Use GitHub Environments:

Environment| Purpose
development| Development testing
uat| User acceptance testing
production| Production release

Production requirements:

- Protected deployment environment.
- Required reviewers.
- Restricted deployment branches.
- Environment-scoped secrets.
- Deployment audit trail.
- Rollback procedure.

11. Release Strategy

Recommended release format:

v1.0.0
v1.1.0
v1.1.1

Use semantic versioning:

- MAJOR: Breaking changes.
- MINOR: Backward-compatible features.
- PATCH: Backward-compatible fixes.

Each release should include:

- Version tag.
- Release notes.
- Tested commit.
- Build artifact.
- Provenance evidence where configured.

12. Auto Merge Policy

Automated merge must require:

1. All required checks pass.
2. Required reviews are approved.
3. No merge conflicts.
4. Required security checks pass.
5. The "automerge" label is present.
6. Branch protection rules are satisfied.

Automation must never bypass repository protection policies.

13. Failure Handling

When a workflow fails:

1. Identify the failing job.
2. Inspect logs and annotations.
3. Determine root cause.
4. Fix the smallest affected scope.
5. Add regression coverage where appropriate.
6. Re-run the workflow.
7. Record the resolution.

Never suppress a failing quality gate simply to obtain a green build.

14. Operational Metrics

Recommended metrics:

- CI success rate.
- Average build duration.
- Test failure rate.
- Deployment frequency.
- Deployment failure rate.
- Mean time to recovery.
- Security remediation time.

15. References

- GitHub Actions: https://docs.github.com/actions
- Workflow Security: https://docs.github.com/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions
- Docker: https://docs.docker.com/
- CodeQL: https://codeql.github.com/docs/
- Trivy: https://trivy.dev/

---

Maintained by ZyntroAI Engineering

CI/CD configuration must be tested against the actual repository workflows before being considered production-ready.
