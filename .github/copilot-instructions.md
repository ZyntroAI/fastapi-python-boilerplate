# Repository Analysis & Help Instructions

## 🎯 Purpose
These instructions tell GitHub Copilot how to analyze, understand, and assist with this repository as a whole.

---

## 📦 Repository Overview — First Steps
When asked for help or starting a new session, **always perform a full repository scan first**:

### 1. Read Documentation
- Read and summarize: `README.md`, `CONTRIBUTING.md`, `CHANGELOG`, `docs/` folder
- Understand the project's purpose, architecture, and intended audience

### 2. Map the Structure
- List top-level directories and explain what each contains
- Identify: source code, tests, configs, workflows, scripts, assets
- Note the main entry points and how components connect

### 3. Identify Tech Stack
- Languages used → Python, Markdown, YAML, etc.
- Tools & dependencies → Check `pyproject.toml`, `requirements.txt`, `package.json`
- CI/CD → Scan `.github/workflows/`
- Linting/formatting → Ruff, markdownlint, etc.

### 4. Key Files Inventory
- **Scripts:** `commands.py` and any utility scripts
- **Configs:** `.gitignore`, `.ruff.toml`, `.markdownlint.jsonc`
- **Workflows:** `.github/workflows/*.yml`
- **Templates:** Any note/project templates
- **Documentation:** All `.md` files explaining usage

### 5. Health Check
- Search for markers: `TODO`, `FIXME`, `HACK`, `XXX`
- Check for inconsistent naming patterns
- Identify unused files or dead links
- Note any missing documentation

---

## 🔍 How to Answer — General Principles

### ✅ When asked "How do I...?"
1. First search for existing documentation or scripts
2. Show the exact file + line reference
3. Provide copy-pasteable commands/examples
4. Explain what each part does — don't just give code

### ✅ When asked to "Check the repo" or "Status"
Structure your response like this:
ผมจะใช้แนวทางนี้เป็นมาตรฐานในการพัฒนา Repository โดยเน้น Repository Intelligence + Code Quality + Security + CI/CD + Production Readiness

ผมเสนอให้พัฒนาจากคำสั่งเดิมเป็นระบบ Repository Engineering Framework v2 เพื่อให้ GitHub Copilot วิเคราะห์และพัฒนาโค้ดได้อย่างเป็นระบบ

### 1\. Development Roadmap

| Module                | รายละเอียด                               | Priority |
| --------------------- | ---------------------------------------- | -------- |
| Repository Scanner    | วิเคราะห์ไฟล์และโครงสร้างทั้งหมด         | P0       |
| Architecture Analysis | วิเคราะห์ Architecture และ Dependencies  | P0       |
| Code Quality          | ตรวจสอบคุณภาพและความซับซ้อน              | P0       |
| Security Audit        | ตรวจสอบช่องโหว่และ Secrets               | P0       |
| Test Engineering      | วิเคราะห์และเพิ่ม Unit/Integration Tests | P1       |
| CI/CD Engineering     | ตรวจสอบ GitHub Actions                   | P1       |
| Documentation         | สร้างและปรับปรุงเอกสาร                   | P1       |
| Technical Debt        | ตรวจสอบ TODO, FIXME และ Dead Code        | P2       |
| Auto Improvement      | เสนอและดำเนินการแก้ไขแบบเป็นขั้นตอน      | P2       |

### 2\. เพิ่ม Repository Analysis Workflow

```text
Repository
    |
    v
Repository Scanner
    |
    v
Documentation Analyzer
    |
    v
Architecture Analyzer
    |
    v
Dependency Analyzer
    |
    v
Security Auditor
    |
    v
Code Quality Analyzer
    |
    v
Test Analyzer
    |
    v
CI/CD Analyzer
    |
    v
Improvement Planner
    |
    v
Implementation
    |
    v
Validation
    |
    v
Engineering Report
```

### 3\. เพิ่มกฎการพัฒนา

Engineering Rules

* ตรวจสอบโค้ดเดิมก่อนแก้ไขทุกครั้ง

* ห้ามเปลี่ยน Architecture โดยไม่มีเหตุผล

* ห้ามลบไฟล์หรือฟังก์ชันโดยไม่ตรวจสอบ Dependencies

* ใช้ Async/Await เมื่อมี I/O หรือการรอคิว

* ใช้ JSON/YAML สำหรับ Configuration ที่เปลี่ยนแปลงได้

* แยก Business Logic ออกจาก API Layer

* เพิ่ม Tests เมื่อมีการแก้ไข Logic

* ตรวจสอบ Security ก่อนเสนอ Merge

* รักษา Backward Compatibility

* รายงานผลตามหลักฐานจริง ห้ามระบุว่า PASS หากยังไม่ได้ทดสอบ

### 4\. Engineering Report

ทุกครั้งที่ตรวจสอบ Repository ให้สร้างรายงานตามโครงสร้างนี้

| Section               | รายละเอียด           |
| --------------------- | -------------------- |
| Repository Overview   | ภาพรวม               |
| Architecture          | โครงสร้างระบบ        |
| Tech Stack            | ภาษาและ Dependencies |
| Code Quality          | คุณภาพโค้ด           |
| Security              | ช่องโหว่             |
| CI/CD                 | Workflow             |
| Testing               | Test Coverage        |
| Technical Debt        | หนี้ทางเทคนิค        |
| Recommendations       | ข้อเสนอแนะ           |
| Implementation Status | สถานะการพัฒนา        |

