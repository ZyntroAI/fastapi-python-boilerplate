
# Cryptographic Migration Policy

## 1. Purpose

Define the process for replacing weak, deprecated,
or vulnerable cryptographic algorithms.

## 2. Migration Triggers

Migration is required when:

- An algorithm becomes deprecated.
- A cryptographic weakness is identified.
- A library version becomes unsupported.
- A security audit identifies CWE-327.
- A compliance requirement changes.

## 3. Migration Process

### Phase 1: Discovery

- Identify affected source files.
- Identify cryptographic dependencies.
- Identify stored data formats.
- Identify external integrations.
- Identify key management dependencies.

### Phase 2: Risk Assessment

Determine:

- Confidentiality impact.
- Integrity impact.
- Authentication impact.
- Data compatibility.
- Operational impact.

### Phase 3: Design

- Select an approved replacement algorithm.
- Define key sizes and parameters.
- Define migration compatibility.
- Define rollback requirements.
- Obtain security review.

### Phase 4: Implementation

- Implement the replacement.
- Add regression tests.
- Add compatibility tests.
- Update cryptographic inventory.
- Update documentation.

### Phase 5: Data Migration

For encrypted data:

- Use a controlled re-encryption process.
- Preserve access controls.
- Validate migrated data.
- Maintain appropriate recovery procedures.

For password hashes:

- Use a secure password rehash-on-login strategy
  when plaintext passwords are unavailable.
- Do not attempt to reverse password hashes.

### Phase 6: Validation

- Run automated security scans.
- Validate cryptographic configurations.
- Test backward compatibility.
- Review logs and error handling.

### Phase 7: Retirement

- Disable obsolete algorithms.
- Remove deprecated dependencies.
- Revoke obsolete keys when appropriate.
- Update the inventory.

## 4. Rollback

Rollback must not re-enable a prohibited
cryptographic algorithm in production.

Use a secure recovery strategy instead.

## 5. Approval

Production cryptographic migrations require
security review and change approval.
