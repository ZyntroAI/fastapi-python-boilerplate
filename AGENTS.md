# AGENTS.md

## Project Su[span_14](start_span)[span_14](end_span)[span_16](start_span)[span_16](end_span)mmary
Web Application (Next.js + FastAPI). ใช้ `pnpm` สำหรับ JS/TS และ `uv` สำหรับ Python

## Audit & Verification Commands
- JS/TS dead code check: `npx knip --reporter json`
- Python lint & format: `uvx ruff check . && uvx ruff format --check .`
- Python dead code check: `uvx vultur[span_20](start_span)[span_20](end_span)[span_22](start_span)[span_22](end_span)e src/`
- Pack context for review: `npx repomix --compress --style xml`

## Boundaries
- NEVER: แก้ไขไฟล์ `.env*`, ไฟล์ migration ที่รันไปแล้ว หรือลบไฟล์โดยไม่ตรวจสอบรายการจากรายงาน audit ก่อน
- ASK: ถามยืนยันก่อนย้ายโครงสร้างโฟลเดอร์ระดับบน (`src/`), ลบ dependencies ใน `package.json`/`pyproject.toml` หรือเปลี่ยน API contract
- ALWAYS: อธิบายแผนการจัดระเบียบก่อนแก้โค้ด และรันคำสั่งตรวจสอบทั้งหมดให้ผ่านก่อนจบงาน
