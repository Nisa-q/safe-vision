"""Start the local health-only service."""

import argparse
import json
import logging
import math
import re
import secrets
import time
from copy import deepcopy
from pathlib import Path
from typing import Any

import uvicorn
from uvicorn.config import LOGGING_CONFIG


class SafeExceptionFilter(logging.Filter):
    """Keep severity and a safe event, without formatting exception details or frames."""

    def filter(self, record: logging.LogRecord) -> bool:
        if record.exc_info or record.exc_text:
            record.msg = '{"event":"runtime_exception","code":"INTERNAL_ERROR"}'
            record.args = ()
            record.exc_info = None
            record.exc_text = None
            record.stack_info = None
        return True


def runtime_logging_config() -> dict[str, Any]:
    """Retain Uvicorn lifecycle logs and sanitize exception records at its sink."""
    config = deepcopy(LOGGING_CONFIG)
    config["filters"] = {"safe_exception": {"()": SafeExceptionFilter}}
    config["handlers"]["default"]["filters"] = ["safe_exception"]
    config["loggers"]["safevision"] = {
        "handlers": ["default"],
        "level": "INFO",
        "propagate": False,
    }
    return config


def main() -> None:
    """Bind only to IPv4 loopback; do not log request paths or query strings."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--research-bootstrap", type=Path)
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("Invalid loopback port")
    application: Any = "safevision.api:app"
    if args.research_bootstrap is not None:
        from safevision.api import create_app
        from safevision.frame_transport import ResearchConfig

        path: Path = args.research_bootstrap
        if path.name != "engine-bootstrap.json":
            parser.error("Expected private engine-bootstrap.json")
        now = time.time() * 1000
        config: dict[str, Any] = {}
        if path.exists():
            if path.is_symlink() or path.stat().st_size > 4096:
                parser.error("Invalid research bootstrap")
            try:
                config = json.loads(path.read_text(encoding="utf-8"))
                if (
                    set(config) != {"origin", "token", "expiresAt"}
                    or not isinstance(config["token"], str)
                    or len(config["token"]) != 43
                    or not re.fullmatch(r"[A-Za-z0-9_-]{43}", config["token"])
                    or type(config["expiresAt"]) not in (int, float)
                    or not math.isfinite(config["expiresAt"])
                    or config["expiresAt"] > now + 900000
                ):
                    raise ValueError
            except ValueError, TypeError:
                parser.error("Invalid research bootstrap")
        if not config or config["expiresAt"] <= now:
            config = {
                "origin": f"http://127.0.0.1:{args.port}",
                "token": secrets.token_urlsafe(32),
                "expiresAt": now + 900000,
            }
            path.write_text(json.dumps(config), encoding="utf-8")
            path.chmod(0o600)
        if config["origin"] != f"http://127.0.0.1:{args.port}":
            parser.error("Research bootstrap port mismatch")
        application = create_app(
            ResearchConfig(config["token"], args.port, min(900, (config["expiresAt"] - now) / 1000))
        )
    uvicorn.run(
        application,
        host="127.0.0.1",
        port=args.port,
        proxy_headers=False,
        ws="websockets-sansio",
        ws_max_size=921672,
        ws_max_queue=1,
        ws_per_message_deflate=False,
        limit_concurrency=8 if args.research_bootstrap else None,
        backlog=8 if args.research_bootstrap else 2048,
        access_log=False,
        server_header=False,
        log_config=runtime_logging_config(),
    )


if __name__ == "__main__":
    main()
