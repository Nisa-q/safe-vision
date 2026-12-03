"""Bounded real-process probes using the production entry point and logging config."""

import json
import os
import socket
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, build_opener
from uuid import uuid4

# Only the child test process receives this route. Production API has no failure endpoint.
FAILURE_PROBE = """
import os
from safevision.api import app
from safevision.__main__ import main

async def failure():
    raise RuntimeError(os.environ["SAFEVISION_PROBE_EXCEPTION"])

app.add_api_route("/__synthetic_failure", failure)
main()
"""


@dataclass(frozen=True)
class RuntimeProbe:
    """Captured synthetic observations; never include real secrets or user media."""

    health_status: int
    failure_status: int | None
    failure_body: str
    recovery_status: int
    stdout: str
    stderr: str
    exception_sentinel: str
    query_sentinel: str
    child_stopped: bool


def probe_runtime(*, inject_failure: bool = False) -> RuntimeProbe:
    """Capture both streams without pipe deadlocks and always reap the owned child."""
    with socket.socket() as probe:
        probe.settimeout(0.5)
        if probe.connect_ex(("127.0.0.1", 8765)) == 0:
            raise RuntimeError("Smoke port already occupied; stop the existing service first.")
    exception_sentinel = f"SV_EXCEPTION_{uuid4().hex}"
    query_sentinel = f"SV_QUERY_{uuid4().hex}"
    env = os.environ.copy()
    env["SAFEVISION_PROBE_EXCEPTION"] = exception_sentinel
    command = (
        [sys.executable, "-c", FAILURE_PROBE]
        if inject_failure
        else [sys.executable, "-m", "safevision"]
    )
    opener = build_opener(ProxyHandler({}))
    failure_status: int | None = None
    failure_body = ""
    with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
        process = subprocess.Popen(command, env=env, stdout=stdout, stderr=stderr)
        try:
            deadline = time.monotonic() + 10
            while True:
                if process.poll() is not None:
                    raise RuntimeError("Server exited before becoming healthy.")
                try:
                    with opener.open("http://127.0.0.1:8765/health", timeout=0.5) as response:
                        health_status: int = response.status
                        if json.load(response) != {"status": "ok"}:
                            raise RuntimeError("Unexpected health contract.")
                    break
                except URLError:
                    if time.monotonic() >= deadline:
                        raise RuntimeError("Server startup deadline exceeded.") from None
                    time.sleep(0.05)
            if inject_failure:
                url = f"http://127.0.0.1:8765/__synthetic_failure?private={query_sentinel}"
                try:
                    with opener.open(url, timeout=2) as response:
                        failure_status = response.status
                        failure_body = response.read().decode("utf-8")
                except HTTPError as error:
                    with error:
                        failure_status = error.code
                        failure_body = error.read().decode("utf-8")
            with opener.open("http://127.0.0.1:8765/health", timeout=2) as response:
                recovery_status: int = response.status
                if json.load(response) != {"status": "ok"}:
                    raise RuntimeError("Unexpected recovery health contract.")
        finally:
            if process.poll() is None:
                process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
        stdout.seek(0)
        stderr.seek(0)
        return RuntimeProbe(
            health_status,
            failure_status,
            failure_body,
            recovery_status,
            stdout.read().decode("utf-8", errors="replace"),
            stderr.read().decode("utf-8", errors="replace"),
            exception_sentinel,
            query_sentinel,
            process.poll() is not None,
        )


def main() -> int:
    """Verify the documented health-only CLI; privacy regression runs in pytest."""
    result = probe_runtime()
    if result.health_status != 200 or result.recovery_status != 200 or not result.child_stopped:
        raise RuntimeError("Real server health/cleanup check failed.")
    print("Real loopback server /health and process cleanup: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
