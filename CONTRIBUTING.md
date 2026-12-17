Contributing to ZyntroAI FastAPI Python Boilerplate

Project: ZyntroAI
Document Version: 1.0.0

Thank you for contributing to ZyntroAI.

This document defines contribution standards for developers, maintainers, and AI coding agents.

เอกสารนี้กำหนดแนวทางการพัฒนา การแก้ไขโค้ด การทดสอบ และการส่ง Pull Request เพื่อให้ทุกการเปลี่ยนแปลงมีคุณภาพและตรวจสอบได้

---

1. Contribution Principles

All contributions should follow:

1. Preserve existing working functionality.
2. Prefer minimal and maintainable changes.
3. Follow the existing architecture.
4. Include tests for new behavior.
5. Validate security-sensitive changes.
6. Update documentation when necessary.
7. Never claim unverified test results.

2. Before Starting

Inspect the repository before making changes.

Required files to review:

README.md
CONTRIBUTING.md
docs/ARCHITECTURE.md
docs/CI_CD.md
docs/SECURITY.md
pyproject.toml
requirements.txt

Also inspect:

.github/workflows/
app/
backend/
frontend/
tests/
docker/
k8s/

Not all directories are necessarily active application modules. Verify their actual usage before changing them.

3. Development Environment

Backend

python -m venv .venv

source .venv/bin/activate

pip install --upgrade pip

pip install -e ".[dev,otel]"

Frontend

cd frontend

npm install

4. Branch Naming

Use the following naming convention:

feature/<description>
fix/<description>
security/<description>
docs/<description>
refactor/<description>
test/<description>
chore/<description>

Examples:

feature/agent-task-api

fix/config-validation

security/dependency-updates

docs/architecture-guide

refactor/api-router

5. Commit Convention

Use Conventional Commits.

Format:

<type>(<scope>): <description>

Examples:

feat(api): add task submission endpoint

fix(config): validate production environment

fix(security): restrict tenant access

docs(readme): update installation guide

test(runtime): add worker recovery tests

refactor(database): centralize session management

ci(workflows): improve docker build validation

6. Coding Standards

Python

- Follow PEP 8.
- Add type hints.
- Use Pydantic for input validation.
- Use async functions for asynchronous I/O.
- Avoid unnecessary global state.
- Handle exceptions explicitly.
- Keep business logic outside API routes.
- Use SQLAlchemy consistently.

TypeScript

- Enable strict type checking.
- Avoid "any" unless explicitly justified.
- Prefer reusable components.
- Keep API communication in service modules.
- Validate external data.
- Avoid duplicating application logic.

YAML

- Use consistent indentation.
- Quote ambiguous string values.
- Set explicit permissions.
- Pin third-party actions to verified SHAs.
- Add timeouts to workflow jobs.

7. Architecture Rules

Before adding a module:

1. Check whether a similar module already exists.
2. Check import dependencies.
3. Check existing API contracts.
4. Identify test coverage.
5. Document architectural changes.

Avoid:

- Duplicate FastAPI entry points.
- Duplicate configuration classes.
- Circular imports.
- Unnecessary abstractions.
- Uncontrolled direct database access.
- Hardcoded secrets.

8. Testing Requirements

Python

ruff check .

ruff format --check .

mypy app

pytest

Coverage

pytest --cov=app --cov-report=term-missing

Security

bandit -r app

pip-audit

Frontend

cd frontend

npx tsc --noEmit

npm run lint

npm run build

Run commands that are supported by the current repository configuration.

Document commands that could not be executed and explain why.

9. Pull Request Requirements

Every Pull Request should include:

Description

- What changed?
- Why was it changed?
- Which modules are affected?

Validation

- Tests executed.
- Lint results.
- Type checking results.
- Security checks.
- Docker build results where applicable.

Risk Assessment

- Breaking changes.
- Database migration requirements.
- Configuration changes.
- Security implications.
- Deployment considerations.

10. Pull Request Template

## Summary

Describe the changes.

## Motivation

Explain why the changes are necessary.

## Changes

- [ ] Backend
- [ ] Frontend
- [ ] Database
- [ ] AI Runtime
- [ ] CI/CD
- [ ] Security
- [ ] Documentation

## Validation

- [ ] Tests passed
- [ ] Ruff passed
- [ ] Mypy passed
- [ ] Security checks completed
- [ ] Docker build verified (if applicable)

## Risk Assessment

Describe potential risks.

## Deployment Notes

Describe required configuration or migration changes.

11. AI Coding Agent Guidelines

AI coding agents must follow the same engineering standards as human contributors.

Repository Inspection

Before modifying code:

1. Read repository instructions.
2. Inspect existing files.
3. Identify the active entry point.
4. Inspect dependencies.
5. Inspect relevant tests.
6. Inspect related workflows.

Implementation

AI agents should:

- Preserve existing architecture.
- Avoid speculative file creation.
- Avoid unnecessary dependency changes.
- Use existing project conventions.
- Implement minimal safe changes.
- Include regression tests.
- Update affected documentation.

Verification

AI agents must distinguish:

- PASS: Command executed successfully.
- FAIL: Command executed and failed.
- NOT RUN: Command was not executed.
- BLOCKED: Execution was prevented by an external condition.

Never report an unexecuted test as passing.

Security

AI agents must never:

- Commit secrets.
- Print credentials.
- Bypass security checks.
- Disable tests to hide failures.
- Modify production permissions without justification.
- Introduce unrestricted tool execution.

12. Database Changes

Database schema modifications must include:

- Alembic migration.
- Migration review.
- Upgrade validation.
- Rollback considerations.
- Relevant database tests.

Never modify production schema manually without an approved migration procedure.

13. Dependency Changes

When adding or upgrading a dependency:

1. Explain the reason.
2. Verify compatibility.
3. Review vulnerability information.
4. Update dependency declarations.
5. Run relevant tests.
6. Update lockfiles where applicable.

14. Documentation Requirements

Documentation changes are required when modifying:

- Public APIs.
- Configuration variables.
- Deployment procedures.
- Architecture.
- Security controls.
- Database migrations.
- Developer workflows.

Keep README.md concise and move detailed technical documentation into "docs/".

15. Review and Merge

A Pull Request can be merged when:

- Required CI checks pass.
- Required approvals are obtained.
- Conflicts are resolved.
- Security requirements are satisfied.
- Documentation is updated.
- Branch protection requirements are met.

Squash merge is recommended for ordinary feature Pull Requests when consistent with repository policy.

16. Contribution Checklist

- [ ] Repository inspected.
- [ ] Architecture preserved.
- [ ] Changes are minimal and focused.
- [ ] Tests added or updated.
- [ ] Lint completed.
- [ ] Type checking completed.
- [ ] Security implications reviewed.
- [ ] Documentation updated.
- [ ] No secrets committed.
- [ ] Pull Request description completed.

---

Maintained by ZyntroAI Engineering

Build reliable software through transparent changes, verifiable tests, and security-first engineering.
