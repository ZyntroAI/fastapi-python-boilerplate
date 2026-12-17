# CI Runbook

> **Purpose**: Troubleshooting guide for common GitHub Actions CI failures, build‑cache issues, and workflow‑approval procedures.
>
> **Guiding Principle**: Automation must serve the engineers. Engineers must never become slaves to the automation.

## 📑 Table of Contents
1. Workflow Approval / Pending Runs
2. Flaky Test Failures
3. Slow‑Running CI Jobs
4. Build‑Cache Invalidation
5. SBOM / Supply‑Chain Scan Failures
6. Preview‑Environment Provisioning Failures
7. Emergency CI‑Skip Procedure

## 1. Workflow Approval / Pending Runs

### Symptom
A pull‑request workflow is stuck in `action_required` and will not proceed automatically.

### Root Cause
The repository’s GitHub Actions permission policy requires manual approval for new or forked pull requests.

### Resolution
1. Navigate to **GitHub → Repository → Actions**
2. Locate the pending workflow run
3. Click **Review deployments** / **Approve and run**
4. Once approved, the workflow will continue normally

### Preventive Action
Communicate the approval policy to all contributors in `CONTRIBUTING.md`.

## 2. Flaky Test Failures

### Symptom
A test passes locally but randomly fails in CI, even though no related code was changed.

### Root Cause
Race conditions, shared database state, non‑deterministic timing, or insufficient test isolation.

### Resolution
1. Immediately create a GitHub issue tagged `flaky‑test`
2. Mark the test as temporarily `xfail` if it is completely blocking delivery
3. Investigate root cause:
    - Check for shared resources between test cases
    - Increase explicit waiting instead of relying on arbitrary `sleep()`
    - Run the failing test locally in a loop to reproduce it

### Preventive Action
Track every flaky test as technical debt and assign it a priority.

## 3. Slow‑Running CI Jobs

### Symptom
CI takes much longer than expected, slowing down every pull request.

### Root Cause
Unoptimized dependency installation, non‑parallelized jobs, or missing build caching.

### Resolution
1. Enable proper dependency caching (`pnpm`, `pip`, `npm`)
2. Parallelize independent test suites
3. Split very large test files into smaller, independent groups
4. Run heavy integration tests only nightly instead of on every pull request

## 4. Build‑Cache Invalidation

### Symptom
Every build reinstalls all dependencies from scratch, even though no dependency changed.

### Root Cause
The cache key is too broad, too narrow, or the lockfile path is incorrect.

### Resolution
1. Verify that the cache key includes the exact lockfile (`package‑lock.json`, `pnpm‑lock.yaml`, `requirements.txt`)
2. Use separate caches for different job types
3. Invalidate the cache manually only when absolutely necessary

## 5. SBOM / Supply‑Chain Scan Failures

### Symptom
Trivy / supply‑chain scanning fails and blocks the pull request.

### Root Cause
A newly introduced dependency contains a CRITICAL or HIGH vulnerability.

### Resolution
1. First, verify whether the vulnerability is **actually exploitable** in the current runtime configuration
2. If exploitable: upgrade, patch, or replace the vulnerable dependency immediately
3. If it is a false positive or currently non‑exploitable: document the risk in an exception ticket and obtain explicit security‑team sign‑off before merging

### Preventive Action
Dependabot should automatically open upgrade pull requests for vulnerable dependencies.

## 6. Preview‑Environment Provisioning Failures

### Symptom
The ephemeral preview‑environment workflow fails to create the namespace or deploy the application.

### Root Cause
Resource quotas, namespace‑naming collisions, or Kubernetes admission‑policy violations.

### Resolution
1. Check the Kyverno / OPA Gatekeeper admission‑control logs
2. Verify that the generated preview‑environment namespace name is unique
3. Check remaining CPU / memory resource quotas in the preview cluster

## 7. Emergency CI‑Skip Procedure

> ⚠️ **THIS IS ONLY FOR TRUE EMERGENCIES.**
> This procedure must never become the normal way of working.

If an urgent hotfix absolutely must bypass a non‑critical CI check:
1. Create an emergency GitHub issue explaining exactly why the bypass is required
2. Obtain explicit written approval from both the engineering lead and security lead
3. Document the bypass permanently in the incident log
4. Immediately follow up by fixing the underlying CI problem

## 📌 Important Reminder
> CI is there to protect you.
> If CI constantly creates friction instead of safety, the correct fix is to **improve the CI**, not to permanently bypass it.
