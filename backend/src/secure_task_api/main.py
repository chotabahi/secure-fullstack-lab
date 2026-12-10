from fastapi import FastAPI

from secure_task_api.api.v1.endpoints.health import router as health_router
from secure_task_api.api.v1.router import api_router
from secure_task_api.core.request_logging import RequestLoggingMiddleware


def create_app() -> FastAPI:
    app = FastAPI(
        title="Secure Task API",
        description="A secure, production-oriented task management API.",
        version="0.1.0",
    )

    app.include_router(health_router)
    app.include_router(api_router, prefix="/api/v1")

    return app


fastapi_app = create_app()
app = RequestLoggingMiddleware(fastapi_app)
