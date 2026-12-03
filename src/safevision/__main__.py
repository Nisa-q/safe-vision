"""Start the local health-only service."""

import logging
from copy import deepcopy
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
    uvicorn.run(
        "safevision.api:app",
        host="127.0.0.1",
        port=8765,
        access_log=False,
        server_header=False,
        log_config=runtime_logging_config(),
    )


if __name__ == "__main__":
    main()