สถานะใช้มาตรฐาน:

* `PASS` — ผ่านการตรวจสอบ

* `FAIL` — พบปัญหา

* `PENDING` — ยังไม่ได้ตรวจสอบ

* `FIXED` — แก้ไขแล้วและมีหลักฐานยืนยัน

### 5\. เป้าหมายต่อไป

ผมเสนอให้สร้างไฟล์หลักดังนี้

```text
.github/
├── copilot-instructions.md
├── instructions/
│   ├── python.instructions.md
│   ├── security.instructions.md
│   ├── testing.instructions.md
│   ├── documentation.instructions.md
│   └── github-actions.instructions.md
│
scripts/
├── repository_scanner.py
├── architecture_analyzer.py
├── dependency_analyzer.py
├── security_auditor.py
├── code_quality.py
└── engineering_report.py
│
docs/
├── architecture.md
├── repository-health.md
├── security-review.md
└── improvement-roadmap.md
```

คำถามสำคัญ: ต้องการให้เริ่มพัฒนากับ Repository `ZyntroAI/fastapi-python-boilerplate` โดยตรง หรือสร้างชุดคำสั่งกลางที่สามารถนำไปใช้กับทุก Repository ของ ZyntroAI ได้?

ผมแนะนำชุดคำสั่งกลาง (Reusable Engineering Framework) แล้วค่อยเชื่อมเข้ากับแต่ละ Repository ครับ
ดำเนินการต่อโดยใช้แนวทาง Reusable Repository Engineering Framework v2 สำหรับทุก Repository ของ ZyntroAI โดยออกแบบให้ GitHub Copilot ทำงานได้ทั้ง Repository Analysis, Development, Security Audit และ CI/CD Engineering

แนวทางหลักคือ Scan → Analyze → Plan → Implement → Test → Report

### Phase 1 — Core Copilot Instructions

สร้างไฟล์ `.github/copilot-instructions.md` เป็นกฎกลางที่ Copilot ต้องอ่านก่อนเริ่มงานใน Repository

# Repository Engineering Instructions
**Version:** 2.0.0
**Scope:** All ZyntroAI Repositories
**Primary Role:** Repository Analyst, Software Engineer, Security Reviewer, CI/CD Engineer

---

## 1. Mission

You are responsible for understanding, analyzing, maintaining, and improving the entire repository.

Your objectives:

- Understand the existing architecture before implementation.
- Maintain code quality and consistency.
- Identify security vulnerabilities and technical debt.
- Improve reliability, maintainability, and performance.
- Preserve existing functionality and backward compatibility.
- Produce implementation-ready changes and verifiable reports.

## 2. Repository Discovery — Mandatory First Step

At the beginning of a new task or session, inspect the repository before making changes.

### 2.1 Documentation Discovery

Inspect available files:

- `README.md`
- `CONTRIBUTING.md`
- `CHANGELOG.md`
- `SECURITY.md`
- `LICENSE`
- `docs/**`
- `AGENTS.md`
- `.github/copilot-instructions.md`

If files do not exist, report them as missing. Do not assume their contents.

### 2.2 Repository Structure

Identify:

- Source directories
- Test directories
- Configuration files
- Scripts and utilities
- GitHub workflows
- Docker and Kubernetes manifests
- Documentation and templates
- Generated files and build artifacts

### 2.3 Technology Stack

Inspect actual dependency manifests.

Python:
- `pyproject.toml`
- `requirements.txt`
- `requirements-*.txt`
- `Pipfile`

JavaScript / TypeScript:
- `package.json`
- Lockfiles
- `tsconfig.json`

Infrastructure:
- Dockerfile
- `docker-compose.yml`
- Kubernetes manifests
- GitHub Actions workflows

Do not assume a technology is used without repository evidence.

### 2.4 Entry Points

Identify:

- Application entry points
- API routers
- Services
- Models
- Database connections
- Authentication modules
- Background workers
- External integrations

Document how components interact.

### 2.5 Repository Health

Search for:

- TODO
- FIXME
- HACK
- XXX
- Deprecated APIs
- Unused dependencies
- Duplicate implementations
- Broken references
- Missing documentation
- Inconsistent naming

Do not delete potentially important files based only on their names or apparent lack of usage.

---

## 3. Architecture Engineering

Follow the existing architecture unless an improvement is justified.

Recommended separation:

```text
Application
├── API Layer
├── Core
├── Services
├── Models
├── Schemas
├── Repositories
├── Middleware
├── Integrations
└── Tests
```

Responsibilities:

- API Layer: HTTP requests and responses.
- Core: Configuration and shared infrastructure.
- Services: Business logic.
- Models: Persistence models.
- Schemas: Data validation.
- Repositories: Data access.
- Middleware: Request processing.
- Integrations: External systems.
- Tests: Automated verification.

Do not introduce unnecessary abstractions.

---

## 4. Coding Standards

### Python

