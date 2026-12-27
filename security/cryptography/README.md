
# Cryptographic Security

**Project:** ZyntroAI FastAPI Python Boilerplate  
**Policy:** ZYNTRO-CRYPTO-001  
**Related CWE:** CWE-327, CWE-328

## Overview

This directory contains cryptographic security policies,
algorithm standards, inventory records, and migration controls.

## Files

| File | Purpose |
|---|---|
| algorithm-policy.json | Approved and prohibited algorithms |
| algorithm-policy.schema.json | JSON Schema validation |
| crypto-inventory.json | Cryptographic component inventory |
| key-management.md | Key lifecycle and access controls |
| migration-policy.md | Algorithm migration requirements |

## Security Requirements

- Use modern, vetted cryptographic algorithms.
- Prefer authenticated encryption.
- Do not use MD4, MD5, or SHA-1 for security-sensitive operations.
- Do not use DES, 3DES, or RC4.
- Use Argon2id for password hashing where supported.
- Use TLS 1.2 as the minimum protocol baseline and prefer TLS 1.3.
- Verify certificates.
- Never hardcode cryptographic keys.
- Rotate keys according to their risk and lifecycle.
- Maintain an inventory of cryptographic components.

## Automated Enforcement

The repository uses:

- CWE-327 policy validation.
- Python static cryptography scanning.
- GitHub Actions.
- Security audit reports.

## Audit Command

```bash
python scripts/audit_crypto.py
```

## Report

```text
security/reports/cryptography-audit.json
```

## Important

Static analysis does not prove that an application
is cryptographically secure.

All production cryptographic implementations
require security review.
