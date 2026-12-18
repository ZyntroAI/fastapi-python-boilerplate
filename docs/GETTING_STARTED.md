# Getting Started

> Project: ZyntroAI FastAPI Python Boilerplate  
> Version: 1.0.0 | Status: Draft — verify commands against repository manifests

## 1. Purpose
This guide helps a developer prepare a local environment and start the API. คู่มือนี้อธิบายการเตรียมเครื่องและเริ่มต้นใช้งาน API ในเครื่อง

## 2. Prerequisites
- Git
- A Python version supported by `pyproject.toml` (do not assume a version without checking it).
- The dependency manager declared by the repository (for example, `uv`, Poetry, or pip).
- Docker only if using the container-based workflow.

Verify the project configuration before installing:
```bash
git clone https://github.com/ZyntroAI/fastapi-python-boilerplate.git
cd fastapi-python-boilerplate
```

Inspect `pyproject.toml`, lockfiles, `.python-version`, and README instructions to select the supported Python version and installation command.

## 3. Environment Setup
Create a local environment using the repository's chosen tool. Generic `venv` example:
```bash
python -m venv .venv
```
Activate it:
```bash
# Linux / macOS
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```
Install dependencies using the committed lockfile and documented package manager. Do not mix package managers or regenerate lockfiles unintentionally.

## 4. Configure Environment
1. Find the tracked example environment file, such as `.env.example`.
2. Copy it to `.env` if that is the project's convention.
3. Set only the variables required for the selected local profile.
4. Keep `.env` out of version control.

Never copy production secrets into a development environment.

## 5. Run the Application
Use the actual ASGI import path declared by the repository. A common FastAPI pattern is:
```bash
uvicorn app.main:app --reload
```
This command is an example, not a guarantee. Confirm the module path and server dependency before running it.

## 6. Verify
- Open `/health` only if that route exists.
- Open `/docs` or `/redoc` if OpenAPI documentation is enabled.
- Run the repository's test and lint commands before submitting changes.

## 7. Troubleshooting
| Symptom | Check |
|---|---|
| Module not found | Virtual environment, working directory, package layout |
| Missing setting | `.env.example`, settings validation, required variables |
| Port in use | Existing process and configured bind port |
| Database connection error | Service availability, URL, credentials, network |
| Import or dependency error | Python version and lockfile consistency |

## 8. Related Documents
- [Configuration](CONFIGURATION.md)
- [Development](DEVELOPMENT.md)
- [Testing](TESTING.md)