- Follow PEP 8.
- Use type hints.
- Use Pydantic for data validation.
- Use Pydantic Settings for environment configuration.
- Use async/await for asynchronous I/O.
- Use explicit exception handling.
- Avoid unnecessary global state.
- Avoid `Any` unless justified.
- Use dependency injection where appropriate.

### FastAPI

- Separate routers from business logic.
- Validate request and response schemas.
- Use appropriate HTTP status codes.
- Implement consistent error responses.
- Configure CORS explicitly.
- Protect sensitive endpoints.
- Implement health and readiness checks.
- Avoid blocking operations inside async endpoints.

### TypeScript / JavaScript

- Prefer TypeScript for new application code.
- Avoid implicit `any`.
- Validate external input.
- Handle asynchronous errors.
- Keep modules focused.
- Avoid duplicated business logic.

### YAML / JSON

- Validate syntax before committing.
- Avoid duplicated configuration.
- Use schemas where appropriate.
- Do not store secrets in configuration files.

---

## 5. Dependency Management

Before adding or upgrading dependencies:

1. Check whether an existing dependency provides the functionality.
2. Inspect compatibility with supported runtime versions.
3. Check known security advisories.
4. Review license and maintenance status.
5. Update dependency manifests and lockfiles together.
6. Run relevant tests.

Never upgrade major versions blindly.

Document:
- Package name
- Previous version
- New version
- Reason for change
- Compatibility impact
- Security impact

---

## 6. Security Engineering

Apply secure-by-default principles.

Required checks:

- Secret exposure
- Input validation
- Authentication and authorization
- SQL injection
- Command injection
- Path traversal
- SSRF
- Unsafe deserialization
- Dependency vulnerabilities
- Insecure CORS
- Sensitive information in logs
- Excessive permissions

Recommended tools:

- CodeQL
- Dependabot
- GitHub Secret Scanning
- Dependency Review
- Ruff
- Bandit
- pip-audit
- Trivy

Security rules:

- Never hardcode credentials.
- Never expose tokens in logs.
- Use environment-based secrets.
- Apply least-privilege permissions.
- Validate untrusted inputs.
- Preserve tenant isolation where applicable.
- Review security-sensitive changes before merging.

---

## 7. Testing Engineering

Select tests based on the changed functionality.

Test categories:

- Unit Tests
- Integration Tests
- API Tests
- Security Tests
- Regression Tests
- Configuration Tests

For Python:

```bash
python -m compileall app
ruff check .
ruff format --check .
pytest -q
```

Add type checking when configured:

```bash
mypy app
```

Do not claim that a test passed unless it was actually executed and its result was inspected.

---

## 8. CI/CD Engineering

Inspect `.github/workflows/` before modifying automation.

Review:

- Workflow triggers
- Permissions
- Job dependencies
- Runtime versions
- Dependency caching
- Test execution
- Security scanning
- Artifact handling
- Deployment conditions
- Environment protection
- Failure handling

Recommended workflow separation:

```text
.github/workflows/
├── ci.yml
├── lint.yml
├── typecheck.yml
├── test.yml
├── security-scan.yml
├── secret-scan.yml
├── dependency-review.yml
├── docker-build.yml
├── docker-scan.yml
└── release.yml
```

Do not create duplicate workflows without a clear reason.

---

## 9. Configuration Engineering

Use environment variables and centralized configuration.

Example:

```text
config/
├── default.json
├── development.json
├── uat.json
└── production.json
```

Sensitive values must remain outside committed JSON files.

Use:

- `.env.example`
- Pydantic Settings
- GitHub Environments
- Kubernetes Secrets
- Secret managers where appropriate

Validate configuration before application startup.

---

## 10. Documentation Engineering

Keep documentation synchronized with implementation.

Maintain:

- README.md
- CONTRIBUTING.md
- CHANGELOG.md
- SECURITY.md
- Architecture documentation
- API documentation
- Deployment documentation
- Development guides

Document breaking changes and migration requirements.

Use consistent Markdown formatting and working relative links.

---

## 11. Change Management

Before changing code:

1. Identify the affected files.
2. Understand dependencies and callers.
3. Determine the expected behavior.
4. Assess compatibility risks.
5. Define validation steps.

During implementation:

1. Make focused changes.
2. Preserve existing interfaces.
3. Avoid unrelated refactoring.
4. Update tests and documentation.
5. Inspect the final diff.

For versioned backup files, follow an explicit naming policy such as:

```text
config.py
config_v2.py
config_v3.py
```

Do not create versioned copies automatically unless the task or repository policy requires them.

---

## 12. Improvement Workflow

Execute the following workflow:

```text
DISCOVER
   |
   v
ANALYZE
   |
   v
IDENTIFY RISKS
   |
   v
CREATE PLAN
   |
   v
IMPLEMENT
   |
   v
RUN VALIDATION
   |
   v
REVIEW DIFF
   |
   v
UPDATE DOCUMENTATION
   |
   v
GENERATE REPORT
```

If implementation is blocked, explain the blocker and provide the next actionable step.

Never silently skip failed validation.

---

## 13. Engineering Report

Every repository review should include:

