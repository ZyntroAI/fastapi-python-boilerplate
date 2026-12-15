## Summary
<!-- Briefly describe what this PR does and why it is needed. -->

## Related Issues
<!-- Link related issues using keywords like Fixes #123, Closes #456, or Refs #789. -->
Fixes #

## Type of Change
- [ ] `feat`: New feature or enhancement
- [ ] `fix`: Bug fix
- [ ] `refactor`: Code restructuring without behavior changes
- [ ] `perf`: Performance improvement
- [ ] `docs`: Documentation updates
- [ ] `test`: Adding or updating tests
- [ ] `ci`: CI/CD workflows, GitHub Actions, or build configuration
- [ ] `chore`: Maintenance, dependencies, or tooling updates

## Changes
<!-- List the key technical changes introduced in this PR. -->
- 

## Testing & Verification
<!-- Describe how these changes were tested and verified. -->
- [ ] Added or updated automated tests (`pytest`)
- [ ] Verified linting and formatting (`ruff check` / `ruff format --check`)
- [ ] Verified static type checking (`pyright`)
- [ ] Verified locally (Docker Compose / local runtime)
- [ ] Verified platforms (e.g., Linux `amd64`/`arm64`, Windows, Android/Termux):

## Security & Database Review
- [ ] No hardcoded secrets, API keys, or credentials introduced
- [ ] Input validation and authentication/authorization checks verified (including Row-Level Security if applicable)
- [ ] Passed security scanners (`bandit`, `trivy`, `codeql`)
- [ ] Database migrations (`alembic`) are reversible and backward-compatible (if applicable)

## Migration & Deployment Notes
<!-- Note any breaking changes, required environment variables, Alembic migrations, or rollout steps. Leave blank or "N/A" if none. -->

## Showcase / Evidence
<!-- Attach screenshots, terminal logs, API response examples, or benchmark results if applicable. -->

## AI Disclosure
<!-- Indicate if AI coding tools (e.g., Claude Code, GitHub Copilot, Cursor, Gemini) were used to generate or assist with code in this PR. -->
- [ ] No AI assistance was used
- [ ] AI-assisted (reviewed, tested, and verified by the author)

## Checklist
- [ ] My code follows the repository's style and typing guidelines
- [ ] I have performed a self-review of my changes
- [ ] I have updated relevant documentation (`docs/`, `README.md`, docstrings)
- [ ] All CI quality and security gates pass without warnings
- [ ] Ready for review (add `automerge` label if eligible after approval)
