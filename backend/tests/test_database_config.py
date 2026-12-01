import pytest

from secure_task_api.core.database import resolve_database_url


def test_development_defaults_to_local_sqlite() -> None:
    database_url = resolve_database_url({})

    assert database_url.get_backend_name() == "sqlite"
    assert database_url.database == "./secure_task.db"


def test_test_environment_allows_explicit_sqlite() -> None:
    database_url = resolve_database_url(
        {
            "APP_ENV": "test",
            "DATABASE_URL": "sqlite:///:memory:",
        }
    )

    assert database_url.get_backend_name() == "sqlite"
    assert database_url.database == ":memory:"


def test_production_requires_database_url() -> None:
    with pytest.raises(RuntimeError, match="DATABASE_URL is required"):
        resolve_database_url({"APP_ENV": "production"})


def test_production_rejects_sqlite() -> None:
    with pytest.raises(RuntimeError, match="PostgreSQL"):
        resolve_database_url(
            {
                "APP_ENV": "production",
                "DATABASE_URL": "sqlite:///./secure_task.db",
            }
        )


def test_postgresql_url_uses_installed_psycopg_driver() -> None:
    database_url = resolve_database_url(
        {
            "APP_ENV": "production",
            "DATABASE_URL": "postgresql://app:example-password@db.example.test:5432/tasks",
        }
    )

    assert database_url.drivername == "postgresql+psycopg"
    assert database_url.host == "db.example.test"
    assert database_url.database == "tasks"


def test_unknown_app_environment_is_rejected() -> None:
    with pytest.raises(RuntimeError, match="APP_ENV must be one of"):
        resolve_database_url({"APP_ENV": "prod"})
