"""Real loopback processes, own RGBA frames, bounded producer; aggregate-only output."""

import argparse
import json
import math
import platform
import queue
import socket
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Generator
from contextlib import ExitStack, contextmanager
from pathlib import Path
from typing import Any

import httpx2 as httpx
import psutil
from websockets.sync.client import connect
from websockets.typing import Origin, Subprotocol

from safevision.frame_protocol import MAX_MESSAGE, FrameHeader, decode_frame
from safevision.frame_transport import FIXTURE_ORIGIN

ROOT = Path(__file__).resolve().parents[1]


def percentile(values: list[float], fraction: float) -> float | None:
    return sorted(values)[max(0, math.ceil(len(values) * fraction) - 1)] if values else None


@contextmanager
def running_engine() -> Generator[tuple[str, str, psutil.Process]]:
    (ROOT / ".tools").mkdir(exist_ok=True)
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    with tempfile.TemporaryDirectory(prefix="wp03-", dir=ROOT / ".tools") as scratch:
        config_path = Path(scratch) / "engine-bootstrap.json"
        child = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "safevision",
                "--port",
                str(port),
                "--research-bootstrap",
                str(config_path),
            ],
            cwd=ROOT,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        owner = psutil.Process(child.pid)
        descendants: list[psutil.Process] = []
        origin = f"http://127.0.0.1:{port}"
        try:
            with httpx.Client(timeout=1, trust_env=False) as http:
                deadline = time.monotonic() + 15
                while True:
                    try:
                        if http.get(origin + "/health").status_code == 200:
                            break
                    except httpx.HTTPError:
                        pass
                    if child.poll() is not None or time.monotonic() > deadline:
                        raise RuntimeError("ENGINE_START_FAILED")
                    time.sleep(0.05)
            config = json.loads(config_path.read_text())
            # Windows venv python.exe is a redirector, not the process running Uvicorn.
            descendants = owner.children(recursive=True)
            engines = [
                p for p in descendants if "safevision" in p.cmdline() and str(port) in p.cmdline()
            ]
            if len(engines) > 1:
                raise RuntimeError("AMBIGUOUS_ENGINE_PROCESS")
            engine = engines[0] if engines else owner
            yield origin, config["token"], engine
        finally:
            if owner.is_running():
                descendants = owner.children(recursive=True)
            for process in reversed(descendants):
                try:
                    process.terminate()
                    process.wait(timeout=5)
                except psutil.NoSuchProcess:
                    pass
            child.terminate()
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait(timeout=5)


