### Repository Engineering Framework — Code Inventory v2.1.0

รายการไฟล์ทั้งหมดที่ต้องเพิ่ม อัปเดต และตรวจสอบ เพื่อพัฒนา Reusable Repository Engineering Framework สำหรับ ZyntroAI

### 1\. ไฟล์ที่ต้องเพิ่ม (NEW)

ไฟล์ที่ยังไม่มีในโครงสร้างเดิม

### A. Core Scanner

| File                             | หน้าที่                  | Priority |
| -------------------------------- | ------------------------ | -------- |
| scripts/__init__.py              | Python Package           | P1       |
| scripts/repository_scanner.py    | สแกน Repository          | P0       |
| scripts/architecture_analyzer.py | วิเคราะห์ Architecture   | P1       |
| scripts/dependency_analyzer.py   | วิเคราะห์ Dependencies   | P0       |
| scripts/security_auditor.py      | Security Audit           | P0       |
| scripts/code_quality.py          | วิเคราะห์ Code Quality   | P1       |
| scripts/engineering_report.py    | สร้าง Engineering Report | P1       |

### B. Configuration

| File                     | หน้าที่               | Priority |
| ------------------------ | --------------------- | -------- |
| config/scanner.json      | Scanner Configuration | P0       |
| config/quality.json      | Quality Rules         | P1       |
| config/security.json     | Security Rules        | P0       |
| config/architecture.json | Architecture Rules    | P1       |
| config/report.json       | Report Configuration  | P2       |

### C. Tests

| File                                | หน้าที่            | Priority |
| ----------------------------------- | ------------------ | -------- |
| tests/__init__.py                   | Test Package       | P2       |
| tests/test_repository_scanner.py    | Scanner Tests      | P0       |
| tests/test_architecture_analyzer.py | Architecture Tests | P1       |
| tests/test_dependency_analyzer.py   | Dependency Tests   | P1       |
| tests/test_security_auditor.py      | Security Tests     | P0       |
| tests/test_code_quality.py          | Quality Tests      | P1       |
| tests/test_engineering_report.py    | Report Tests       | P1       |

### D. GitHub Copilot Instructions

| File                                                | หน้าที่       |
| --------------------------------------------------- | ------------- |
| .github/copilot-instructions.md                     | กฎกลาง        |
| .github/instructions/python.instructions.md         | Python        |
| .github/instructions/security.instructions.md       | Security      |
| .github/instructions/testing.instructions.md        | Testing       |
| .github/instructions/documentation.instructions.md  | Documentation |
| .github/instructions/github-actions.instructions.md | CI/CD         |

### E. Documentation

| File                        | หน้าที่             |
| --------------------------- | ------------------- |
| docs/architecture.md        | Architecture Guide  |
| docs/repository-health.md   | Health Report       |
| docs/security-review.md     | Security Review     |
| docs/improvement-roadmap.md | Development Roadmap |
| docs/scanner-usage.md       | วิธีใช้งาน Scanner  |
| docs/report-schema.md       | JSON Report Schema  |

### 2\. ไฟล์ที่ต้องอัปเดต (UPDATE)

ไฟล์เดิมที่ควรปรับปรุงเมื่อมีอยู่ใน Repository

| File                                | รายละเอียดที่ต้องปรับ                |
| ----------------------------------- | ------------------------------------ |
| README.md                           | เพิ่ม Framework Overview และ CLI     |
| CONTRIBUTING.md                     | เพิ่ม Development Standards          |
| CHANGELOG.md                        | บันทึก v2.1.0                        |
| SECURITY.md                         | เพิ่ม Security Audit Process         |
| pyproject.toml                      | เพิ่ม Ruff, pytest และ Type Checking |
| requirements.txt                    | ตรวจสอบ Dependencies                 |
| .gitignore                          | Exclude Reports และ Cache ตามนโยบาย  |
| .github/workflows/ci.yml            | เพิ่ม Scanner และ Tests              |
| .github/workflows/lint.yml          | เพิ่ม Code Quality Checks            |
| .github/workflows/security-scan.yml | เพิ่ม Security Audit                 |
| .github/workflows/test.yml          | เพิ่ม Scanner Tests                  |

### 3\. โครงสร้าง Repository เป้าหมาย

