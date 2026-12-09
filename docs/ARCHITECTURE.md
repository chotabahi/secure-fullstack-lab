# Architecture

This document describes the implementation currently in the repository and
separates it from planned deployment work.

## Current system

```text
Browser
  │ same-origin UI and /api/* requests
  ▼
Next.js 16 / React 19
  ├─ Task manager UI and in-memory auth state
  ├─ Security response headers
  └─ /api/* rewrite ───────────────────────┐
                                           ▼
                                     FastAPI / Uvicorn
                                       /api/v1/*
                                           │
                                           ▼
                              SQLAlchemy models and sessions
                                  │                 │
                              SQLite (dev)     PostgreSQL
                                             (production app config)

GitHub Actions
  ├─ Frontend: npm ci, ESLint, Vitest, build, TypeScript, npm audit
  ├─ Backend: uv sync --locked, pytest, Ruff, Alembic/SQLite
  ├─ Workflow lint: actionlint
  ├─ CodeQL: JavaScript/TypeScript and Python
  └─ Gitleaks secret scan
```

## Components and boundaries

| Component          | Current implementation                               | Responsibility                                                      |
| ------------------ | ---------------------------------------------------- | ------------------------------------------------------------------- |
| Frontend           | `src/app/`                                           | Login/registration and task-list experience                         |
| Frontend utilities | `src/lib/`                                           | Reusable client-side validation                                     |
| API application    | `backend/src/secure_task_api/main.py`                | Creates the FastAPI app and mounts health and versioned API routers |
| API endpoints      | `backend/src/secure_task_api/api/v1/endpoints/`      | Authentication, health, and task HTTP contracts                     |
| API dependencies   | `backend/src/secure_task_api/api/v1/dependencies.py` | Bearer-session and current-user resolution                          |
| Security helpers   | `backend/src/secure_task_api/core/security.py`       | Argon2 password hashing and opaque session-token helpers            |
| Database           | `backend/src/secure_task_api/core/database.py`       | Environment-based SQLAlchemy URL validation and session factory     |
| Persistence models | `backend/src/secure_task_api/models/`                | Users, tasks, and authentication sessions                           |
| Schema history     | `backend/migrations/`                                | Alembic migration scripts                                           |
| CI and analysis    | `.github/workflows/`                                 | Quality checks, actionlint, CodeQL, and Gitleaks                    |

The browser uses same-origin `/api/*` paths. Next.js rewrites those requests to
`API_INTERNAL_URL`, defaulting to `http://127.0.0.1:8000`. This keeps the API
origin out of the browser-side request URL and allows the frontend server to
reach an internal API address.

## Request and data flow

1. The browser submits credentials to `/api/v1/auth/register` or `/login`.
2. FastAPI validates credentials and hashes passwords with Argon2.
3. The API returns an opaque bearer token. The frontend holds it in component
   state for the current page session; it is not persisted across reloads.
4. Protected requests include the token in the `Authorization` header.
5. The backend hashes the presented token, then checks the session record for
   matching digest, non-revocation, and unexpired lifetime.
6. Task queries include the authenticated user's ID. Reads and mutations by
   task ID also require that owner ID to match.
7. SQLAlchemy persists application records; Alembic manages schema revisions.

## Data model

- **User:** UUID string ID, normalized unique email, Argon2 password hash, and
  creation timestamp.
- **AuthSession:** UUID string ID, owning user, unique SHA-256 token digest,
  expiry, optional revocation timestamp, and creation timestamp.
- **Task:** UUID string ID, owner, title, optional description, status, priority,
  and creation/update timestamps. Database constraints restrict status and
  priority values. User deletion cascades to tasks and sessions.

Task listing supports optional status and priority filters, a limit from 1 to
100 (default 50), and an offset. The current frontend requests the default first
page and does not expose pagination controls.

## Authentication and security controls

- Password length is constrained to 12–128 characters by request validation.
- Passwords are hashed using `pwdlib`'s recommended Argon2 configuration.
- Session tokens are generated using a cryptographically secure random source,
  stored as SHA-256 digests, expire after 12 hours, and can be revoked at logout.
- Task endpoints enforce ownership in backend database queries.
- FastAPI request models constrain fields and enum values; SQLAlchemy query
  expressions are used for database access.
- The Next.js server sends CSP, frame, content-type, referrer, and permissions
  policy headers. Development CSP relaxations are enabled only in development.
- GitHub Actions runs Gitleaks and CodeQL. Workflow-level repository-content
  permissions are read-only; CodeQL receives `security-events: write` to
  upload analysis results.

These controls do not make the application production-hardened. In particular,
the code does not currently implement login rate limiting, MFA, persistent
browser sessions, structured audit logging, or a session cleanup job.

## Configuration and migration boundary

`APP_ENV` accepts `development`, `test`, or `production`; it defaults to
`development`. Development and test default to `sqlite:///./secure_task.db`.
Production requires `DATABASE_URL` and rejects SQLite. PostgreSQL URLs use the
installed psycopg driver.

Alembic uses the same validated `DATABASE_URL` resolved by
`core/database.py`. Current CI exercises migrations against SQLite.
Migrations have not yet been tested against a live PostgreSQL database.

## CI and delivery status

The active workflow runs on pull requests and pushes to `main`:

- Frontend: Node 20, `npm ci`, ESLint, Vitest, production build, TypeScript
  checking, and `npm audit --audit-level=high`.
- Backend: Python 3.14 and uv 0.13.9, locked install, pytest, Ruff lint and
  format checks, Alembic upgrade and schema consistency checks.
- Workflow validation: actionlint v1.7.12.
- Static analysis: CodeQL `security-extended` for JavaScript/TypeScript and
  Python.
- Secret scanning: Gitleaks container scan.

GitHub Actions are pinned to full commit SHAs, Gitleaks is pinned by image
digest, and actionlint is invoked at an explicit Go module version. As verified
during this review, the active `Protect main` ruleset requires a PR and these six
status checks: `Backend tests, lint, and migrations`, `Lint GitHub Actions
workflows`, `Lint, test, build`, `Secret scanning (gitleaks)`,
`Analyze (javascript-typescript)`, and `Analyze (python)`. It currently
requires no approving review.

The ruleset requires CodeQL job success, not the absence of CodeQL alerts; it
does not configure an alert-level code-scanning rule. CodeQL reports alerts to
GitHub, and their triage/exception process is documented in
[Security Operations](SECURITY-OPERATIONS.md).

There are no Dockerfiles, Compose services, deployment manifests, reverse
proxy, or infrastructure-as-code in the repository. Container image scanning
and SBOM generation depend on containerization and remain deferred.

## Planned target architecture

Future work may add multi-stage non-root containers, reproducible local
orchestration, image scanning/SBOM generation, production proxy/TLS
configuration, and operational monitoring and recovery procedures. Track
implementation status in the [roadmap](ROADMAP.md).
