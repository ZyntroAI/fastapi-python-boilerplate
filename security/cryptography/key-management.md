
# Cryptographic Key Management

## 1. Purpose

Define security controls for cryptographic key generation,
storage, distribution, rotation, revocation, and destruction.

## 2. Key Generation

- Use cryptographically secure random number generators.
- Generate keys using vetted cryptographic libraries.
- Never generate production keys using predictable random sources.
- Never reuse encryption nonces with the same key.

## 3. Key Storage

Preferred storage options:

1. Cloud Key Management Service (KMS).
2. Hardware Security Module (HSM).
3. Dedicated secrets manager.
4. Encrypted secret storage.

Do not store production keys in:

- Git repositories.
- Source code.
- Docker images.
- Container environment files committed to Git.
- Application logs.
- Public CI/CD artifacts.

## 4. Key Access

- Apply least-privilege access.
- Separate development and production keys.
- Restrict access to authorized workloads.
- Audit key access.
- Avoid exposing key material to application logs.

## 5. Key Rotation

Rotation requirements must be based on:

- Key purpose.
- Cryptographic algorithm.
- Exposure risk.
- Regulatory requirements.
- Provider capabilities.

Support key versioning and controlled migration.

## 6. Key Revocation

Immediately revoke or disable keys when:

- Unauthorized access is suspected.
- A key is compromised.
- A cryptographic implementation is found to be unsafe.
- An authorized security response requires revocation.

## 7. Key Destruction

Destroy retired keys according to the approved
retention and recovery policy.

Verify that backup copies and replicas are
handled according to the same lifecycle requirements.

## 8. Incident Response

For suspected key compromise:

1. Open a security incident.
2. Restrict access to the affected key.
3. Assess the affected data and services.
4. Revoke or rotate affected credentials.
5. Re-encrypt affected data where necessary.
6. Review audit logs.
7. Document remediation.

## 9. Audit

Review:

- Key ownership.
- Key permissions.
- Rotation status.
- Storage configuration.
- Access history.
- Revocation procedures.

Never include actual secret values in audit reports.