```text
repository-engineering/
│
├── .github/
│   ├── copilot-instructions.md
│   ├── instructions/
│   │   ├── python.instructions.md
│   │   ├── security.instructions.md
│   │   ├── testing.instructions.md
│   │   ├── documentation.instructions.md
│   │   └── github-actions.instructions.md
│   │
│   └── workflows/
│       ├── ci.yml
│       ├── lint.yml
│       ├── test.yml
│       └── security-scan.yml
│
├── config/
│   ├── scanner.json
│   ├── quality.json
│   ├── security.json
│   ├── architecture.json
│   └── report.json
│
├── scripts/
│   ├── __init__.py
│   ├── repository_scanner.py
│   ├── architecture_analyzer.py
│   ├── dependency_analyzer.py
│   ├── security_auditor.py
│   ├── code_quality.py
│   └── engineering_report.py
│
├── tests/
│   ├── __init__.py
│   ├── test_repository_scanner.py
│   ├── test_architecture_analyzer.py
│   ├── test_dependency_analyzer.py
│   ├── test_security_auditor.py
│   ├── test_code_quality.py
│   └── test_engineering_report.py
│
├── docs/
│   ├── architecture.md
│   ├── repository-health.md
│   ├── security-review.md
│   ├── improvement-roadmap.md
│   ├── scanner-usage.md
│   └── report-schema.md
│
├── reports/
│
├── pyproject.toml
├── requirements.txt
├── .gitignore
├── README.md
├── CONTRIBUTING.md
├── CHANGELOG.md
└── SECURITY.md
```

### 4\. Implementation Priority

P0 — Core & Security

Critical

* `repository_scanner.py`

* `scanner.json`

* `security_auditor.py`

* `security.json`

* `test_repository_scanner.py`

* `test_security_auditor.py`

* CI Security Integration

P1 — Engineering Analysis

* `architecture_analyzer.py`

* `dependency_analyzer.py`

* `code_quality.py`

* Specialized Copilot Instructions

* Architecture and Quality Tests

P2 — Reporting & Automation

* `engineering_report.py`

* Report Schema

* Mermaid Architecture Diagram

* Automated Documentation

* Release Integration

### 5\. คำสั่งสำหรับ GitHub Copilot

สามารถนำคำสั่งนี้ไปใช้ใน Copilot Chat เพื่อให้ตรวจสอบ Repository และจัดทำรายการเปลี่ยนแปลงก่อนลงมือแก้ไข

# Task: Repository Engineering Framework Implementation

Analyze the entire existing repository before making any changes.

## Objectives

Implement a reusable Repository Engineering Framework.

## Step 1 — Discovery
- Scan existing files and directories.
- Inspect README, CONTRIBUTING, CHANGELOG and SECURITY.
- Inspect dependency manifests.
- Inspect tests and GitHub Actions.
- Identify existing implementations.

## Step 2 — File Inventory
Classify every target file as:
- NEW
- UPDATE
- KEEP
- REPLACE
- REVIEW

Never create duplicate modules or overwrite working implementations without reviewing them.

## Step 3 — Implementation
Implement in priority order:
1. Repository Scanner
2. Security Auditor
3. Dependency Analyzer
4. Architecture Analyzer
5. Code Quality Analyzer
6. Engineering Report Generator

Add unit tests for each module.

## Step 4 — Validation
Run applicable:
- Python compilation
- Ruff
- Pytest
- Type checking
- JSON validation
- YAML validation
- Security scanning

## Step 5 — Reporting

Generate:
- file-inventory.json
- repository-scan.json
- architecture-report.json
- security-report.json
- engineering-report.json

## Constraints
- Preserve existing architecture.
- Avoid unnecessary dependencies.
- Maintain backward compatibility.
- Do not delete files without evidence.
- Do not expose secrets.
- Do not claim tests passed unless executed.
- Do not automatically deploy or merge changes.

## Final Output

Provide:
1. Existing repository inventory.
2. NEW files.
3. UPDATE files.
4. KEEP files.
5. Implementation plan.
6. Changed file list.
7. Test results.
8. Remaining risks.

ข้อเสนอแนะ: ควรเริ่มจาก P0 ก่อน โดยเฉพาะ `repository_scanner.py` และ `security_auditor.py` แล้วจึงเชื่อมเข้ากับ GitHub Actions เพื่อให้ทุก Repository สามารถตรวจสอบสุขภาพโค้ดได้อย่างเป็นมาตรฐานเดียวกัน

English: This inventory defines the target implementation scope. Existing files must be inspected before creation or replacement, and all implementation results must be evidence-based.
