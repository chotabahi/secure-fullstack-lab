# Secure Fullstack Lab

A security-focused task manager built as an incremental full-stack and DevOps
learning project. The current application pairs a Next.js frontend with a
FastAPI API, SQLAlchemy persistence, and Alembic migrations.

## Project status

The Phase 1 application baseline is implemented. The repository includes
account registration and login, authenticated task management, frontend and
backend tests, GitHub Actions quality checks, CodeQL analysis, and Gitleaks
secret scanning. Containerization, image scanning/SBOM generation, production
deployment, and operational observability remain roadmap work.

- [Architecture](docs/ARCHITECTURE.md)
- [Roadmap](docs/ROADMAP.md)
- [Security policy](SECURITY.md)
- [Security operations](docs/SECURITY-OPERATIONS.md)

## Technology

| Area                        | Technology                                                                                           |
| --------------------------- | ---------------------------------------------------------------------------------------------------- |
| Frontend                    | Next.js 16, React 19, TypeScript                                                                     |
| Backend                     | FastAPI, Python 3.14, Uvicorn                                                                        |
| Persistence                 | SQLAlchemy 2, SQLite for development; PostgreSQL required by application configuration in production |
| Migrations                  | Alembic                                                                                              |
| Python environment and lock | `uv`, `backend/uv.lock`                                                                              |
| Frontend tests and checks   | Vitest, ESLint, TypeScript                                                                           |
| Backend tests and checks    | pytest, Ruff                                                                                         |
| CI                          | GitHub Actions                                                                                       |

## Repository layout

```text
.devcontainer/                 GitHub Codespaces configuration
.github/workflows/ci.yml       Frontend, backend, and secret-scan jobs
.github/workflows/codeql.yml   JavaScript/TypeScript and Python CodeQL analysis
backend/
  migrations/                  Alembic schema migrations
  src/secure_task_api/         FastAPI application
  tests/                       Backend tests
  pyproject.toml               Python project and tool configuration
  uv.lock                      Locked Python dependencies
docs/
  ARCHITECTURE.md              Current design and known boundaries
  ROADMAP.md                   Implemented work and next phases
  SECURITY-OPERATIONS.md       Finding response, exceptions, and CI troubleshooting
src/app/                       Next.js application and task manager UI
src/lib/                       Frontend utilities and unit tests
```

## Prerequisites

- Node.js 20 or later and npm
- Python 3.14 and `uv` 0.13.9

The Codespace definition uses a Node 22 devcontainer image and includes
Docker-in-Docker and the GitHub CLI. It forwards port 3000. The backend runs
separately on port 8000.

## Run locally

Install frontend dependencies from the repository root:

```bash
npm ci
```

In a second terminal, install backend dependencies and apply local migrations:

```bash
cd backend
uv sync --locked --all-groups
uv run --locked alembic upgrade head
```

Start the API from `backend/`:

```bash
uv run --locked uvicorn secure_task_api.main:app --reload --host 0.0.0.0 --port 8000
```

In another terminal, start Next.js from the repository root:

```bash
npm run dev
```

Open the forwarded frontend on port 3000. Next.js proxies `/api/*` to the API;
the default API origin is `http://127.0.0.1:8000`. Set `API_INTERNAL_URL` if
the API is reachable at a different origin. The FastAPI interactive
documentation is available at `http://localhost:8000/docs`.

The default local database is `backend/secure_task.db`. It contains local
application data and is ignored by Git.

## Application features

- Register and log in using an email address and password.
- Passwords are hashed with Argon2.
- Authenticated users can create, list, update, and delete their own tasks.
- Tasks support `todo`, `in_progress`, and `done` statuses and low, medium, or
  high priority.
- The API filters and paginates task listings; the current UI loads the first
  page.
- Bearer sessions expire after 12 hours and can be revoked by logging out.

API routes are under `/api/v1`; health checks are exposed at `/health` and
`/api/v1/health`.

## Checks

From the repository root:

```bash
npm run lint
npm test
npm run typecheck
npm run build
npm audit --audit-level=high
```

From `backend/`:

```bash
uv sync --locked --all-groups
uv run --locked pytest -v
uv run --locked ruff check .
uv run --locked ruff format --check src tests
uv run --locked alembic upgrade head
uv run --locked alembic check
```

GitHub Actions runs frontend quality checks, backend tests/lint/format/migration
checks, dependency auditing, actionlint, and Gitleaks secret scanning. The
separate CodeQL workflow analyzes JavaScript/TypeScript and Python. See
[.github/workflows/ci.yml](.github/workflows/ci.yml).
CodeQL findings are reported as alerts; successful analysis checks are required
for merging, but the active ruleset does not currently make alert presence
itself a merge blocker (verified during this review). See
[Security Operations](docs/SECURITY-OPERATIONS.md) for current check names and
triage guidance.

## Configuration and deployment limits

`APP_ENV` defaults to `development`; supported values are `development`,
`test`, and `production`. Development and test may use SQLite. Application
startup in production requires a PostgreSQL `DATABASE_URL`. Do not put
credentials in source control.

Alembic uses the same validated `DATABASE_URL` as the application. Migrations
have been checked against SQLite in CI, but have not yet been tested against a
live PostgreSQL database. The repository also does not yet include container
or deployment manifests, TLS termination, or a production operations runbook.
See the [roadmap](docs/ROADMAP.md) before treating this project as
deployment-ready.
