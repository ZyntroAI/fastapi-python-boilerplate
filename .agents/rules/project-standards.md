---
glob: "*.py,*.ts,*.tsx,*.md"
---

# Project Coding Standards — Always Applied

## 🐍 Python / FastAPI
- Use **type hints** for all function signatures
- Use **Pydantic models** for request & response bodies
- Dependencies in FastAPI routes via `Depends()`
- All database access via parameterized queries
- Handle exceptions — **never bare `except:`**
- Use `logging` not `print()`
- Auth required on all non-public routes

## ⚛️ TypeScript / TSX / Obsidian
- Strict TypeScript enabled — no implicit `any`
- Obsidian plugin: clean up events in `onunload()`
- Use `async/await` for file I/O and API calls
- Keep component logic focused — avoid 500-line files
- No inline secrets or API keys — use settings/env vars

## 📝 Documentation
- README.md updated with new features
- API endpoints documented in docstrings
- Plugin settings described in README
- Breaking changes noted

## 🔐 Security — Non-Negotiable
- No hardcoded credentials anywhere
- All user input validated
- CORS origins explicitly configured
- Secrets from env vars or secret manager
