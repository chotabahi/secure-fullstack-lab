# Roadmap

This roadmap tracks the repository's current implementation. A checkbox means
the item is present in the codebase; it does not imply a deployed production
system. CI and health-check work began before the containerization phase and is
listed where it exists today.

## Phase 0 — Repository scaffold and guardrails — Complete

- [x] Repository structure, Codespaces devcontainer, and project documentation
- [x] Security policy
- [x] GitHub Actions workflow with read-only repository-content permissions
- [x] Gitleaks secret scanning

**Completion evidence:** the repository contains `.devcontainer/devcontainer.json`,
`SECURITY.md`, and `.github/workflows/ci.yml`.

## Phase 1 — Full-stack application baseline — Complete

- [x] Next.js/React/TypeScript task manager UI
- [x] FastAPI API with versioned auth, health, and task routes
- [x] User registration/login, Argon2 password hashes, bearer sessions, and logout revocation
- [x] Per-user task ownership checks and task status/priority constraints
- [x] SQLAlchemy models and Alembic schema migrations
- [x] Frontend lint, unit tests, typecheck, and production build in CI
- [x] Backend locked dependencies, tests, Ruff lint/format checks, and SQLite migration checks in CI
- [x] npm dependency audit in CI

**Current limitations:** the UI loads only the first page of tasks and keeps the
access token in memory. Backend auth lacks rate limiting. Production migrations
have not yet been tested against a live PostgreSQL database; Alembic uses the
same validated `DATABASE_URL` as the application.

## Phase 2 — Containerization — Planned

- [x] Add multi-stage frontend and backend Dockerfiles
- [x] Run application containers as non-root with minimal runtime images
- [x] Add `.dockerignore` files
- [x] Add local orchestration for the frontend, API, migration job, and database
- [x] Document local Compose health behavior and persistent database data
- [x] Add container image build checks to CI

**Current scope:** local Compose uses PostgreSQL, a named data volume, and a
one-shot Alembic migration service. SQLite remains available for existing local
tests. CI builds both application images and validates the Compose
configuration, but this work does not claim production deployment readiness,
backups, TLS, or live production PostgreSQL verification.

**Done when:** images build reproducibly in CI, services start together from a
clean checkout, and application containers run as non-root.

## Phase 3 — Secure CI/CD — Core controls implemented; container scans deferred

**Implemented**

- [x] Frontend and backend quality checks run on pull requests
- [x] `npm audit --audit-level=high` runs against all dependency groups
- [x] Gitleaks secret scanning runs with the image pinned by digest
- [x] CodeQL analyzes JavaScript/TypeScript and Python with `security-extended`
- [x] actionlint validates workflow files at an explicit version
- [x] GitHub Actions references are pinned to full commit SHAs
- [x] Active `Protect main` ruleset requires PRs and six named CI/CodeQL job checks
- [x] Security finding triage, exceptions, and CI troubleshooting are documented

**Current enforcement boundary:** the ruleset requires successful CodeQL
analysis job checks, but does not require CodeQL alerts to be absent at a
severity threshold. Findings are reported for triage; see
[Security Operations](SECURITY-OPERATIONS.md). No alert-level blocking policy
was enabled as part of this phase.

**Deferred until Phase 2 containerization**

- [ ] Add container image scanning and SBOM generation once images exist

**Evidence:** the active ruleset currently requires `Backend tests, lint, and
migrations`, `Lint GitHub Actions workflows`, `Lint, test, build`, `Secret
scanning (gitleaks)`, `Analyze (javascript-typescript)`, and `Analyze (python)`.
The live ruleset and recent successful CI/CodeQL runs were checked during this
review. Repository settings may change independently and should be rechecked
before relying on this snapshot.

**Core completion criteria:** required quality and security-reporting jobs run
on pull requests, tool references are reviewed and pinned, and handling for
findings and exceptions is documented. Image scanning and SBOM remain
container-dependent follow-up work.

## Phase 4 — Production deployment hardening — Planned

- [ ] Add a supported deployment topology and infrastructure configuration
- [ ] Verify migrations against production PostgreSQL
- [ ] Add a TLS-terminating reverse proxy and production security-header policy
- [ ] Configure secret injection through the hosting platform or secret manager
- [ ] Add network boundaries, service health checks, and deployment rollback guidance
- [ ] Validate production startup, migrations, headers, and recovery procedures

**Existing groundwork:** production application configuration requires a
PostgreSQL `DATABASE_URL`, and Next.js emits security headers. Neither is a
complete deployment configuration.

**Done when:** a documented environment can be deployed from a clean checkout,
production migrations target the intended database, and deployment/security
checks pass without committing credentials.

## Phase 5 — Observability and operations — Planned

- [x] Add readiness checks that validate required dependencies
- [ ] Add structured, redacted application logs and request correlation IDs
- [ ] Add operational metrics and alerting
- [ ] Define database backup retention and automate backups
- [ ] Test restore from a real backup
- [ ] Add incident response, maintenance, and recovery runbooks
- [ ] Define session-retention and expired-session cleanup behavior

**Existing groundwork:** `/health` and `/api/v1/health` are process-only liveness
checks. `/readyz` and `/api/v1/readyz` verify database readiness. Platform-specific
health-check integration remains Phase 4 work.

**Done when:** operators can diagnose request failures, restore from a verified
backup, and follow reviewed incident and recovery procedures.

## Ongoing maintenance

- Keep `package-lock.json` and `backend/uv.lock` synchronized with dependency
  declarations.
- Review security and dependency findings, including development dependencies.
- Keep setup instructions aligned with actual CI and supported runtime versions.
- Add focused tests for new behavior and maintain the documented local checks.
