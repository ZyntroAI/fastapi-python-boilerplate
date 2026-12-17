ADR-NNNN: [Decision Title]

- Status: Proposed
- Date: YYYY-MM-DD
- Decision Owners: [Team or role]
- Related ADRs: [ADR references or None]

1. Context

Describe the problem, current architecture, constraints, and why a decision is necessary.

Include relevant evidence where available:

- Existing implementation.
- Repository structure.
- Technical constraints.
- Security requirements.
- Operational requirements.
- Performance and scalability requirements.

2. Decision Drivers

List the factors that influence the decision.

Examples:

- Security.
- Maintainability.
- Reliability.
- Performance.
- Scalability.
- Developer experience.
- Deployment compatibility.
- Cost and operational complexity.

3. Considered Options

Option A: [Name]

Advantages

- [Advantage]

Disadvantages

- [Disadvantage]

Option B: [Name]

Advantages

- [Advantage]

Disadvantages

- [Disadvantage]

Option C: [Name] (Optional)

Advantages

- [Advantage]

Disadvantages

- [Disadvantage]

4. Decision

State the selected option clearly.

Explain why it is preferred over the alternatives and how it satisfies the decision drivers.

5. Architecture Impact

Describe the affected components.

Component| Impact
Backend| [Impact or None]
Frontend| [Impact or None]
Database| [Impact or None]
Agent Runtime| [Impact or None]
Infrastructure| [Impact or None]
CI/CD| [Impact or None]

6. Security Considerations

Document relevant security implications.

- Authentication and authorization.
- Tenant isolation.
- Secrets and credential handling.
- Data validation and sanitization.
- Network and infrastructure boundaries.
- Audit logging.

Write "Not applicable" with a reason when no meaningful security impact exists.

7. Implementation Plan

List the implementation steps.

1. [Step 1]
2. [Step 2]
3. [Step 3]

Identify dependencies, migration steps, and responsible roles where applicable.

8. Validation Plan

Define how the decision will be verified.

- [ ] Unit tests.
- [ ] Integration tests.
- [ ] Security tests.
- [ ] Performance tests, if applicable.
- [ ] Migration validation, if applicable.
- [ ] Documentation updates.
- [ ] CI/CD validation.

Do not mark validation items complete without execution evidence.

9. Consequences

Positive

- [Expected benefit]

Negative

- [Trade-off or limitation]

Risks and Mitigations

Risk| Mitigation
[Risk]| [Mitigation]

10. Rollback and Migration

Describe how to reverse or migrate the decision safely.

If rollback is not feasible, document why and identify the recovery strategy.

11. References

- [Technical documentation]
- [Relevant source files]
- [Related issues or pull requests]
- [Related ADRs]

---

ADR Status: Proposed
Last Updated: YYYY-MM-DD
