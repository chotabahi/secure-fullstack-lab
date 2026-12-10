import json
import logging
import uuid

import pytest
from httpx import ASGITransport, AsyncClient

from secure_task_api.core.request_logging import RequestLoggingMiddleware
from secure_task_api.main import app, create_app


@pytest.mark.anyio
async def test_non_http_scope_passes_through_unchanged(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.INFO, logger="secure_task_api.core.request_logging")
    scope = {"type": "lifespan"}
    completion_message = {"type": "lifespan.startup.complete"}
    received_arguments = []
    sent_messages = []

    async def wrapped_app(scope_arg, receive_arg, send_arg) -> None:
        received_arguments.append((scope_arg, receive_arg, send_arg))
        await send_arg(completion_message)

    async def receive():
        return {"type": "lifespan.startup"}

    async def send(message) -> None:
        sent_messages.append(message)

    middleware = RequestLoggingMiddleware(wrapped_app)
    await middleware(scope, receive, send)

    assert received_arguments == [(scope, receive, send)]
    assert received_arguments[0][0] is scope
    assert received_arguments[0][1] is receive
    assert received_arguments[0][2] is send
    assert sent_messages == [completion_message]
    assert sent_messages[0] is completion_message
    assert not [
        record
        for record in caplog.records
        if record.name == "secure_task_api.core.request_logging"
    ]


@pytest.mark.anyio
async def test_response_request_id_matches_structured_log(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.INFO, logger="secure_task_api.core.request_logging")
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get("/health")

    request_id = response.headers["x-request-id"]
    uuid.UUID(request_id)
    log_entry = json.loads(caplog.records[-1].getMessage())

    assert set(log_entry) == {
        "event",
        "request_id",
        "method",
        "route",
        "status_code",
        "duration_ms",
    }
    assert log_entry["event"] == "http_request_completed"
    assert log_entry["request_id"] == request_id
    assert log_entry["method"] == "GET"
    assert log_entry["route"] == "/health"
    assert log_entry["status_code"] == 200
    assert isinstance(log_entry["duration_ms"], (int, float))
    assert log_entry["duration_ms"] >= 0


@pytest.mark.anyio
async def test_incoming_request_id_is_ignored(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.INFO, logger="secure_task_api.core.request_logging")
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get("/health", headers={"X-Request-ID": "forged-id"})

    request_id = response.headers["x-request-id"]
    uuid.UUID(request_id)
    log_entry = json.loads(caplog.records[-1].getMessage())

    assert request_id != "forged-id"
    assert log_entry["request_id"] == request_id


@pytest.mark.anyio
async def test_logs_do_not_include_query_secrets_or_authorization(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.INFO, logger="secure_task_api.core.request_logging")
    query_secret = "query-secret-value"
    authorization = "Bearer authorization-secret-value"
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        await client.get(
            f"/health?token={query_secret}",
            headers={"Authorization": authorization},
        )

    log_output = "\n".join(record.getMessage() for record in caplog.records)
    assert query_secret not in log_output
    assert authorization not in log_output


@pytest.mark.anyio
async def test_unmatched_route_is_logged_without_raw_path(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.INFO, logger="secure_task_api.core.request_logging")
    unmatched_path = "/missing/private-resource"
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get(f"{unmatched_path}?token=unmatched-secret")

    log_entry = json.loads(caplog.records[-1].getMessage())
    request_id = response.headers["x-request-id"]
    uuid.UUID(request_id)

    assert response.status_code == 404
    assert log_entry["request_id"] == request_id
    assert log_entry["route"] == "unmatched"
    assert log_entry["status_code"] == 404
    assert unmatched_path not in caplog.records[-1].getMessage()
    assert "unmatched-secret" not in caplog.records[-1].getMessage()


@pytest.mark.anyio
async def test_openapi_responds_through_wrapped_asgi_app() -> None:
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get("/openapi.json")

    assert response.status_code == 200
    assert response.json()["info"]["title"] == "Secure Task API"


@pytest.mark.anyio
async def test_unhandled_exception_returns_request_id_and_logs_500(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.INFO, logger="secure_task_api.core.request_logging")
    fastapi_test_app = create_app()

    async def raise_unhandled_exception() -> None:
        raise RuntimeError("sensitive exception text")

    fastapi_test_app.add_api_route(
        "/test-unhandled-exception",
        raise_unhandled_exception,
    )
    wrapped_test_app = RequestLoggingMiddleware(fastapi_test_app)
    transport = ASGITransport(app=wrapped_test_app, raise_app_exceptions=False)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get("/test-unhandled-exception")

    request_id = response.headers["x-request-id"]
    uuid.UUID(request_id)
    log_entry = json.loads(caplog.records[-1].getMessage())

    assert response.status_code == 500
    assert log_entry["request_id"] == request_id
    assert log_entry["route"] == "/test-unhandled-exception"
    assert log_entry["status_code"] == 500
    assert "sensitive exception text" not in caplog.records[-1].getMessage()
