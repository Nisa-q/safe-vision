"""Start and stop the real loopback server without retaining request logs."""

import json
import socket
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import ProxyHandler, build_opener


def main() -> int:
    """Verify the documented command and process health on its default endpoint."""
    with socket.socket() as probe:
        if probe.connect_ex(("127.0.0.1", 8765)) == 0:
            raise RuntimeError("Smoke port already occupied; stop the existing service first.")
    process = subprocess.Popen(
        [sys.executable, "-m", "safevision"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    opener = build_opener(ProxyHandler({}))
    try:
        for _ in range(50):
            if process.poll() is not None:
                raise RuntimeError("Server exited before becoming healthy.")
            try:
                with opener.open("http://127.0.0.1:8765/health", timeout=1) as response:
                    if response.status == 200 and json.load(response) == {"status": "ok"}:
                        print("Real loopback server /health: PASS")
                        return 0
            except URLError:
                time.sleep(0.1)
        raise RuntimeError("Server did not become healthy before the smoke deadline.")
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)


if __name__ == "__main__":
    raise SystemExit(main())
