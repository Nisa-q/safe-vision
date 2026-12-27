"""Minimal process health API, with no model readiness or media endpoints."""

import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import TYPE_CHECKING, Literal

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.middleware.trustedhost import TrustedHostMiddleware

logger = logging.getLogger("safevision")
if TYPE_CHECKING:
    from safevision.frame_transport import FrameEngine, ResearchConfig


class Health(BaseModel):
    """Process liveness only. This response makes no filtering readiness claim."""

    status: Literal["ok"] = "ok"


async def health() -> Health:
    """Report that the process can serve requests."""
    return Health()


async def unexpected_error(_request: Request, _error: Exception) -> JSONResponse:
    """Return a safe error; runtime logging separately sanitizes server tracebacks."""
    logger.error('{"event":"request_failed","code":"INTERNAL_ERROR"}')
    return JSONResponse(status_code=500, content={"error": {"code": "INTERNAL_ERROR"}})


def create_app(research: ResearchConfig | None = None) -> FastAPI:
    engine: FrameEngine | None = None

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncGenerator[None]:
        try:
            yield
        finally:
            if engine is not None:
                engine.worker.shutdown(wait=True, cancel_futures=True)

    application = FastAPI(
        title="SafeVision", docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan
    )
    application.add_middleware(
        TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"]
    )
    application.add_api_route("/health", health, response_model=Health)
    application.add_exception_handler(Exception, unexpected_error)
    if research is not None:
        from safevision.frame_transport import install_transport

        engine = install_transport(application, research)
    return application


app = create_app()
