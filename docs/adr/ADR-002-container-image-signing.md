# ADR‑002 — Container Image Signing & Attestation

## Status
✅ Accepted

## Context
Container images are our primary deployment artifact.
Without cryptographic signing, it is very difficult to be certain whether an image that arrives in the cluster was really built by our official build pipeline or by an attacker.
We needed a formal supply‑chain security policy for every container image.

## Alternatives Considered

### Alternative 1: Do not sign images at all
**Rejected**
- Impossible to distinguish legitimate images from compromised or malicious images
- Violates Zero‑Trust and modern software‑supply‑chain security expectations

### Alternative 2: Image tagging only
**Rejected**
- Tags are mutable
- An attacker could overwrite `:v1.2.3` with a malicious image
- Tags alone provide no cryptographic proof of origin

### Alternative 3: Cosign signing + SBOM attestation
**Accepted**
- Every final built image is cryptographically signed using Cosign
- Every image has a CycloneDX SBOM attached as an attestation
- Kubernetes Kyverno admission controller rejects any unsigned image
- We always refer to images by their immutable digest (`sha256:...`), never only by mutable tags

## Decision
All production, staging, and preview container images must be built, signed, and attested by the official CI pipeline using **Cosign**.
Kyverno will block any unsigned image from being scheduled in the cluster.

## Consequences

### ✅ Positive
- Even if an attacker somehow pushes a malicious image to the registry, it cannot run inside the cluster
- We have immutable cryptographic proof of exactly what was built and who built it
- SBOM attestations can be automatically ingested into OWASP Dependency‑Track for continuous vulnerability monitoring

### ⚠️ Negative
- Developers can no longer manually `docker build` and `docker push` images directly to production
- All deployments must flow through the official automated build pipeline

## Guiding Principle
> Automation must serve the engineers. Engineers must never become slaves to the automation.
