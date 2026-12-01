# Secure Task API

FastAPI backend for the Secure Task Manager learning project.

## Requirements

- Python 3.14
- `uv`

## Set up the environment

From this directory:

```bash
uv sync --locked --all-groups
```

## Database

Local development defaults to SQLite at `./secure_task.db`. This database is local application data and is ignored by Git.

Apply the Alembic migrations:

```bash
uv run alembic upgrade head
```

## Run the API

```bash
uv run uvicorn secure_task_api.main:app --reload --host 0.0.0.0 --port 8000
```

Open `/docs` on the forwarded port to view the generated API documentation.

## Checks

```bash
uv run pytest -v
uv run ruff check .
uv run ruff format --check src tests
uv run alembic check
```

The task API requires authentication. Register or log in through `/api/v1/auth/`; send the returned bearer token in the `Authorization` header when calling task endpoints.
