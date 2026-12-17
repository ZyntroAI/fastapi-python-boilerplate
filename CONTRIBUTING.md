📋 CONTRIBUTING.md — ปรับปรุงให้สอดคล้องสาขา  Origin 
 
บังคับใช้โดย: GitHub Branch Protection Rules +  github-coding  CI Pipeline
อัปเดตล่าสุด: 14 กันยายน 2026 · เวอร์ชัน: 1.1
โปรเจกต์: ZyntroAI/fastapi-python-boilerplate · สาขาหลัก:  Origin 
 
 
 
🛡️ ภาพรวม — เหตุผลที่ต้องมีกฎเหล่านี้
 
เพื่อรักษาคุณภาพ, ความปลอดภัย และสามารถตรวจสอบย้อนกลับได้ GitHub บล็อกการพุชตรงไปยังสาขาที่ได้รับการปกป้อง ทุกการเปลี่ยนแปลงต้องผ่านขั้นตอน:
 
PR → ตรวจสอบ CI → รีวิวโดยบุคคล → ประตูควบรวม → ผสาน → เผยแพร่อัตโนมัติ
 
รับประกันได้ว่า:
 
- ✅ โค้ดได้รับการตรวจสอบ
- ✅ การทดสอบทั้งหมดผ่าน
- ✅ การสแกนความปลอดภัยไม่พบปัญหา
- ✅ ไม่มีใครข้ามขั้นตอนคุณภาพ
- ✅ ประวัติสะอาด ตรวจสอบได้
 
 
 
🔒 สาขาที่ได้รับการปกป้อง
 
