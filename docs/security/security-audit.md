
# Security Audit Procedures

## Objectives

Verify that application security controls are
implemented and maintained.

## Cryptographic Audit

Review:

- Approved algorithms.
- Prohibited algorithms.
- TLS configuration.
- Password hashing.
- Key storage.
- Key rotation.
- Cryptographic dependencies.
- Nonce generation and management.

## Automated Checks

```bash
python scripts/audit_crypto.py
```

Validate JSON files:

```bash
python -m json.tool security/cryptography/algorithm-policy.json
python -m json.tool security/cryptography/crypto-inventory.json
python -m json.tool security/policies/cwe-327-policy.json
```

## Audit Evidence

Store machine-generated reports in:

```text
security/reports/
```

Reports must not contain:

- Encryption keys.
- Passwords.
- Access tokens.
- Private keys.
- Sensitive user information.

## Remediation Tracking

Each finding should contain:

- Finding ID.
- CWE identifier.
- Severity.
- Affected file.
- Description.
- Remediation.
- Status.
- Review evidence.

## Release Requirements

Production release requires:

- No unresolved prohibited-algorithm findings.
- Security policy validation.
- Dependency review.
- Required security approval.
