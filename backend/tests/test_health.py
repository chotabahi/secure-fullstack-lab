import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.exc import SQLAlchemyError

import secure_task_api.api.v1.endpoints.health as health_endpoint
from secure_task_api.main import app


@pytest.mark.anyio
async def test_health_check_returns_ok() -> None:
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.anyio
async def test_versioned_health_check_returns_ok() -> None:
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.anyio
async def test_readiness_check_returns_ok() -> None:
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get("/readyz")
        versioned_response = await client.get("/api/v1/readyz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert versioned_response.status_code == 200
    assert versioned_response.json() == {"status": "ok"}


@pytest.mark.anyio
async def test_readiness_check_returns_503_when_database_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class FailingEngine:
        def connect(self):
            raise SQLAlchemyError("database details must not be exposed")

    monkeypatch.setattr(health_endpoint, "engine", FailingEngine())
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get("/readyz")

    assert response.status_code == 503
    assert response.json() == {"detail": "Service unavailable"}
