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

- [ ] Add multi-stage frontend and backend Dockerfiles
- [ ] Run application containers as non-root with minimal runtime images
- [ ] Add `.dockerignore` and image build checks
- [ ] Add local orchestration for the frontend, API, and database
- [ ] Document image sizes and container health behavior

**Done when:** images build reproducibly in CI, services start together from a
clean checkout, and application containers run as non-root.

## Phase 3 — Secure CI/CD — In progress

**Implemented**

- [x] Frontend and backend quality jobs run on pull requests
- [x] Dependency audit runs in CI
- [x] Gitleaks runs in CI
- [x] Workflow declares read-only `contents` permission

**Remaining**

- [ ] Pin GitHub Actions to reviewed immutable commit SHAs
- [ ] Pin Gitleaks to a reviewed image digest or immutable version
- [ ] Add CodeQL or equivalent SAST
- [ ] Add container image scanning and SBOM generation after containerization
- [ ] Configure and verify repository branch protection and required checks
- [ ] Document vulnerability exceptions and CI failure triage

**Done when:** required scans run on pull requests, scanner/tool references are
reviewed and pinned, high/critical policy is enforced, and branch protection
requires the intended checks. Repository-side settings must be verified
separately from workflow files.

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

- [ ] Add readiness checks that validate required dependencies
- [ ] Add structured, redacted application logs and request correlation IDs
- [ ] Add operational metrics and alerting
- [ ] Define database backup retention and automate backups
- [ ] Test restore from a real backup
- [ ] Add incident response, maintenance, and recovery runbooks
- [ ] Define session-retention and expired-session cleanup behavior

**Existing groundwork:** `/health` and `/api/v1/health` return a basic
application status. They do not currently verify database readiness.

**Done when:** operators can diagnose request failures, restore from a verified
backup, and follow reviewed incident and recovery procedures.

## Ongoing maintenance

- Keep `package-lock.json` and `backend/uv.lock` synchronized with dependency
  declarations.
- Review security and dependency findings, including development dependencies.
- Keep setup instructions aligned with actual CI and supported runtime versions.
- Add focused tests for new behavior and maintain the documented local checks.
