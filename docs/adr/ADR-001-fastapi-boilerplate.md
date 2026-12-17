# ADR‑001 — FastAPI Boilerplate Standardization

## Status
✅ Accepted

## Context
We needed a standardized backend API boilerplate for all new product services.
Before this decision, every team independently created their own Python backend structure.
This caused inconsistent testing patterns, inconsistent dependency management, inconsistent CI workflows, and duplicated security work.

## Alternatives Considered

### Alternative 1: Continue allowing every team to choose any Python web framework
**Rejected**
- Creates massive operational fragmentation
- Security reviews, CI pipelines, and observability would all need to be rebuilt for every stack
- Makes the Internal Developer Platform much harder to build

### Alternative 2: Django
**Rejected**
- Django is excellent for traditional monolithic web applications, but many of our services are lightweight microservices and APIs
- FastAPI gives stronger native OpenAPI, type‑safety, and async support which is very important for our platform

### Alternative 3: FastAPI
**Accepted**
- Automatic OpenAPI / Swagger generation
- Strong native Python type‑safety
- Excellent async support for I/O‑bound workloads
- Large ecosystem of middleware, authentication, and validation libraries
- Very widely adopted in modern platform‑engineering teams

## Decision
We selected **FastAPI** as our primary Python backend framework for all new microservices and APIs.

## Consequences

### ✅ Positive
- All new backend services will share a common boilerplate
- Security, testing, CI, and observability can be built once and reused everywhere
- Developers can easily move between different backend services
- Contract testing and API documentation become much simpler

### ⚠️ Negative
- Team members who are unfamiliar with FastAPI must complete the internal FastAPI bootcamp before starting new services
- Very rare, extremely specialized workloads that genuinely require a different framework will now require an explicit architecture review and exception

## Guiding Principle
> Automation must serve the engineers. Engineers must never become slaves to the automation.
