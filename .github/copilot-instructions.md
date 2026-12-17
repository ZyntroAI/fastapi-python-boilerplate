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
