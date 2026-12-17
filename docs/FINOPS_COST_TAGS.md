# FinOps & Cost‑Tagging Guide

> **Purpose**: Mandatory Kubernetes namespace tags, idle‑environment cleanup policies, and cost‑alerting thresholds.
>
> **Guiding Principle**: Automation must serve the engineers. Engineers must never become slaves to the automation.

## 📑 Table of Contents
1. What is FinOps for Engineering?
2. Mandatory Cost Tags
3. Idle‑Environment Cleanup Policy
4. Resource Right‑Sizing Reviews
5. Cost‑Alerting Thresholds
6. Show‑Back / Charge‑Back

## 1. What is FinOps for Engineering?

**FinOps** is the practice of continuously measuring, understanding, and optimizing the real infrastructure cost of every environment, microservice, preview deployment, and CI runner.

The goal is not simply “to cut costs.”
The real goal is to maximize **platform ROI**: ensuring that the engineering platform saves the team far more developer time than it costs to operate.

## 2. Mandatory Cost Tags

Every namespace, deployment, and persistent volume claim **must** include the following labels:

```yaml
labels:
  cost-center: "backend-api"
  environment: "preview"
  owner-team: "payment"
  expires-at: "2026-12-24T00:00:00Z"
