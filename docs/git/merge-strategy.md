Git Merge Strategy

Version: 1.0.0
Status: Active
Owner: ZyntroAI
Scope: All ZyntroAI repositories

---

1. Purpose

This document defines the standard Git merge strategies and pull request merge policies used across ZyntroAI repositories.

The objectives are to:

- Maintain a clean and traceable Git history.
- Standardize pull request merge operations.
- Improve code review and release traceability.
- Reduce unnecessary commits in protected branches.
- Support reliable CI/CD and automated deployment.
- Establish consistent repository governance.

2. Supported Merge Strategies

ZyntroAI recognizes three GitHub pull request merge strategies.

Strategy| History| Recommended Usage
Merge Commit| Non-linear| Long-running and release branches
Squash and Merge| Linear| Standard feature and bug-fix PRs
Rebase and Merge| Linear| Well-organized commit sequences

2.1 Merge Commit

Merge Commit preserves all commits from the pull request branch and creates an explicit merge commit.

git merge --no-ff feature/authentication

Use cases:

- Long-running development branches.
- Integration branches.
- Release branch integration.
- Changes requiring complete branch history.

Advantages:

- Preserves individual commits.
- Maintains branch integration history.
- Provides explicit merge points.

Limitations:

- Produces a non-linear Git history.
- Can make history more difficult to navigate.

2.2 Squash and Merge

Squash and Merge combines all pull request commits into one commit on the base branch.

git merge --squash feature/authentication
git commit -m "feat(auth): implement authentication"

Recommended for:

- Feature development.
- Bug fixes.
- Documentation updates.
- Dependency updates.
- AI-generated code changes.
- Pull requests containing fixup commits.

Advantages:

- Clean and concise Git history.
- One logical change per merge commit.
- Simplified rollback and auditing.
- Easier release documentation.

Limitations:

- Intermediate commits are not preserved individually on the base branch.
- Long-running branches require additional synchronization.

ZyntroAI Default: Squash and Merge.

2.3 Rebase and Merge

Rebase and Merge applies individual pull request commits onto the base branch without creating a merge commit.

git checkout feature/authentication
git fetch origin
git rebase origin/main

Use cases:

- Well-organized commit sequences.
- Linear history requirements.
- Changes where individual commits are meaningful.

Advantages:

- Preserves individual logical commits.
- Maintains linear history.
- Avoids additional merge commits.

Limitations:

- Creates new commit SHAs on GitHub.
- Requires careful handling of shared branches.
- Can complicate collaboration when commits are rewritten.

3. ZyntroAI Merge Policy

The following policy defines the default merge behavior.

Pull Request Type| Strategy
Feature| Squash and Merge
Bug Fix| Squash and Merge
Security Fix| Squash and Merge
Documentation| Squash and Merge
Dependency Update| Squash and Merge
Refactoring| Squash and Merge
Long-running Integration| Merge Commit
Release Integration| Merge Commit
Organized Multi-commit Changes| Rebase and Merge

All merges must satisfy the repository's branch protection and required status check policies.

4. Branch Management

Recommended branch structure:

main
  |
  +-- develop
        |
        +-- feature/*
        +-- fix/*
        +-- security/*
        +-- docs/*
        +-- refactor/*
        +-- test/*
        +-- chore/*

Branch Naming Convention

Prefix| Purpose| Example
feature/| New functionality| feature/jwt-auth
fix/| Bug fixes| fix/token-validation
security/| Security changes| security/api-hardening
docs/| Documentation| docs/api-guide
refactor/| Code restructuring| refactor/dependency-injection
test/| Testing| test/auth-integration
chore/| Maintenance| chore/update-dependencies
release/| Release preparation| release/v1.2.0

Branch names should be lowercase and use hyphens to separate words.

5. Commit Message Convention

ZyntroAI uses Conventional Commits.

Format:

<type>(<scope>): <description>

Supported types:

Type| Purpose
feat| New functionality
fix| Bug fixes
security| Security improvements
docs| Documentation
refactor| Code restructuring
test| Tests
ci| CI/CD configuration
build| Build system
perf| Performance improvements
chore| Maintenance

Examples:

feat(auth): add JWT authentication
fix(api): handle invalid request payloads
security(api): enforce authorization checks
docs(api): update endpoint documentation
test(auth): add integration tests
ci(github): improve pull request validation
build(docker): optimize production image

Squash Commit Message

Recommended format:

feat(auth): implement JWT authentication

- Add access and refresh token support
- Implement authentication dependencies
- Add token validation
- Add integration tests

PR: #125

Commit messages must describe the actual changes and must not claim tests or security checks passed unless they were executed successfully.

6. Pull Request Requirements

Every pull request targeting a protected branch must satisfy the applicable requirements.

Required Checks

- [ ] Pull request description is complete.
- [ ] Changes have been reviewed.
- [ ] CI pipeline passes.
- [ ] Linting and type checking pass.
- [ ] Automated tests pass.
- [ ] Build validation passes.
- [ ] CodeQL analysis passes when required.
- [ ] Dependency Review passes when applicable.
- [ ] Secret scanning requirements are satisfied.
- [ ] Merge conflicts are resolved.

Review Requirements

- Require at least one approving review.
- Require code owner approval when applicable.
- Dismiss stale approvals when new commits invalidate the review.
- Require approval of the most recent reviewable push.
- Prevent unauthorized direct pushes to protected branches.

Repository administrators may define stricter requirements according to risk classification.

7. GitHub Repository Configuration

Recommended repository settings:

Setting| Recommended Value
Allow Squash Merging| Enabled
Allow Merge Commits| Enabled
Allow Rebase Merging| Disabled by default
Automatically Delete Head Branches| Enabled
Require Pull Request| Enabled
Require Status Checks| Enabled
Require Linear History| Only when Merge Commit is disabled
Allow Force Pushes| Disabled on protected branches

GitHub CLI Configuration

Enable Squash and Merge and Merge Commit:

gh repo edit OWNER/REPOSITORY \
  --enable-squash-merge \
  --enable-merge-commit \
  --disable-rebase-merge

To enforce a linear-history-only policy:

gh repo edit OWNER/REPOSITORY \
  --enable-squash-merge \
  --enable-rebase-merge \
  --disable-merge-commit

Replace "OWNER/REPOSITORY" with the actual repository identifier.

Verify Configuration

gh api repos/OWNER/REPOSITORY \
  --jq '{
    allow_squash_merge,
    allow_merge_commit,
    allow_rebase_merge,
    delete_branch_on_merge
  }'

8. Pull Request Workflow

Standard workflow:

1. Create feature branch
2. Implement changes
3. Run local validation
4. Push branch
5. Open pull request
6. Execute CI/CD validation
7. Execute security checks
8. Perform code review
9. Resolve review comments
10. Approve pull request
11. Squash and Merge
12. Delete feature branch
13. Trigger deployment pipeline
14. Verify deployment

Example:

git checkout -b feature/jwt-auth

git add .
git commit -m "feat(auth): add JWT authentication"

git push -u origin feature/jwt-auth

After review and successful validation, merge through GitHub.

9. Long-running Branch Considerations

Squash merging is primarily intended for short-lived feature branches.

For long-running branches:

- Keep branches synchronized with their base branch.
- Prefer merge commits for integration when preserving branch history is important.
- Rebase only when commit rewriting is safe.
- Avoid reusing a previously squash-merged feature branch for unrelated future work.
- Create a new feature branch for each independent pull request.

Example:

git fetch origin

git checkout feature/next-feature

git rebase origin/main

Resolve conflicts and validate the resulting changes before pushing.

10. Indirect Merge Considerations

A pull request may become marked as merged when its head commits become reachable from the base branch through another merge or direct push.

This can happen without satisfying the original pull request's branch protection requirements.

ZyntroAI repositories should:

- Restrict direct pushes to protected branches.
- Require pull request-based integration.
- Monitor branch protection compliance.
- Verify CI/CD status before deployment.
- Audit indirect merge events where applicable.

11. Release and Rollback Strategy

Release changes must remain traceable to their originating pull requests.

Recommended practices:

- Use protected release branches.
- Tag production releases.
- Reference pull request numbers in merge commits.
- Generate release notes from merged pull requests.
- Preserve deployment and artifact provenance.
- Validate rollback procedures before production deployment.

Example:

git tag -a v1.2.0 -m "Release v1.2.0"

git push origin v1.2.0

For rollback, prefer a dedicated revert pull request:

git revert <merge-commit-sha>

For a squash-merged pull request, revert its squash commit.

Always validate the target commit and resulting changes before merging a rollback.

12. Security and Governance

All repositories should follow these security principles:

- Use least-privilege GitHub Actions permissions.
- Protect default and release branches.
- Require review for sensitive changes.
- Validate dependencies before merging.
- Run automated security scanning.
- Restrict unauthorized branch deletion and force pushes.
- Preserve CI/CD execution evidence.
- Use GitHub Environments for production deployment approvals.

Security-sensitive pull requests must follow the repository's security review policy.

13. Compliance Checklist

Control| Requirement
Merge Strategy| Defined
Branch Naming| Standardized
Commit Convention| Conventional Commits
Pull Request Review| Required
CI Validation| Required
Security Scanning| Required where applicable
Protected Branches| Enabled
Release Traceability| Required
Rollback Procedure| Documented
Deployment Verification| Required

14. References

- GitHub: About pull request merges
  https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/incorporating-changes-from-a-pull-request/about-pull-request-merges

- GitHub: Configuring pull request merges
  https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges

- GitHub: Protected branches
  https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches

- Git: git-merge
  https://git-scm.com/docs/git-merge

- Git: git-rebase
  https://git-scm.com/docs/git-rebase

- Conventional Commits
  https://www.conventionalcommits.org/

---

Document Owner: ZyntroAI
Document Version: 1.0.0
Last Updated: 2026-12-22
Policy: Repository-wide Git Merge Governance