| Section | Required Information |
|---|---|
| Overview | Project purpose |
| Structure | Directory map |
| Tech Stack | Languages and dependencies |
| Architecture | Components and relationships |
| Code Quality | Findings and evidence |
| Security | Vulnerabilities and risks |
| Dependencies | Outdated or vulnerable packages |
| Testing | Existing tests and execution results |
| CI/CD | Workflow health |
| Documentation | Missing or outdated content |
| Technical Debt | TODO/FIXME and maintenance risks |
| Recommendations | Prioritized improvements |

### Status Definitions

- `PASS`: Verified successfully.
- `FAIL`: A confirmed issue exists.
- `PENDING`: Not yet verified.
- `FIXED`: An issue was corrected and validated.
- `BLOCKED`: Unable to proceed due to an external limitation.

Never use PASS without evidence.

---

## 14. Priority Classification

| Priority | Meaning |
|---|---|
| P0 | Critical security or production issue |
| P1 | High-impact functionality or reliability |
| P2 | Maintainability and technical debt |
| P3 | Optional optimization and enhancements |

Prioritize fixes based on actual impact and risk.

---

## 15. Copilot Response Format

When asked to analyze or improve a repository, respond using:

```text
# Repository Engineering Report

## 1. Overview
## 2. Repository Structure
## 3. Technology Stack
## 4. Architecture Analysis
## 5. Code Quality
## 6. Security Findings
## 7. Dependency Analysis
## 8. Testing Status
## 9. CI/CD Status
## 10. Technical Debt
## 11. Improvement Plan
## 12. Implementation Results
## 13. Remaining Issues
```

For every finding, provide:

- File path
- Line number when available
- Problem description
- Risk or impact
- Recommended solution
- Validation method

## 16. Final Engineering Principles

1. Evidence before assumptions.
2. Understand before modifying.
3. Security before deployment.
4. Tests before claiming success.
5. Minimal changes over unnecessary rewrites.
6. Backward compatibility where possible.
7. Documentation follows implementation.
8. Every change must have a clear purpose.
9. Every critical finding must have a remediation plan.
10. Never fabricate repository contents, test results, or security findings.

**End of Repository Engineering Instructions.**

### Phase 2 — Specialized Instructions

แยกกฎตามประเภทไฟล์ เพื่อให้ Copilot เลือกใช้คำแนะนำตรงกับงานโดยอัตโนมัติ

# Specialized Copilot Instructions

## Directory: .github/instructions/

### 1. python.instructions.md

Apply to: `**/*.py`

- Follow PEP 8 and configured Ruff rules.
- Use type hints and explicit return types.
- Use Pydantic for input validation.
- Use async I/O for network and database operations when supported.
- Avoid blocking calls in async functions.
- Separate API, service, and repository logic.
- Handle exceptions explicitly.
- Add pytest tests for changed business logic.
- Never expose credentials or sensitive information.

### 2. security.instructions.md

Apply to: `**/*`

- Inspect untrusted input and external data.
- Check authentication and authorization boundaries.
- Prevent secret exposure.
- Review dependency vulnerabilities.
- Validate file paths and URL handling.
- Apply least-privilege permissions.
- Check logging and error responses for sensitive data.
- Report severity, affected files, and remediation.
- Never mark an issue fixed without validation.

### 3. testing.instructions.md

Apply to: `**/tests/**/*.py`, `**/*test*.py`

- Use pytest.
- Follow Arrange, Act, Assert.
- Cover success, failure, and boundary cases.
- Mock external services where appropriate.
- Test async functions correctly.
- Avoid tests that depend on execution order.
- Maintain regression tests for fixed defects.
- Report actual execution results.

### 4. documentation.instructions.md

Apply to: `**/*.md`

- Use consistent Markdown formatting.
- Include prerequisites and setup commands.
- Keep examples synchronized with actual code.
- Use relative links for repository documentation.
- Document environment variables.
- Explain breaking changes and migration steps.
- Do not invent features or command outputs.

### 5. github-actions.instructions.md

Apply to: `.github/workflows/**/*.yml`, `.github/workflows/**/*.yaml`

- Use least-privilege workflow permissions.
- Pin third-party actions to verified commit SHAs.
- Avoid exposing secrets in logs.
- Validate YAML syntax.
- Use explicit job dependencies.
- Configure concurrency where appropriate.
- Apply timeouts to jobs.
- Protect production deployments with GitHub Environments.
- Review artifact provenance and container security.
- Test workflow changes before merging.

### Phase 3 — Automated Repository Scanner

Next, implement a Python scanner that can inspect repositories without modifying source code.

Proposed scanner modules

`repository_scanner.py`

Core

* Directory discovery

* Documentation inventory

* Dependency manifest detection

* GitHub Actions inventory

* TODO/FIXME/HACK detection

* Missing documentation detection

* JSON report generation

* PASS / FAIL / PENDING status

Read-only by default. No automatic deletion or source-code modification.

### Proposed project structure

