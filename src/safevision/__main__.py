"""Start the local health-only service."""

import uvicorn


def main() -> None:
    """Bind only to IPv4 loopback; do not log request paths or query strings."""
    uvicorn.run(
        "safevision.api:app",
        host="127.0.0.1",
        port=8765,
        access_log=False,
        server_header=False,
    )


if __name__ == "__main__":
    main()
