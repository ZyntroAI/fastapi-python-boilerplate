⚡ FastAPI Python Boilerplate



The canonical API application is backend/app/main.py. Run commands from

backend/ to ensure imports resolve to that application; top-level app/

contains separate examples and is not the API entry point. See the root

README.md for the canonical local and Docker quickstarts.



Production-ready FastAPI starter template. The canonical quickstart is in

the root README.

 

 

 

 

📋 Features

 

✅ Core

 

FastAPI — Modern, fast, async-first web framework

Pydantic v2 — Data validation & settings management

Uvicorn — Lightning-fast ASGI server
 
🔐 Security
 

JWT Authentication — Access + Refresh tokens

Password Hashing — bcrypt via  passlib 

CORS Configuration — Whitelist allowed origins

Rate Limiting — Prevent abuse

Input Sanitization — Automatic validation
 
🗄️ Database
 

SQLAlchemy 2.0 — Async ORM

Alembic — Database migrations

SQLite (dev) → PostgreSQL (prod) — switch easily
 
🧪 Developer Experience
 

Ruff — Lightning-fast linting & formatting

Pytest — Full test suite template

GitHub Actions CI — Lint → Test → Security Scan

Pre-commit Hooks — Catch issues before commit

Dockerfile — Production-ready container

Docker Compose — Local stack with DB & Redis
 
 
 
📁 Project Structure
 
plaintext
  
fastapi-python-boilerplate/
├── app/
│   ├── init.py
│   ├── main.py              # ✨ Entry point
│   ├── config.py            # ⚙️ Settings & env vars
│   ├── database.py          # 🗄️ DB connection
│   ├── models/              # ORM models
│   │   ├── init.py
│   │   └── user.py
│   ├── schemas/             # Pydantic schemas
│   │   ├── init.py
│   │   ├── user.py
│   │   └── auth.py
│   ├── api/                 # API routes
│   │   ├── init.py
│   │   ├── v1/
│   │   │   ├── init.py
│   │   │   ├── auth.py
│   │   │   └── users.py
│   │   └── dependencies.py  # 🔐 Reusable dependencies
│   ├── core/                # Business logic
│   │   ├── init.py
│   │   ├── security.py      # JWT, password hashing
│   │   └── exceptions.py    # Custom exceptions
│   └── utils/               # Helpers
├── alembic/                 # 📝 Database migrations
├── tests/                   # 🧪 Unit & Integration tests
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_users.py
│   └── test_health.py
├── .env.example             # 🔑 Environment template
├── .gitignore
├── .dockerignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
├── pytest.ini
├── .pre-commit-config.yaml
├── alembic.ini
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
└── README.md
 
 
 
 
⚙️ Environment Variables
 
Copy  .env.example  →  .env :
 
env
  

── Application ─────────────────────────────

APP_NAME=FastAPI Boilerplate

APP_ENV=development          # development | staging | production

APP_VERSION=1.0.0

DEBUG=true



── Server ─────────────────────────────────

HOST=0.0.0.0

PORT=8000



── Database ───────────────────────────────

DATABASE_URL=sqlite:///./dev.db

DATABASE_URL=postgresql://user:pass@localhost:5432/dbname



── Security ────────────────────────────────

SECRET_KEY=change-me-super-secret-key-in-production

ALGORITHM=HS256

ACCESS_TOKEN_EXPIRE_MINUTES=30

REFRESH_TOKEN_EXPIRE_DAYS=7



── CORS ────────────────────────────────────

ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173

 

 

 

 

🧪 Development Commands

 

bash

  

Run dev server (from backend/, auto-reload)

uvicorn app.main:app --reload --port 8000



Run with workers

uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4



Lint & format

ruff check .

ruff format .



Run tests

pytest -v

pytest --cov=app --cov-report=term-missing



Database migrations

alembic revision --autogenerate -m "Add users table"

alembic upgrade head



Run from the repository root

docker compose up --build api



Docker Compose (full stack)

docker-compose up -d

 

 

 

 

📖 API Endpoints

 

Health

 

Method Endpoint Description 

 GET   /  Service info 

 GET   /health  Health check 

 GET   /ready  Readiness check 

 

Auth

 

Method Endpoint Description Auth 

 POST   /api/v1/auth/register  Register new user — 

 POST   /api/v1/auth/login  Login → get tokens — 

 POST   /api/v1/auth/refresh  Refresh access token Refresh 🔑 

 POST   /api/v1/auth/logout  Logout — 

 

Users

 

Method Endpoint Description Auth 

 GET   /api/v1/users/me  Get current user info Access 🔑 

 PUT   /api/v1/users/me  Update profile Access 🔑 

 GET   /api/v1/users/{id}  Get user by ID Admin 🔑 

 

📮 Full docs:  /docs  (Swagger UI) or  /redoc  (ReDoc)

 

 

 

🐳 Docker Deployment

 

bash

  

Build & run

docker-compose up -d --build



View logs

docker-compose logs -f



Stop

docker-compose down



Stop & wipe data

docker-compose down -v

 

 

 

 

🤝 Contributing

 

See  CONTRIBUTING.md  for development guidelines, PR process, and code standards.

 

Quick Contribution Flow:

 

Fork → Create branch:  feat/your-feature 

Make changes → Run tests → Lint

Commit:  feat: add amazing feature 

Push → Open Pull Request
 
 
 
📋 Roadmap
 

🔐 OAuth2 / Google & GitHub Login

📧 Email verification & password reset

📊 Admin Dashboard

📤 File uploads

🔍 Full-text search

📡 WebSocket support

📱 Admin CLI
 
 
 
📄 License
 
MIT License — Copyright © 2026 ZyntroAI
 
 
 
💡 About
 
Built with ❤️ by ZyntroAI · Production-ready starting point for your next FastAPI project.
 
⭐ Star the repo if you find it useful!
🔗 <copilot-ref kind="repo" target-id="https://github.com/ZyntroAI/fastapi-python-boilerplate" label="ZyntroAI/fastapi-python-boilerplate" />
 
 
 
✅ คัดลอกทั้งบล็อก → บันทึกเป็น  README.md  ที่รูทโปรเจกต์ได้เลยครับ
 
ต้องการปรับเปลี่ยนอะไรเพิ่มไหมครับ — เช่น เพิ่ม Badges, เปลี่ยนรายการ Features, หรือปรับ Deployment Instructions? 😊