def run_case(
    origin: str,
    token: str,
    process: psutil.Process,
    method: str,
    width: int,
    height: int,
    seconds: float,
    rate: float,
    burst: bool = False,
) -> dict[str, Any]:
    with (
        httpx.Client(
            base_url=origin, headers={"origin": FIXTURE_ORIGIN}, timeout=2, trust_env=False
        ) as http,
        ExitStack() as sockets,
    ):
        ready = http.post(
            "/v1/sessions",
            json={"protocol_version": 1},
            headers={"authorization": "Bearer " + token},
        )
        ready.raise_for_status()
        session = ready.json()
        sid = session["session_id"]
        auth = {"authorization": "Bearer " + session["session_token"], "x-safevision-session": sid}
        http.post(
            "/v1/reset", json={"protocol_version": 1, "generation": 1}, headers=auth
        ).raise_for_status()
        ws = (
            sockets.enter_context(
                connect(
                    origin.replace("http:", "ws:") + "/v1/frames",
                    origin=Origin(FIXTURE_ORIGIN),
                    subprotocols=[
                        Subprotocol("safevision.v1"),
                        Subprotocol("session." + sid),
                        Subprotocol("bearer." + session["session_token"]),
                    ],
                    compression=None,
                    max_size=MAX_MESSAGE,
                    max_queue=1,
                )
            )
            if method == "websocket"
            else None
        )
        pixels = bytes([255, 0, 0, 255]) * (width * height)
        sequence = 0

        def exchange(stamp: float) -> tuple[float, float]:
            nonlocal sequence
            sequence += 1
            request = FrameHeader(
                1,
                1,
                sid,
                1,
                sequence,
                width,
                height,
                sequence / rate * 1000,
                sequence / rate * 1000,
                stamp * 1000,
            )
            payload = request.encode(pixels)
            if ws is None:
                response = http.post(
                    "/v1/frame",
                    content=payload,
                    headers={**auth, "content-type": "application/octet-stream"},
                )
                response.raise_for_status()
                data = response.content
            else:
                ws.send(payload)
                received = ws.recv(timeout=2)
                if not isinstance(received, bytes):
                    raise RuntimeError("INVALID_WS_RESULT")
                data = received
            header, output = decode_frame(data)
            if (
                header.kind != 2
                or header.session != sid
                or header.generation != 1
                or header.frame != sequence
                or header.capture_ms != stamp * 1000
                or output[:4] != bytes([179, 179, 179, 255])
            ):
                raise RuntimeError("INVALID_RESULT")
            return (time.perf_counter() - stamp) * 1000, header.processing_ms

        for _ in range(10):
            exchange(time.perf_counter())
        pending: queue.Queue[float] = queue.Queue(maxsize=1)
        done, sampling_done = threading.Event(), threading.Event()
        latencies: list[float] = []
        processing: list[float] = []
        errors: list[str] = []
        counters = {"offered": 0, "dropped": 0, "max_pending": 0}
        memory: list[int] = []

        def sampler() -> None:
            while not sampling_done.wait(0.01):
                memory.append(process.memory_info().rss)

        def consumer() -> None:
            try:
                while not done.is_set() or not pending.empty():
                    try:
                        stamp = pending.get(timeout=0.05)
                    except queue.Empty:
                        continue
                    latency, cost = exchange(stamp)
                    latencies.append(latency)
                    processing.append(cost)
            except Exception:
                errors.append("ROUNDTRIP_FAILED")

        cpu_start = sum(process.cpu_times()[:2])
        client_start = time.process_time()
        baseline_rss = process.memory_info().rss
        start = time.perf_counter()
        reader = threading.Thread(target=consumer)
        monitor = threading.Thread(target=sampler)
        reader.start()
        monitor.start()
        count = 200 if burst else max(1, round(seconds * rate))
        for index in range(count):
            if not burst:
                time.sleep(max(0, start + index / rate - time.perf_counter()))
            stamp = time.perf_counter()
            counters["offered"] += 1
            try:
                pending.put_nowait(stamp)
            except queue.Full:
                try:
                    pending.get_nowait()
                    counters["dropped"] += 1
                except queue.Empty:
                    pass
                pending.put_nowait(stamp)
            counters["max_pending"] = max(counters["max_pending"], pending.qsize())
        done.set()
        reader.join(timeout=max(10, seconds + 5))
        sampling_done.set()
        monitor.join(timeout=2)
        elapsed = time.perf_counter() - start
        if reader.is_alive() or errors:
            raise RuntimeError("ROUNDTRIP_FAILED")
        cpu = (sum(process.cpu_times()[:2]) - cpu_start) / elapsed * 100
        client_cpu = (time.process_time() - client_start) / elapsed * 100
        if ws:
            ws.close()
        http.delete("/v1/session", headers=auth).raise_for_status()
        return {
            "method": method,
            "width": width,
            "height": height,
            "rate_target": rate,
            "burst": burst,
            "duration_seconds": elapsed,
            **counters,
            "completed": len(latencies),
            "fps": len(latencies) / elapsed,
            "latency_p50_ms": percentile(latencies, 0.5),
            "latency_p95_ms": percentile(latencies, 0.95),
            "backend_processing_p50_ms": percentile(processing, 0.5),
            "backend_processing_p95_ms": percentile(processing, 0.95),
            "backend_cpu_percent_one_core": cpu,
            "benchmark_client_cpu_percent_one_core": client_cpu,
            "backend_rss_baseline_mib": baseline_rss / 1048576,
            "backend_rss_peak_mib": max(memory + [baseline_rss]) / 1048576,
            "max_inflight": 1,
            "source": "own constant red RGBA; OpenCV gray-invert verified",
            "media_persistence": False,
        }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=10)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not 0.1 <= args.seconds <= 60 or not 1 <= args.repeats <= 5:
        parser.error("Invalid bounded benchmark")
    runs: list[dict[str, Any]] = []
    with running_engine() as (origin, token, process):
        for width, height in [(320, 180), (640, 360)]:
            for repetition in range(args.repeats):
                for method in ["http", "websocket"]:
                    value = run_case(
                        origin, token, process, method, width, height, args.seconds, 20
                    )
                    value["repetition"] = repetition + 1
                    runs.append(value)
        for method in ["http", "websocket"]:
            runs.append(run_case(origin, token, process, method, 320, 180, 0.1, 20, burst=True))
    result = {
        "benchmark_version": 2,
        "engine_process_selection": "actual Uvicorn child if Windows venv redirector; otherwise direct child",
        "kind": "real loopback processes; synthetic frames, not native browser proof",
        "opencv_threads": 1,
        "platform": platform.system(),
        "logical_cpus": psutil.cpu_count(),
        "source_head": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "cpu_definition": "process user+system delta / wall seconds;100%=one logical core",
        "rss_sampling_ms": 10,
        "runs": runs,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"runs": len(runs), "status": "PASS", "media_persistence": False}))


if __name__ == "__main__":
    main()
