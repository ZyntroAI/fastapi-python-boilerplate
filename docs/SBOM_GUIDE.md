# SBOM Guide

> **Purpose**: How to generate, sign, store, and review CycloneDX Software Bill of Materials (SBOM) for every container image.
>
> **Guiding Principle**: Automation must serve the engineers. Engineers must never become slaves to the automation.

## 📑 Table of Contents
1. What is an SBOM?
2. Generating SBOMs with Syft
3. Signing & Attesting SBOMs with Cosign
4. Uploading SBOMs to OWASP Dependency‑Track
5. Reviewing SBOMs & Vulnerability Findings
6. Exception & False‑Positive Process

## 1. What is an SBOM?

A **Software Bill of Materials (SBOM)** is a complete inventory of every package, library, framework, and component included inside your application or container image.

Instead of guessing what dependencies are running in production, an SBOM gives you an exact, machine‑readable manifest.
This is the foundation of modern software supply‑chain security.

We use the **CycloneDX JSON** format.

## 2. Generating SBOMs with Syft

### Basic CLI Command
```bash
syft registry.example.com/myapp:v1.2.3 -o cyclonedx-json > sbom.json
