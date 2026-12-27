"""Real local Python/OpenCV process and HTTP/WS; no browser/performance claim."""

from scripts.transport_benchmark import run_case, running_engine


def test_real_process_http_and_websocket_roundtrip() -> None:
    with running_engine() as (origin, token, process):
        for method in ("http", "websocket"):
            result = run_case(origin, token, process, method, 2, 2, 0.1, 20)
            assert result["completed"] == 2
            assert result["max_pending"] <= 1 and result["max_inflight"] == 1
            assert result["media_persistence"] is False
    assert not process.is_running()
