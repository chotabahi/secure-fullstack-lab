import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from secure_task_api.core.database import Base, get_db
from secure_task_api.main import fastapi_app


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    test_session = sessionmaker(bind=engine, class_=Session)

    def override_get_db():
        with test_session() as db:
            yield db

    fastapi_app.dependency_overrides[get_db] = override_get_db
    with TestClient(fastapi_app) as test_client:
        yield test_client
    fastapi_app.dependency_overrides.clear()
    engine.dispose()


def test_register_me_logout_and_login(client: TestClient) -> None:
    register = client.post(
        "/api/v1/auth/register",
        json={"email": "  PERSON@example.com ", "password": "a-long-test-password"},
    )
    assert register.status_code == 201
    token = register.json()["access_token"]

    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "person@example.com"

    logout = client.post(
        "/api/v1/auth/logout", headers={"Authorization": f"Bearer {token}"}
    )
    assert logout.status_code == 204

    revoked = client.get(
        "/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"}
    )
    assert revoked.status_code == 401

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "person@example.com", "password": "a-long-test-password"},
    )
    assert login.status_code == 200
    assert login.json()["access_token"] != token


def test_rejects_short_password_and_bad_login(client: TestClient) -> None:
    short_password = client.post(
        "/api/v1/auth/register",
        json={"email": "short@example.com", "password": "tiny"},
    )
    assert short_password.status_code == 422

    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@example.com", "password": "unknown-password"},
    )
    assert bad_login.status_code == 401


def test_users_cannot_access_each_others_tasks(client: TestClient) -> None:
    owner_response = client.post(
        "/api/v1/auth/register",
        json={"email": "owner@example.com", "password": "owner-test-password"},
    )
    other_response = client.post(
        "/api/v1/auth/register",
        json={"email": "other@example.com", "password": "other-test-password"},
    )
    owner_token = owner_response.json()["access_token"]
    other_token = other_response.json()["access_token"]

    created = client.post(
        "/api/v1/tasks",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={"title": "Private task"},
    )
    assert created.status_code == 201
    task_id = created.json()["id"]

    other_headers = {"Authorization": f"Bearer {other_token}"}
    assert client.get("/api/v1/tasks", headers=other_headers).json() == []
    assert (
        client.get(f"/api/v1/tasks/{task_id}", headers=other_headers).status_code == 404
    )
    assert (
        client.patch(
            f"/api/v1/tasks/{task_id}",
            headers=other_headers,
            json={"title": "Stolen"},
        ).status_code
        == 404
    )
    assert (
        client.delete(f"/api/v1/tasks/{task_id}", headers=other_headers).status_code
        == 404
    )

    owner_headers = {"Authorization": f"Bearer {owner_token}"}
    still_owned = client.get(f"/api/v1/tasks/{task_id}", headers=owner_headers)
    assert still_owned.status_code == 200
    assert still_owned.json()["title"] == "Private task"
