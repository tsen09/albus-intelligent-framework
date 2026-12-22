"""Albus - FastAPI application entry point."""

import tomllib
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from albus.shared.config import get_settings
from albus.shared.logging import (
    LoggingConfig,
    bind_contextvars,
    clear_contextvars,
    get_logger,
    setup_logging,
)
from app.api.v1.chat import initialize_chat
from app.api.v1.chat import router as chat_router

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
TEMPLATES_DIR = BASE_DIR / "templates"
ASSETS_DIR = PROJECT_ROOT.parent / ".github" / "assets"

with (PROJECT_ROOT / "pyproject.toml").open("rb") as file:
    PROJECT_METADATA = tomllib.load(file)["project"]

VERSION = PROJECT_METADATA["version"]
APP_NAME = PROJECT_METADATA["name"]


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Configure shared logging once per application lifespan."""
    settings = get_settings()
    options = settings.logging
    config = LoggingConfig(
        log_level=options.level.value,
        console_format=options.format,
        console_enabled=options.console_enabled,
        file_enabled=options.file_enabled,
        log_dir=PROJECT_ROOT / options.directory,
        # The shared schema defaults to "kathy". Respect explicit overrides.
        module_namespace=(
            options.module_namespace if "module_namespace" in options.model_fields_set else "albus"
        ),
        rotation_when=options.rotation,
        rotation_interval=options.rotation_interval,
        retention_days=options.retention_days,
        compression=options.compression,
        redact_sensitive=options.redact_sensitive_data,
    )
    setup_logging(config)
    app.state.environment = settings.environment.value
    logger = get_logger(f"{config.module_namespace}.backend").bind(
        application=APP_NAME, version=VERSION, environment=app.state.environment
    )
    app.state.logger = logger
    await initialize_chat(app, settings)
    logger.info("backend.started")
    try:
        yield
    finally:
        logger.info("backend.stopped")


class RequestLoggingMiddleware:
    """Measure the full HTTP response, including streamed chat responses."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        logger = scope["app"].state.logger
        status = None
        started = perf_counter()
        clear_contextvars()
        bind_contextvars(request_id=uuid4().hex, method=scope["method"])

        async def track_response(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
            await send(message)

        def fields() -> dict[str, object]:
            # Route templates avoid logging user input, query strings and path IDs.
            return {
                "route": getattr(scope.get("route"), "path", "<unmatched>"),
                "status_code": status,
                "duration_ms": round((perf_counter() - started) * 1000, 2),
            }

        try:
            await self.app(scope, receive, track_response)
        except Exception as exc:
            # An exception after headers were sent cannot change the HTTP status.
            if status is None:
                status = 500
            logger.error("http.request.failed", error_type=type(exc).__name__, **fields())
            raise
        else:
            if status is None or status >= 500:
                log = logger.error
            elif status >= 400:
                log = logger.warning
            else:
                log = logger.info
            log("http.request.completed", **fields())
        finally:
            clear_contextvars()


app = FastAPI(
    title=APP_NAME,
    description=(
        "A reusable Python backend framework for building "
        "intelligent assistants."
    ),
    version=VERSION,
    lifespan=lifespan,
)
app.add_middleware(RequestLoggingMiddleware)
app.mount("/.github/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def home(request: Request):
    """Serve the Albus backend home dev landing page."""
    return templates.TemplateResponse(
        request=request,
        name="home.html",
        context={"version": VERSION, "env": request.app.state.environment},
    )


@app.get("/health", tags=["Health"])
async def health_check():
    """Check backend service health."""
    return {
        "application": APP_NAME,
        "status": "healthy",
        "version": VERSION,
        "environment": app.state.environment,
    }


app.include_router(chat_router, prefix="/api/v1")
