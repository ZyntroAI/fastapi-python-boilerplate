# Kyverno Policies Guide

> **Purpose**: Explanation of each Kyverno admission‑control policy, its intended protection, and emergency‑override procedures.
>
> **Guiding Principle**: Automation must serve the engineers. Engineers must never become slaves to the automation.

## 📑 Table of Contents
1. What is Kyverno?
2. Validating Policies
3. Mutating Policies
4. Emergency Override Procedure
5. Policy Review & Maintenance

## 1. What is Kyverno?

**Kyverno** is a Kubernetes policy engine and admission controller.
It intercepts every API request before it is written to `etcd`, and either **validates**, **mutates**, or **rejects** the incoming resource.

This is the implementation of **Zero Trust** at the Kubernetes runtime layer:
> **Never trust, always verify.**

Kyverno ensures that unsafe, non‑compliant, or unsigned workloads can never be scheduled onto the cluster.

## 2. Validating Policies

### Policy 1: Reject Unsigned Container Images
**Protection**: Prevents any container image that has not been cryptographically signed by the official build pipeline from being deployed.
**Why**: An attacker who somehow pushes a malicious image to the registry will not be able to run it in the cluster.

### Policy 2: Reject Privileged Pods
**Protection**: Blocks `privileged: true` containers unless explicitly approved.
**Why**: Privileged containers drastically expand the attack surface and should be extremely rare.

### Policy 3: Reject Running as Root
**Protection**: Prevents containers from running as the `root` user by default.
**Why**: If an attacker escapes the container boundary, running as root dramatically increases the potential host compromise.

### Policy 4: Enforce Resource Quotas
**Protection**: Rejects workloads that do not define explicit CPU / memory requests and limits.
**Why**: Without resource constraints, one noisy workload can starve every other service on the same node.

## 3. Mutating Policies

### Policy 1: Automatically Inject Safe `securityContext`
**Behavior**: Automatically adds secure default security‑context settings to every pod manifest that does not already define them.
**Why**: Developers do not need to manually remember every security setting in every deployment YAML. Safe defaults are injected automatically.

### Policy 2: Automatically Inject Labels
**Behavior**: Adds mandatory cost‑center, environment, and service labels to every namespace and workload.
**Why**: Enables FinOps cost tracking, observability, and platform‑wide filtering without manual developer effort.

## 4. Emergency Override Procedure

> ⚠️ **THIS IS ONLY FOR TRUE EMERGENCIES.**
> This procedure must never become the normal way of working.

If an urgent hotfix absolutely must temporarily bypass a Kyverno policy:
1. Create an emergency GitHub issue explaining exactly why the override is required
2. Obtain explicit written approval from both the engineering lead and security lead
3. Apply the temporary exception with an explicit, short‑lived expiry timestamp
4. Document the override permanently in the incident log
5. Immediately follow up by fixing the underlying root cause so that the exception can be removed

## 5. Policy Review & Maintenance

Kyverno policies are not “set it and forget it.”
They must be reviewed periodically:
- Every quarter: check whether a policy has started to create unnecessary developer friction
- Every new CVE / runtime vulnerability: evaluate whether a new policy should be added
- Every major Kubernetes version upgrade: test all policies for compatibility

## 📌 Important Reminder
> Policies are there to protect the cluster.
> If a policy constantly creates friction instead of safety, the correct fix is to **improve the policy**, not to permanently disable it.
