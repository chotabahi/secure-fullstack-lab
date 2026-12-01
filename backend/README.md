# Secure Task API

FastAPI backend for the Secure Fullstack Lab task manager.

## Requirements

- Python 3.14
- `uv` 0.13.9

## Install

Run from this directory:

```bash
uv sync --locked --all-groups
```

This installs application and development dependencies from `uv.lock`.

## Database

Local development defaults to SQLite at `./secure_task.db`. The file is local
application data and is ignored by Git. Apply the local Alembic migrations with:

```bash
uv run --locked alembic upgrade head
```

The application accepts `APP_ENV=development`, `test`, or `production`.
Development and test default to SQLite. Production requires `APP_ENV=production`
and a PostgreSQL `DATABASE_URL`; SQLite is rejected in production.

Alembic uses the same validated `DATABASE_URL` as the application. The
migration commands above are verified against SQLite in local development and
CI. They have not yet been tested against a live PostgreSQL database.

## Run the API

From this directory:

```bash
uv run --locked uvicorn secure_task_api.main:app --reload --host 0.0.0.0 --port 8000
```

Interactive API documentation is available at `/docs`; the OpenAPI schema is at
`/openapi.json`. The frontend's Next.js rewrite proxies `/api/*` to the API.
By default, the frontend expects the API at `http://127.0.0.1:8000`; configure
`API_INTERNAL_URL` on the Next.js server when it is elsewhere.

## API overview

All versioned routes are under `/api/v1`.

| Method   | Path               | Purpose                                                          | Authentication |
| -------- | ------------------ | ---------------------------------------------------------------- | -------------- |
| `GET`    | `/health`          | Health check (also available at `/api/v1/health`)                | No             |
| `POST`   | `/auth/register`   | Create an account and issue a bearer token                       | No             |
| `POST`   | `/auth/login`      | Authenticate and issue a bearer token                            | No             |
| `GET`    | `/auth/me`         | Return the authenticated account                                 | Bearer token   |
| `POST`   | `/auth/logout`     | Revoke the current session                                       | Bearer token   |
| `GET`    | `/tasks`           | List tasks, optionally filtered by status/priority and paginated | Bearer token   |
| `POST`   | `/tasks`           | Create a task                                                    | Bearer token   |
| `GET`    | `/tasks/{task_id}` | Read an owned task                                               | Bearer token   |
| `PATCH`  | `/tasks/{task_id}` | Update an owned task                                             | Bearer token   |
| `DELETE` | `/tasks/{task_id}` | Delete an owned task                                             | Bearer token   |

Send credentials to the register or login endpoint as JSON. Use the returned
`access_token` in `Authorization: Bearer <token>` for protected routes. Password
hashes use Argon2; opaque session tokens are stored as SHA-256 digests and expire
after 12 hours.

## Checks

Run from this directory:

```bash
uv run --locked pytest -v
uv run --locked ruff check .
uv run --locked ruff format --check src tests
uv run --locked alembic upgrade head
uv run --locked alembic check
```

The root
[GitHub Actions workflow](../.github/workflows/ci.yml) runs these backend
checks.
