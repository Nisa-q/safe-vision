"""Minimal process health API, with no model readiness or media endpoints."""

import logging
from typing import Literal

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.middleware.trustedhost import TrustedHostMiddleware

logger = logging.getLogger("safevision")
app = FastAPI(title="SafeVision", docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"])


class Health(BaseModel):
    """Process liveness only. This response makes no filtering readiness claim."""

    status: Literal["ok"] = "ok"


@app.get("/health", response_model=Health)
async def health() -> Health:
    """Report that the process can serve requests."""
    return Health()


@app.exception_handler(Exception)
async def unexpected_error(_request: Request, _error: Exception) -> JSONResponse:
    """Return a stable error without logging input, exception text, or private paths."""
    logger.error('{"event":"request_failed","code":"INTERNAL_ERROR"}')
    return JSONResponse(status_code=500, content={"error": {"code": "INTERNAL_ERROR"}})