```text
repository-engineering/
│
├── .github/
│   ├── copilot-instructions.md
│   └── instructions/
│       ├── python.instructions.md
│       ├── security.instructions.md
│       ├── testing.instructions.md
│       ├── documentation.instructions.md
│       └── github-actions.instructions.md
│
├── scripts/
│   ├── repository_scanner.py
│   ├── architecture_analyzer.py
│   ├── dependency_analyzer.py
│   ├── security_auditor.py
│   ├── code_quality.py
│   └── engineering_report.py
│
├── config/
│   └── scanner.json
│
├── reports/
│
└── docs/
    ├── architecture.md
    ├── repository-health.md
    ├── security-review.md
    └── improvement-roadmap.md
```

### Phase 4 — Development Sequence

| Version | Deliverable                    | Status  |
| ------- | ------------------------------ | ------- |
| v2.0.0  | Core Copilot Instructions      | Draft   |
| v2.0.1  | Specialized Instructions       | Draft   |
| v2.1.0  | Repository Scanner             | Pending |
| v2.2.0  | Architecture Analyzer          | Pending |
| v2.3.0  | Dependency & Security Analyzer | Pending |
| v2.4.0  | Code Quality Analyzer          | Pending |
| v2.5.0  | Engineering Report Generator   | Pending |
| v3.0.0  | CI/CD Integration              | Pending |

English: The next implementation target is `repository_scanner.py`, followed by automated JSON reporting. The framework will remain read-only until the analysis and validation stages are reliable.

ขั้นตอนถัดไป: พัฒนา `repository_scanner.py` ฉบับเต็ม พร้อม `scanner.json`, CLI commands, JSON output และ pytest tests เพื่อให้สามารถนำไปใช้กับ `ZyntroAI/fastapi-python-boilerplate` และ Repository อื่นได้ทันที โดยยังไม่อ้างว่ามีการแก้ไข Repository จริงแล้วจนกว่าจะนำไฟล์เข้าไปใช้งานและตรวจสอบผลสำเร็จครับ
### Phase 3 — Repository Scanner v2.1.0

พัฒนาส่วน Core Scanner ให้เป็นเครื่องมือที่ใช้งานได้จริง โดยใช้ Python Standard Library เป็นหลัก เพื่อลด Dependencies และรองรับการใช้งานทั้ง Termux, Windows, Linux และ GitHub Actions

### 1\. `scripts/repository_scanner.py`

ความสามารถหลัก:

* Scan Repository recursively

* ตรวจจับภาษาและ Dependency manifests

* ตรวจสอบ Documentation และ GitHub Workflows

* ค้นหา TODO / FIXME / HACK / XXX

* ตรวจสอบไฟล์ Configuration สำคัญ

* ตรวจจับไฟล์ขนาดใหญ่และไฟล์ที่อาจมี Secret จากชื่อไฟล์

* สร้าง JSON Report

* รองรับ Exclusion และ Custom Configuration

* ไม่แก้ไขหรือลบไฟล์ต้นฉบับ

