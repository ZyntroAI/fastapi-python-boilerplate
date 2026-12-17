# Chaos Engineering Guide

> **Purpose**: The controlled chaos‑experiment library, success criteria, and staging‑only safety rules.
>
> **Guiding Principle**: Automation must serve the engineers. Engineers must never become slaves to the automation.

## 📑 Table of Contents
1. What is Chaos Engineering?
2. Non‑Negotiable Safety Rules
3. Standard Experiment Library
4. Success / Failure Criteria
5. Post‑Experiment Review Process

## 1. What is Chaos Engineering?

**Chaos Engineering** is the intentional, controlled injection of realistic failures into a system **in a safe, isolated environment** to verify whether the system actually behaves the way the engineers believe it behaves during an outage.

Instead of waiting for a real, unplanned production outage to reveal unknown weaknesses, chaos experiments discover those weaknesses deliberately and safely in staging.

## 2. Non‑Negotiable Safety Rules

> ⛔ **CHAOS EXPERIMENTS MUST NEVER RUN AGAINST PRODUCTION.**
> All chaos experiments run **only in dedicated staging or isolated chaos‑sandbox environments.**

### Safety Checklist Before Every Experiment
- [ ] Current SLOs are stable before starting
- [ ] A clear manual stop / rollback procedure is defined
- [ ] The blast radius is strictly limited (only a small subset of replicas)
- [ ] Monitoring, metrics, and alerting dashboards are open and being actively watched
- [ ] An engineer is assigned as the experiment owner for the full duration

## 3. Standard Experiment Library

### Experiment 1: Pod Termination
**Action**: Randomly terminate one replica of the service.
**Goal**: Verify that Kubernetes automatically reschedules the pod and that traffic is correctly routed to healthy replicas without user‑visible downtime.

### Experiment 2: Network Latency Injection
**Action**: Add artificial network delay between two dependent services.
**Goal**: Verify that timeouts, retries, and circuit‑breakers are correctly implemented.

### Experiment 3: Database Replica Failure
**Action**: Temporarily disconnect the application from one database replica.
**Goal**: Verify that the application correctly fails over to the remaining replica.

### Experiment 4: Dependency Service Outage
**Action**: Simulate the complete unavailability of an upstream external API or microservice.
**Goal**: Verify graceful degradation instead of total cascading failure.

## 4. Success / Failure Criteria

### ✅ Successful Experiment
The system automatically recovered within the defined SLO.
No manual human intervention was required to restore service.
The team learned something new about system behavior.

### ❌ Failed Experiment
The system did **not** recover automatically.
Manual intervention was required.
This is a **good discovery** — it reveals a previously unknown reliability weakness that must be fixed before a real production outage occurs.

## 5. Post‑Experiment Review Process

Every chaos experiment, whether it passed or failed, must have a short review:
1. Record the exact experiment that was run
2. Record the actual system behavior observed
3. If the experiment failed, create a GitHub issue with high priority
4. Update runbooks, monitoring alerts, or architecture accordingly

## 📌 Important Reminder
> Chaos experiments are not about breaking things for fun.
> They are about safely proving that your resilience mechanisms actually work!
