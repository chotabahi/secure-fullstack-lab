import os
from collections.abc import Generator, Mapping

from sqlalchemy import create_engine
from sqlalchemy.engine import URL, make_url
from sqlalchemy.exc import ArgumentError
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

_DEFAULT_DATABASE_URL = "sqlite:///./secure_task.db"
_ALLOWED_APP_ENVIRONMENTS = {"development", "test", "production"}
_DATABASE_CONNECT_TIMEOUT_SECONDS = 3


def resolve_database_url(environ: Mapping[str, str] | None = None) -> URL:
    """Resolve and validate the database URL for the selected environment.

    Development and test default to local SQLite. Production requires
    PostgreSQL and never silently falls back to SQLite.
    """
    environment = os.environ if environ is None else environ
    app_environment = environment.get("APP_ENV", "development").strip().lower()

    if app_environment not in _ALLOWED_APP_ENVIRONMENTS:
        allowed = ", ".join(sorted(_ALLOWED_APP_ENVIRONMENTS))
        raise RuntimeError(f"APP_ENV must be one of: {allowed}")

    configured_url = environment.get("DATABASE_URL", "").strip()

    if not configured_url:
        if app_environment == "production":
            raise RuntimeError("DATABASE_URL is required when APP_ENV=production")
        return make_url(_DEFAULT_DATABASE_URL)

    try:
        database_url = make_url(configured_url)
    except (ArgumentError, ValueError) as exc:
        raise RuntimeError("DATABASE_URL is not a valid SQLAlchemy URL") from exc

    backend = database_url.get_backend_name()

    if app_environment == "production" and backend != "postgresql":
        raise RuntimeError(
            "Production requires a PostgreSQL DATABASE_URL; SQLite is not supported"
        )

    if backend == "postgresql":
        if database_url.drivername == "postgresql":
            database_url = database_url.set(drivername="postgresql+psycopg")
        elif database_url.drivername != "postgresql+psycopg":
            raise RuntimeError("PostgreSQL DATABASE_URL must use the psycopg driver")

    return database_url


DATABASE_URL = resolve_database_url()


def get_engine_options(database_url: URL) -> dict[str, object]:
    options: dict[str, object] = {"pool_pre_ping": True}
    if database_url.get_backend_name() == "sqlite":
        options["connect_args"] = {"check_same_thread": False}
    elif database_url.get_backend_name() == "postgresql":
        options["connect_args"] = {
            "connect_timeout": _DATABASE_CONNECT_TIMEOUT_SECONDS,
        }
        options["pool_timeout"] = _DATABASE_CONNECT_TIMEOUT_SECONDS
    return options


engine_options = get_engine_options(DATABASE_URL)

engine = create_engine(DATABASE_URL, **engine_options)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session]:
    with SessionLocal() as session:
        yield session