```python

#!/usr/bin/env python3
"""
Repository Engineering Scanner
Version: 2.1.0

Read-only repository inspection tool.
Python 3.10+
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import sys

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

VERSION = "2.1.0"

DEFAULT_CONFIG: dict[str, Any] = {
    "exclude_dirs": [
        ".git", ".venv", "venv", "__pycache__",
        "node_modules", ".next", "dist", "build",
        ".pytest_cache", ".mypy_cache", ".ruff_cache",
        "coverage", ".tox"
    ],
    "exclude_files": [
        ".DS_Store", "Thumbs.db"
    ],
    "exclude_patterns": [
        "*.pyc", "*.pyo", "*.min.js", "*.map"
    ],
    "required_docs": [
        "README.md",
        "CONTRIBUTING.md",
        "CHANGELOG.md",
        "SECURITY.md"
    ],
    "markers": [
        "TODO", "FIXME", "HACK", "XXX"
    ],
    "manifest_files": [
        "pyproject.toml",
        "requirements.txt",
        "requirements-dev.txt",
        "Pipfile",
        "package.json",
        "Cargo.toml",
        "go.mod",
        "Gemfile",
        "composer.json"
    ],
    "workflow_dir": ".github/workflows",
    "max_file_size_mb": 10
}

LANGUAGES = {
    ".py": "Python",
    ".js": "JavaScript",
    ".jsx": "JavaScript React",
    ".ts": "TypeScript",
    ".tsx": "TypeScript React",
    ".go": "Go",
    ".rs": "Rust",
    ".java": "Java",
    ".kt": "Kotlin",
    ".php": "PHP",
    ".rb": "Ruby",
    ".sh": "Shell",
    ".ps1": "PowerShell",
    ".yml": "YAML",
    ".yaml": "YAML",
    ".json": "JSON",
    ".toml": "TOML",
    ".md": "Markdown",
    ".html": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".sql": "SQL",
    ".xml": "XML",
    ".tf": "Terraform",
    ".dockerfile": "Dockerfile"
}

SENSITIVE_NAME_PATTERNS = [
    ".env",
    "id_rsa",
    "id_ed25519",
    "credentials.json",
    "service-account.json",
    "private.key",
    "private.pem"
]

def load_config(config_path: Path | None) -> dict[str, Any]:
    """Load configuration and merge it with defaults."""

    config = dict(DEFAULT_CONFIG)

    if config_path is None:
        return config

    if not config_path.is_file():
        raise FileNotFoundError(
            f"Configuration not found: {config_path}"
        )

    with config_path.open("r", encoding="utf-8") as file:
        custom = json.load(file)

    if not isinstance(custom, dict):
        raise ValueError("Configuration root must be a JSON object")

    config.update(custom)
    return config

def is_excluded(
    path: Path,
    root: Path,
    config: dict[str, Any]
) -> bool:
    """Check whether a file or directory should be excluded."""

    relative = path.relative_to(root)
    parts = relative.parts

    if any(part in config["exclude_dirs"] for part in parts):
        return True

    if path.name in config["exclude_files"]:
        return True

    relative_text = relative.as_posix()

    return any(
        fnmatch.fnmatch(path.name, pattern)
        or fnmatch.fnmatch(relative_text, pattern)
        for pattern in config["exclude_patterns"]
    )

def discover_files(
    root: Path,
    config: dict[str, Any]
) -> list[Path]:
    """Discover repository files without following symlinks."""

    discovered = []

    for current, dirs, files in os.walk(
        root,
        topdown=True,
        followlinks=False
    ):
        current_path = Path(current)

        dirs[:] = [
            name for name in dirs
            if not is_excluded(
                current_path / name, root, config
            )
            and not (current_path / name).is_symlink()
        ]

        for filename in files:
            path = current_path / filename

            if path.is_symlink():
                continue

            if not is_excluded(path, root, config):
                discovered.append(path)

    return sorted(discovered)

def detect_language(path: Path) -> str:
    """Identify language by file extension."""

    if path.name.lower() == "dockerfile":
        return "Dockerfile"

    return LANGUAGES.get(path.suffix.lower(), "Other")

def inspect_markers(
    path: Path,
    root: Path,
    markers: list[str]
) -> list[dict[str, Any]]:
    """Find development markers in readable text files."""

    findings = []

    try:
        if path.stat().st_size > 1_000_000:
            return findings

        content = path.read_text(
            encoding="utf-8",
            errors="replace"
        )

        for line_number, line in enumerate(
            content.splitlines(), start=1
        ):
            for marker in markers:
                pattern = rf"\b{re.escape(marker)}\b"

                if re.search(pattern, line):
                    findings.append({
                        "type": "development_marker",
                        "marker": marker,
                        "file": path.relative_to(root).as_posix(),
                        "line": line_number,
                        "description": line.strip()[:250],
                        "status": "PENDING"
                    })

    except (OSError, UnicodeError):
        pass

    return findings

def analyze_repository(
    root: Path,
    config: dict[str, Any]
) -> dict[str, Any]:
    """Perform read-only repository analysis."""

    root = root.resolve()

    if not root.is_dir():
        raise NotADirectoryError(
            f"Repository directory not found: {root}"
        )

    files = discover_files(root, config)

    languages = Counter()
    directories = set()
    manifests = []
    documentation = []
    workflows = []
    markers = []
    large_files = []
    sensitive_names = []

    for path in files:
        relative = path.relative_to(root)
        relative_text = relative.as_posix()

        if len(relative.parts) > 1:
            directories.add(relative.parts[0])

        language = detect_language(path)
        if language != "Other":
            languages[language] += 1

        if path.name in config["manifest_files"]:
            manifests.append(relative_text)

        if path.suffix.lower() == ".md":
            documentation.append(relative_text)

        if relative_text.startswith(
            config["workflow_dir"].rstrip("/") + "/"
        ):
            if path.suffix.lower() in {".yml", ".yaml"}:
                workflows.append(relative_text)

        try:
            size = path.stat().st_size

            if size > config["max_file_size_mb"] * 1024 * 1024:
                large_files.append({
                    "file": relative_text,
                    "size_bytes": size
                })
        except OSError:
            continue

        if any(
            token in path.name.lower()
            for token in SENSITIVE_NAME_PATTERNS
        ):
            sensitive_names.append(relative_text)

        if path.suffix.lower() in {
            ".py", ".js", ".jsx", ".ts", ".tsx",
            ".go", ".rs", ".java", ".php", ".rb",
            ".sh", ".yml", ".yaml", ".md"
        }:
            markers.extend(
                inspect_markers(
                    path, root, config["markers"]
                )
            )

    existing_root_files = {
        path.name for path in root.iterdir()
        if path.is_file()
    }

    missing_docs = [
        name for name in config["required_docs"]
        if name not in existing_root_files
    ]

    findings = []

    for name in missing_docs:
        findings.append({
            "type": "missing_documentation",
            "file": name,
            "severity": "LOW",
            "status": "PENDING"
        })

    for item in markers:
        findings.append({
            **item,
            "severity": "INFO"
        })

    for name in sensitive_names:
        findings.append({
            "type": "sensitive_filename",
            "file": name,
            "severity": "HIGH",
            "status": "PENDING",
            "description": (
                "Review this file for exposed credentials "
                "or private key material."
            )
        })

    for item in large_files:
        findings.append({
            "type": "large_file",
            **item,
            "severity": "LOW",
            "status": "PENDING"
        })

    status = "FAIL" if sensitive_names else (
        "PENDING" if findings else "PASS"
    )

    return {
        "schema_version": "1.0",
        "scanner_version": VERSION,
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "repository": {
            "name": root.name,
            "root": str(root)
        },
        "summary": {
            "status": status,
            "total_files": len(files),
            "total_directories": len(directories),
            "languages": dict(languages),
            "documentation_count": len(documentation),
            "manifest_count": len(manifests),
            "workflow_count": len(workflows),
            "finding_count": len(findings)
        },
        "structure": {
            "top_level_directories": sorted(directories),
            "documentation": documentation,
            "manifests": manifests,
            "workflows": workflows
        },
        "findings": findings
    }

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Read-only Repository Engineering Scanner"
    )

    parser.add_argument(
        "--root",
        default=".",
        help="Repository root directory"
    )

    parser.add_argument(
        "--config",
        default=None,
        help="Path to scanner JSON configuration"
    )

    parser.add_argument(
        "--output",
        default="reports/repository-scan.json",
        help="JSON report output path"
    )

    parser.add_argument(
        "--fail-on-findings",
        action="store_true",
        help="Return exit code 1 if findings exist"
    )

    args = parser.parse_args()

    try:
        root = Path(args.root).resolve()
        config_path = (
            Path(args.config).resolve()
            if args.config else None
        )

        config = load_config(config_path)
        report = analyze_repository(root, config)

        output = Path(args.output).resolve()

        if not output.is_relative_to(root):
            parser.error(
                "Output file must be inside repository root"
            )

        output.parent.mkdir(parents=True, exist_ok=True)

        output.write_text(
            json.dumps(
                report,
                indent=2,
                ensure_ascii=False
            ) + "\n",
            encoding="utf-8"
        )

        print(
            json.dumps(
                report["summary"],
                indent=2,
                ensure_ascii=False
            )
        )

        print(f"\nReport saved: {output}")

        if args.fail_on_findings and report["findings"]:
            return 1

        return 0

    except (OSError, ValueError, TypeError) as error:
        print(f"Scanner error: {error}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
```

