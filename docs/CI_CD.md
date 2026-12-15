# CI/CD Documentation

This document describes the continuous integration, security scanning, pull request automation, and auto-merge setup for **`ZyntroAI/fastapi-python-boilerplate`**.

## Pipeline Architecture

Every pull request targeting `main` runs automated checks across quality, testing, container builds, and security:

1. **Auto Label (`.github/workflows/auto-label.yml` + `.github/labeler.yml`)**: Applies labels (`backend`, `tests`, `docker`, `github-actions`, `documentation`, `security`, `automerge`) based on changed file globs.
2. **Ruff (`.github/workflows/pr-automation.yml`)**: Runs `ruff check .` and `ruff format --check .`.
3. **Pytest (`.github/workflows/pr-automation.yml`)**: Runs the test suite (`pytest -v`).
4. **Coverage (`.github/workflows/pr-automation.yml`)**: Runs `pytest --cov=. --cov-report=term-missing`.
5. **Docker Build (`.github/workflows/pr-automation.yml`)**: Builds the container image when a `Dockerfile` is present.
6. **Bandit (`.github/workflows/pr-automation.yml`)**: Scans Python code for common security issues (`bandit -r . -x .venv,venv,tests`).
7. **Trivy (`.github/workflows/pr-automation.yml`)**: Scans the filesystem/dependencies for `CRITICAL` and `HIGH` vulnerabilities.
8. **CodeQL (`.github/workflows/codeql.yml`)**: Runs static semantic vulnerability analysis on Python code.
9. **Summary Comment (`.github/workflows/pr-automation.yml`)**: Posts or updates a single PR summary comment (`<!-- pr-automation-summary -->`) with check results.
10. **Auto Merge (`.github/workflows/auto-merge.yml`)**: Automatically merges the PR (squash merge) once required checks pass, required reviews are approved, there are no conflicts, and the `automerge` label is present.

## Workflow Flow

```text
Developer
   │
   ▼
Create PR -> Auto Label
   │
   ├──► Ruff
   ├──► Pytest
   ├──► Coverage
   ├──► Docker Build
   ├──► Bandit
   ├──► Trivy
   └──► CodeQL
   │
   ▼
PR Summary Comment
   │
   ▼
Reviewer Approval + `automerge` label
   │
   ▼
Auto Merge (when no conflicts & checks pass)
