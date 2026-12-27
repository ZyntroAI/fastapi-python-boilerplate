
# Cryptographic Security Standards

## Scope

Applies to all application services, API integrations,
authentication components, databases, and deployment
configurations.

## Standards

### Encryption

- Prefer AES-GCM.
- Use ChaCha20-Poly1305 where appropriate.
- Avoid unauthenticated encryption constructions.
- Never reuse nonces with the same key.

### Hashing

- Prefer SHA-256 or stronger.
- Use HMAC for message authentication.
- Do not use MD5 or SHA-1 for security-sensitive purposes.

### Passwords

- Prefer Argon2id.
- Use unique salts.
- Configure computational cost appropriately.
- Never store plaintext passwords.

### Asymmetric Cryptography

- Use RSA with at least 2048-bit keys where RSA is required.
- Prefer modern elliptic curve cryptography where appropriate.
- Use secure signature padding and verification.

### Transport

- Prefer TLS 1.3.
- Support TLS 1.2 only with secure configurations.
- Verify certificates.
- Never disable TLS verification in production.

## Python Implementation

Use maintained libraries:

- cryptography
- PyNaCl
- argon2-cffi

Select libraries based on the actual application
requirements and maintenance status.

## Compliance

All cryptographic changes must comply with:

- CWE-327 policy.
- CWE-328 policy.
- Internal security standards.
- Applicable regulatory requirements.

## Review

Review cryptographic configurations during:

- Pull requests.
- Dependency upgrades.
- Security audits.
- Production releases.