สาขา ระดับการปกป้อง การเปลี่ยนแปลงที่อนุญาต 
 Origin  🔒 เข้มงวด — สถานะหลัก/ผลิตภัณฑ์ ผ่าน PR เท่านั้น · ต้องมีการอนุมัติ 1 ครั้ง · CI ทั้งหมดต้องผ่าน 
 develop  🔒 มาตรฐาน — สภาพแวดล้อมทดสอบ ผ่าน PR เท่านั้น · ต้องมีการอนุมัติ 1 ครั้ง · CI ทั้งหมดต้องผ่าน 
 feature/*  /  fix/*  ✅ ไม่จำกัด สร้างได้อย่างอิสระ เปิด PR ได้ 
 
❌ การพุชตรงไปยัง  Origin  หรือ  develop  จะถูกปฏิเสธโดยอัตโนมัติ
 
 
 
✅ รายการตรวจสอบ PR ที่สมบูรณ์
 
ก่อนที่ PR จะสามารถผสานได้ ต้องผ่านทุกข้อต่อไปนี้:
 
🤖 การตรวจสอบอัตโนมัติ (ต้องผ่านทั้งหมด)
 
🧠 github-coding Pre-Check — ตรวจสอบสแต็ก · จัดรูปแบบ · Lint · ทดสอบ · สแกนความปลอดภัย · CodeQL
🧹 การตรวจสอบรูปแบบโค้ด — รูปแบบและคุณภาพโค้ด
🧪 การทดสอบหน่วย — ชุดทดสอบทั้งหมดผ่าน
🛡️ การบังคับใช้นโยบายผสาน — มีการอนุมัติจากบุคคล + ไม่มีป้ายความปลอดภัยที่สำคัญ
สาขาเป็นปัจจุบัน ตรงกับสาขาเป้าหมาย ( Origin )
 
👀 ข้อกำหนดจากบุคคล (ต้องได้รับการอนุมัติ)
 
ต้องมีการอนุมัติอย่างน้อย 1 ครั้ง จากผู้ร่วมพัฒนา
การอนุมัติจากเจ้าของโค้ด (หากแก้ไขคอนฟิก/เอกสารสำคัญ)
ไม่มีคำขอเปลี่ยนแปลง หรือการอนุมัติเดิมถูกยกเลิกและอนุมัติใหม่
ไม่มีป้าย  critical  /  security  ที่บล็อกการผสาน
 
📝 มาตรฐานคุณภาพ PR
 
ปฏิบัติตามชื่อแบบ Conventional Commits:  feat: ,  fix: ,  docs: ,  refactor: ,  chore:  ฯลฯ
คำอธิบายชัดเจน อธิบายการเปลี่ยนแปลง
เชื่อมโยงกับปัญหา:  Closes #123 
หากเป็น PR ร่าง ต้องทำเครื่องหมาย พร้อมรีวิว
 
 
 
🔄 ขั้นตอนการพัฒนาที่สมบูรณ์
 
plaintext
  
1. สร้างสาขา
   └─ feature/คำอธิบายสั้นๆ
   ✅ เริ่มจากสาขา: Origin

2. เปิดคำขอดึง (PR)
   ├─ ชื่ออัตโนมัติ: "feat: อธิบายการเปลี่ยนแปลง"
   ├─ คำอธิบายอัตโนมัติจาก github-coding
   └─ ทำเครื่องหมายร่างจนกว่าจะพร้อม

3. 🤖 ทำงานตรวจสอบอัตโนมัติ
   ├─ 🧠 Pre-Check → จัดรูปแบบ, Lint, ทดสอบ, สแกน
   ├─ 🧹 ตรวจสอบรูปแบบ
   ├─ 🧪 การทดสอบหน่วย
   └─ 🛡️ ประตูผสาน → รอการอนุมัติ

4. 👀 การตรวจสอบโดยบุคคล
   ├─ ขอแก้ไข → แก้ไข ↺
   └─ ✅ ได้รับการอนุมัติ → ประตูผสานผ่าน

5. ✅ เปิดใช้งานการผสาน
   ├─ การตรวจสอบทั้งหมดผ่าน ✅
   ├─ ได้รับการอนุมัติ ✅
   ├─ สาขาเป็นปัจจุบันกับ Origin ✅
   └─ ไม่มีความขัดแย้ง

6. 🚀 ผสาน → เผยแพร่อัตโนมัติ
   ├─ สาขาต้นทางถูกลบโดยอัตโนมัติ
   ├─ เวอร์ชันเพิ่มขึ้น (patch)
   ├─ อัปเดตบันทึกการเปลี่ยนแปลง
   └─ สร้างรีลีสใหม่
 
 
 
 
⛔ สาเหตุที่ผสานไม่ได้ & วิธีแก้ไข
 
สาเหตุที่ถูกบล็อก สาเหตุที่เป็นไปได้ วิธีแก้ไข 
CI ไม่ผ่าน ข้อผิดพลาดรูปแบบ / ทดสอบล้ม / สแกนเจอปัญหา แก้ไขในเครื่อง, พุช — ระบบจะรันใหม่ 
รอการตรวจสอบ ยังไม่มีการอนุมัติ ขอตรวจสอบ; รอการอนุมัติ 
การอนุมัติล้าสมัย มีการพุชโค้ดเพิ่มหลังจากอนุมัติ อนุมัติอัตโนมัติหรือขอตรวจสอบใหม่ 
สาขาไม่เป็นปัจจุบัน สาขาเป้าหมาย  Origin  มีคอมมิตใหม่ อัปเดตสาขา:  git pull Origin && git rebase Origin  
ป้ายความปลอดภัย มีป้าย:  critical  /  security  แก้ไขปัญหา → ลบป้ายออก 
ต้องตรวจสอบจากเจ้าของโค้ด แก้ไขไฟล์สำคัญ ขอตรวจสอบจากเจ้าของโค้ด 
 
 
 
🧠 github-coding Pre-Check — ทำงานอย่างไร
 
PR จะรันชุดตรวจสอบคุณภาพทั้งหมดโดยอัตโนมัติ:
 
plaintext
  
🔍 ตรวจจับสแต็ก → Python/Node/Docker?
        ↓
✅ จัดรูปแบบโค้ด → แก้ไขรูปแบบอัตโนมัติ
        ↓
✅ ตรวจสอบรูปแบบ → ตรวจสอบคุณภาพ
        ↓
🧪 รันการทดสอบ → ตรวจสอบว่าไม่มีอะไรเสียหาย
        ↓
🔒 สแกนข้อมูลลับ → ไม่มีข้อมูลรับรองถูกคอมมิต
        ↓
🔒 สแกน CodeQL → วิเคราะห์ความปลอดภัย
        ↓
📝 อัปเดต PR → คำอธิบายสร้างเอง
        ↓
✅ พร้อมรีวิว
 
 
💡 การแก้ไขรูปแบบจะถูกคอมมิตอัตโนมัติ ตรวจสอบ PR ของคุณหลังจากเปิด — github-coding อาจแก้ไขรูปแบบให้แล้ว!
 
 
 
📌 รูปแบบการตั้งชื่อสาขา
 
plaintext
  
feature/คำอธิบาย           → ฟีเจอร์ใหม่
fix/หมายเลขปัญหา           → แก้ไขข้อผิดพลาด
refactor/สิ่งที่เปลี่ยน      → ปรับปรุงโค้ด
docs/สิ่งที่อัปเดต          → อัปเดตเอกสาร
chore/คำอธิบาย             → บำรุงรักษา, CI, คอนฟิก
release/vX.Y.Z             → เตรียมรีลีส
 
 
 
 
🤝 วิธีทำให้ PR ผสานได้เร็วขึ้น
 
1. รักษา PR ให้เล็ก — ไม่เกิน 500 บรรทัด → ตรวจสอบเร็วขึ้น
2. PR ร่าง = กำลังทำ — ทำเครื่องหมายพร้อมเมื่อ CI ผ่าน
3. ชื่อและคำอธิบายชัดเจน — ปฏิบัติตาม Conventional Commits
4. เชื่อมโยงปัญหา —  Closes #123 
5. รอ CI ผ่าน✅ ก่อนขอตรวจสอบ
6. ตอบรับความคิดเห็น — พุชแก้ไข; ขอตรวจสอบใหม่
7. ปุ่มผสานปรากฏขึ้น → เมื่อตรงตามทุกข้อกำหนด ✅
 
 
 
⚙️ การตั้งค่าอ้างอิง (สำหรับผู้ดูแลระบบ)
 
ผู้ดูแลระบบเท่านั้น:  Settings → Branches → Branch protection rules 
 
plaintext
  
Rule: Origin
  ✅ ต้องการ PR ก่อนผสาน
  ✅ ต้องการการอนุมัติ 1 ครั้ง
  ✅ ยกเลิกการอนุมัติที่ล้าสมัย
  ✅ ต้องการตรวจสอบจากเจ้าของโค้ด
  ✅ ต้องการตรวจสอบสถานะ:
     github-coding-precheck ✅
     lint ✅
     test ✅
     merge-gate ✅
  ✅ ต้องการให้สาขาเป็นปัจจุบัน
  ✅ บล็อกการพุชแบบ Force
  ✅ ลบสาขาต้นทางเมื่อผสาน
  ❌ อนุญาตให้ผู้ดูแลระบบข้าม → ปิด

Rule: develop
  ✅ ตรวจสอบเหมือนกัน, การอนุมัติเหมือนกัน
  ⚠️ การตรวจสอบเจ้าของโค้ดเป็นทางเลือก
 
 
 
 
❓ คำถามที่พบบ่อย
 
Q: มีใครข้ามกฎเหล่านี้ได้ไหม?
 
ไม่มี — กฎใช้กับทุกคน รวมถึงผู้ดูแลระบบ มีเพียง Dependabot ที่สามารถผสานอัตโนมัติสำหรับการอัปเดต minor/patch เมื่อ CI ผ่านและได้รับการอนุมัติ
 
Q: หากต้องการผสานเร่งด่วนต้องทำอย่างไร?
 
ยังคงต้องการการอนุมัติ 1 ครั้ง เปิด PR → ผ่าน CI → ขอตรวจสอบ → อนุมัติ → ผสาน ใช้เวลาประมาณ 5 นาที
 
Q: ทำไม "ประตูผสาน" เป็นการตรวจสอบที่จำเป็น?
 
เป็นตัวยืนยันว่ามีมนุษย์อนุมัติแล้ว นี่คือ ประตูป้องกันการกระทำที่มีผลกระทบสูง — ระบบอัตโนมัติเสนอแนะ แต่มนุษย์ตัดสินใจ
 
Q: ผสาน PR ของตัวเองได้ไหม?
 
ได้ — แต่ยังคงต้องการ การอนุมัติจากคนอื่น 1 ครั้ง (หรืออนุมัติเองหากมีสิทธิ์เพียงพอ)
 
 
 
กฎเหล่านี้มีไว้เพื่อปกป้องสาขา  Origin  และผลิตภัณฑ์ ไม่ใช่เพื่อทำให้ช้าลง
ทุกการตรวจสอบอัตโนมัติช่วยพบปัญหาก่อนลุกลาม
ทุกการตรวจสอบโดยบุคคลช่วยแบ่งปันความรู้ ทุกประตูช่วยรักษาความปลอดภัย 🛡️
 
 
 
✅ บันทึกเป็นไฟล์:
 
plaintext
  
CONTRIBUTING.md
 
 
ต้องการให้ฉันสร้าง เทมเพลตคำขอดึง (PR Template) ที่รวมรายการตรวจสอบนี้ไว้ในทุก PR โดยตรงไหมครับ? 📋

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