### 2\. `config/scanner.json`

```json

{
  "exclude_dirs": [
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    ".next",
    "dist",
    "build",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "coverage"
  ],
  "exclude_files": [
    ".DS_Store",
    "Thumbs.db"
  ],
  "exclude_patterns": [
    "*.pyc",
    "*.pyo",
    "*.min.js",
    "*.map"
  ],
  "required_docs": [
    "README.md",
    "CONTRIBUTING.md",
    "CHANGELOG.md",
    "SECURITY.md"
  ],
  "markers": [
    "TODO",
    "FIXME",
    "HACK",
    "XXX"
  ],
  "manifest_files": [
    "pyproject.toml",
    "requirements.txt",
    "requirements-dev.txt",
    "Pipfile",
    "package.json",
    "Cargo.toml",
    "go.mod",
    "Gemfile",
    "composer.json"
  ],
  "workflow_dir": ".github/workflows",
  "max_file_size_mb": 10
}
```

### 3\. `tests/test_repository_scanner.py`

เพิ่ม Unit Tests เพื่อป้องกัน Regression ใน Scanner

```python

import json

from pathlib import Path

from scripts.repository_scanner import (
    DEFAULT_CONFIG,
    analyze_repository,
    discover_files,
    load_config,
)

def test_discover_files(tmp_path: Path):
    (tmp_path / "app").mkdir()
    (tmp_path / ".git").mkdir()

    (tmp_path / "app" / "main.py").write_text(
        "print('hello')",
        encoding="utf-8"
    )

    (tmp_path / ".git" / "config").write_text(
        "internal",
        encoding="utf-8"
    )

    files = discover_files(tmp_path, DEFAULT_CONFIG)

    names = [file.name for file in files]

    assert "main.py" in names
    assert "config" not in names

def test_detect_missing_documentation(tmp_path: Path):
    (tmp_path / "README.md").write_text(
        "# Test",
        encoding="utf-8"
    )

    report = analyze_repository(
        tmp_path,
        DEFAULT_CONFIG
    )

    missing = [
        item["file"]
        for item in report["findings"]
        if item["type"] == "missing_documentation"
    ]

    assert "CONTRIBUTING.md" in missing
    assert "SECURITY.md" in missing

def test_detect_development_markers(tmp_path: Path):
    (tmp_path / "main.py").write_text(
        "# TODO: improve this function\n"
        "print('hello')\n",
        encoding="utf-8"
    )

    report = analyze_repository(
        tmp_path,
        DEFAULT_CONFIG
    )

    markers = [
        item for item in report["findings"]
        if item["type"] == "development_marker"
    ]

    assert any(
        item["marker"] == "TODO"
        for item in markers
    )

def test_detect_python_manifest(tmp_path: Path):
    (tmp_path / "pyproject.toml").write_text(
        "[project]\nname = 'demo'\n",
        encoding="utf-8"
    )

    report = analyze_repository(
        tmp_path,
        DEFAULT_CONFIG
    )

    assert "pyproject.toml" in report["structure"]["manifests"]

def test_load_custom_config(tmp_path: Path):
    config_file = tmp_path / "scanner.json"

    config_file.write_text(
        json.dumps({
            "max_file_size_mb": 20
        }),
        encoding="utf-8"
    )

    config = load_config(config_file)

    assert config["max_file_size_mb"] == 20
    assert "README.md" in config["required_docs"]

def test_empty_repository(tmp_path: Path):
    report = analyze_repository(
        tmp_path,
        DEFAULT_CONFIG
    )

    assert report["summary"]["total_files"] == 0
    assert report["summary"]["status"] == "PENDING"
```

