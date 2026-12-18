# Configuration Reference

> Project: ZyntroAI FastAPI Python Boilerplate  
> Version: 1.0.0 | Status: Draft — reconcile with `app/core/config.py`

## 1. Purpose
Define a single, typed configuration contract for application settings. กำหนดจุดศูนย์กลางสำหรับจัดการค่าตั้งค่าของระบบอย่างมีชนิดข้อมูลและตรวจสอบได้

## 2. Principles
- Centralize settings in the project's Pydantic Settings class.
- Read deployment-specific values from environment variables or an approved secret provider.
- Validate required values at startup.
- Use `SecretStr` or an equivalent secret-safe type for credentials.
- Do not scatter `os.getenv()` throughout business modules.
- Never commit `.env` or real credentials.

## 3. Configuration Inventory
Maintain this table from the actual settings model and `.env.example`. The names below are illustrative; remove or rename entries that do not exist in code.

| Variable | Purpose | Required | Secret |
|---|---|---:|---:|
| `APP_ENV` | Runtime environment | Yes | No |
| `APP_NAME` | Service display name | No | No |
| `DEBUG` | Debug behavior | No | No |
| `DATABASE_URL` | Database connection | If DB enabled | Yes |
| `REDIS_URL` | Redis connection | If Redis enabled | Yes |
| `CORS_ORIGINS` | Allowed browser origins | If CORS enabled | No |
| `LOG_LEVEL` | Logging threshold | No | No |
| `API_KEY` | Service/API credential | If protected integration enabled | Yes |

## 4. Example Environment File
```dotenv
APP_ENV=development
APP_NAME=zyntroai-fastapi
DEBUG=false
LOG_LEVEL=INFO
# DATABASE_URL=<set-locally-if-required>
# REDIS_URL=<set-locally-if-required>
# CORS_ORIGINS=http://localhost:3000
```
This is a safe illustrative template. The committed `.env.example` and settings model remain authoritative.

## 5. Validation Requirements
- Reject invalid URLs, unsupported environment names, and malformed lists.
- Use explicit defaults only for non-sensitive settings.
- Fail closed when a security-critical secret is missing.
- Avoid permissive production defaults such as wildcard CORS with credentials.
- Do not expose secret values in validation errors or logs.

## 6. Environment Separation
| Environment | Configuration source | Data |
|---|---|---|
| Local | Developer `.env` | Synthetic/local |
| CI | GitHub Actions variables/secrets | Test fixtures |
| Development | Approved deployment secret store | Non-production |
| UAT | Protected environment secrets | Sanitized |
| Production | Managed secret store | Production |

## 7. Change Procedure
1. Update the Settings model.
2. Update `.env.example` without real values.
3. Add validation and tests.
4. Update deployment configuration and relevant docs.
5. Review secret exposure and backward compatibility.

## 8. Related Documents
- [Getting Started](GETTING_STARTED.md)
- [Security Architecture](security/SECURITY_ARCHITECTURE.md)
