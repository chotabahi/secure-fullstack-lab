# Security policy

## Baseline rules for this lab

1. **No secrets in the repo.** API keys, tokens, passwords, and private URLs belong in approved secret stores or runtime environment configuration, never committed. Gitleaks scans repository history in CI; treat a detection as potentially exposed and follow the [security operations guide](docs/SECURITY-OPERATIONS.md).
2. **Pull requests to `main`.** As verified during this review, the active `Protect main` ruleset requires pull requests and the configured status checks. It does not currently require an approving review; recheck repository settings before relying on this snapshot.
3. **Least privilege.** Workflows use read-only repository-content permissions, with additional permissions scoped where required (for example, CodeQL security-event upload). Container images are not implemented yet; non-root runtime is a containerization requirement.
4. **Dependency and code analysis.** Lockfiles are committed; CI runs `npm audit --audit-level=high`, CodeQL for JavaScript/TypeScript and Python, and Gitleaks. Image scanning and SBOM generation are deferred until containerization.
5. **Merge enforcement.** The ruleset requires successful CI and CodeQL job checks. CodeQL alerts are reported separately and are not currently configured as alert-level merge blockers. Record narrow, temporary exceptions with an owner, approver, compensating controls, and expiry/review date as described in the [security operations guide](docs/SECURITY-OPERATIONS.md).

## Reporting a vulnerability

This is a personal learning lab — still, if you find a real issue, open a [security advisory](https://github.com/chotabahi/secure-fullstack-lab/security/advisories/new) or contact the owner privately instead of filing a public issue. Please allow a few days for a fix before public disclosure.

See [Security Operations](docs/SECURITY-OPERATIONS.md) for private handling,
triage, exception, and CI troubleshooting guidance.