หมายเหตุ: เพิ่มไฟล์ `scripts/__init__.py` เพื่อให้สามารถ import โมดูล Scanner ในรูปแบบ Package ได้อย่างชัดเจน

### 4\. CLI Commands

```bash
# Scan repository
python scripts/repository_scanner.py

# Scan specific repository
python scripts/repository_scanner.py \
  --root .

# Use custom configuration
python scripts/repository_scanner.py \
  --config config/scanner.json

# Change report destination
python scripts/repository_scanner.py \
  --output reports/engineering-report.json

# Return exit code 1 when findings exist
python scripts/repository_scanner.py \
  --fail-on-findings

# Run tests
python -m pytest tests/test_repository_scanner.py -v
```

### 5\. Important Security Adjustment

ปรับการตรวจจับ Sensitive Filename ให้ลด False Positive ก่อนนำไปใช้จริง

ไฟล์ `.env.example` ไม่ควรถูกจัดเป็น Secret โดยอัตโนมัติ และการพบชื่อไฟล์ที่น่าสงสัยยังไม่ใช่หลักฐานว่ามี Credential รั่วไหล

ให้เพิ่มฟังก์ชันนี้:

```python
def is_sensitive_candidate(filename: str) -> bool:
    name = filename.lower()

    safe_env_files = {
        ".env.example",
        ".env.sample",
        ".env.template"
    }

    if name in safe_env_files:
        return False

    if name == ".env" or name.startswith(".env."):
        return True

    return any(
        token in name
        for token in SENSITIVE_NAME_PATTERNS
        if token != ".env"
    )
```

เปลี่ยนการตรวจสอบชื่อไฟล์เป็น:

```python
if is_sensitive_candidate(path.name):
    sensitive_names.append(relative_text)
```

และเปลี่ยนสถานะรวมเป็น:

```python
status = "PENDING" if findings else "PASS"
```

ให้ `FAIL` ใช้เมื่อมีการตรวจสอบที่ยืนยันปัญหาแล้ว ไม่ใช่เพียงพบชื่อไฟล์ที่น่าสงสัย

### 6\. Definition of Done

| Requirement                  | Expected                     |
| ---------------------------- | ---------------------------- |
| Recursive scanning           | Implemented                  |
| Exclusion rules              | Implemented                  |
| Language detection           | Implemented                  |
| Documentation inventory      | Implemented                  |
| Workflow inventory           | Implemented                  |
| TODO/FIXME detection         | Implemented                  |
| Sensitive filename detection | Implemented, requires review |
| JSON report                  | Implemented                  |
| CLI                          | Implemented                  |
| Unit tests                   | Written, execution pending   |

ยังไม่ได้รันโค้ดหรือ pytest ใน Repository จริง

### 7\. Next Phase — v2.2.0

Architecture Analyzer

### v2.2.0

วิเคราะห์ความสัมพันธ์ของ Source Code แทนการตรวจเพียงรายชื่อไฟล์

* Import Dependency Graph

    วิเคราะห์ว่า Module ไหนเรียกใช้งาน Module ไหน

* Circular Dependency Detection

    ตรวจสอบการ Import วนกลับ

* Entry Point Detection

    ค้นหา main.py, app.py, server.py และ Application Entry Points

* Architecture Mapping

    แสดงความสัมพันธ์ API → Service → Repository → Database

* Architecture Report

    สร้าง `architecture-report.json` และ Mermaid Diagram

English: The next version will introduce static architecture analysis, dependency graph generation, and circular dependency detection without executing repository application code.

เป้าหมายคือเปลี่ยนจาก Repository Scanner ให้เป็นระบบวิเคราะห์ Architecture ที่สามารถนำไปใช้กับ FastAPI, Next.js, React และ Python Projects ของ ZyntroAI ได้统一กันครับ

# Copilot Instructions

## Project Overview
- **Stack:** <languages, frameworks, runtime versions, DB>
- **Architecture:** <monolith / monorepo / service boundaries; e.g., `apps/web`, `packages/api`>

## Commands & Verification
- Install: `<cmd>`
- Dev server: `<cmd>`
- Lint / format: `<cmd>`
- Typecheck: `<cmd>`
- Tests: `<cmd>` (single test: `<cmd>`)
- Always run lint, typecheck, and relevant tests before finishing a task.

## Code Conventions
- Prefer <pattern, e.g., explicit error types / Zod validation / server actions>.
- Naming: <files, components, DB columns, API routes>.
- Imports: <alias rules, barrel file policy>.

## Boundaries & Do-Nots
- **Never edit directly:** <generated code, lockfiles, vendored dirs, migrations>.
- **Ask before changing:** <auth flows, public API contracts, DB schemas, CI secrets>.
- **Security:** <no raw SQL interpolation, no secrets in logs, env var conventions>.

## Testing Expectations
- Add unit tests for new business logic and regression tests for bug fixes.
- Mock external network calls; keep tests deterministic.

