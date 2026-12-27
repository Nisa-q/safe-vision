"""Own synthetic RGBA contracts and authenticated bounded HTTP/WebSocket roundtrip."""

import json
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from safevision.api import create_app
from safevision.frame_protocol import HEADER, MAX_MESSAGE, FrameHeader, ProtocolError, decode_frame
from safevision.frame_transport import FIXTURE_ORIGIN, ResearchConfig, transform

TOKEN = "t" * 43
BASE = "http://127.0.0.1:8765"


def test_inflight_old_generation_rejected_and_backpressure_bounded(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from safevision import frame_transport

    entered, release = threading.Event(), threading.Event()
    original = frame_transport.transform

    def delayed(data: bytes) -> bytes:
        entered.set()
        release.wait(2)
        return original(data)

    monkeypatch.setattr(frame_transport, "transform", delayed)
    with TestClient(create_app(ResearchConfig(TOKEN)), base_url=BASE) as client:
        sid, auth = session(client)
        client.post("/v1/reset", json={"protocol_version": 1, "generation": 7}, headers=auth)
        with ThreadPoolExecutor(max_workers=1) as pool:
            pending = pool.submit(
                client.post,
                "/v1/frame",
                content=sample(sid),
                headers={**auth, "content-type": "application/octet-stream"},
            )
            assert entered.wait(1)
            try:
                assert (
                    client.post(
                        "/v1/reset", json={"protocol_version": 1, "generation": 8}, headers=auth
                    ).status_code
                    == 200
                )
                assert (
                    client.post(
                        "/v1/frame",
                        content=sample(sid, 8, 1),
                        headers={**auth, "content-type": "application/octet-stream"},
                    ).status_code
                    == 429
                )
            finally:
                release.set()
            old = pending.result()
            assert old.status_code == 409 and old.json() == {"error": {"code": "STALE_GENERATION"}}
        assert (
            client.post(
                "/v1/frame",
                content=sample(sid, 8, 1),
                headers={**auth, "content-type": "application/octet-stream"},
            ).status_code
            == 200
        )


def test_duplicate_control_and_processing_error_are_safe(monkeypatch: pytest.MonkeyPatch) -> None:
    from safevision import frame_transport

    def fail(_data: bytes) -> bytes:
        raise RuntimeError("private-frame-secret")

    monkeypatch.setattr(frame_transport, "transform", fail)
    with TestClient(create_app(ResearchConfig(TOKEN)), base_url=BASE) as client:
        assert (
            client.post(
                "/v1/sessions",
                content=b'{"protocol_version":1,"protocol_version":1}',
                headers={"origin": FIXTURE_ORIGIN, "authorization": "Bearer " + TOKEN},
            ).status_code
            == 400
        )
        sid, auth = session(client)
        client.post("/v1/reset", json={"protocol_version": 1, "generation": 7}, headers=auth)
        response = client.post(
            "/v1/frame",
            content=sample(sid),
            headers={**auth, "content-type": "application/octet-stream"},
        )
        assert response.status_code == 503 and response.json() == {
            "error": {"code": "PROCESS_FAILED"}
        }
        assert "private-frame-secret" not in response.text


def sample(session: str = "11" * 16, generation: int = 7, frame: int = 9) -> bytes:
    return FrameHeader(1, 1, session, generation, frame, 2, 2, 123.5, 120, 42).encode(
        bytes.fromhex("ff0000ff00ff00ff0000ffffffffffff")
    )


def test_shared_binary_contract_and_opencv_pixels() -> None:
    golden: dict[str, Any] = json.loads(Path("schemas/frame-v1.json").read_text())
    data = sample()
    assert HEADER.size == 72 and data.hex() == golden["wire_hex"]
    header, pixels = decode_frame(data)
    assert header.encode(pixels) == data
    output, processed = decode_frame(transform(data))
    assert replace(output, kind=1, processing_ms=0) == header
    assert processed.hex() == "b3b3b3ff696969ffe2e2e2ff000000ff"


@pytest.mark.parametrize("mutation", ["short", "version", "length", "huge", "nan", "zero"])
def test_malformed_contract_rejected(mutation: str) -> None:
    data = bytearray(sample())
    if mutation == "short":
        data = data[:71]
    if mutation == "version":
        data[4] = 2
    if mutation == "length":
        data.append(0)
    if mutation == "huge":
        data = bytearray(MAX_MESSAGE + 1)
    if mutation == "nan":
        data[36:44] = bytes.fromhex("7ff8000000000000")
    if mutation == "zero":
        data[32:34] = b"\0\0"
    with pytest.raises(ProtocolError):
        decode_frame(bytes(data))


def session(client: TestClient) -> tuple[str, dict[str, str]]:
    response = client.post(
        "/v1/sessions",
        json={"protocol_version": 1},
        headers={"origin": FIXTURE_ORIGIN, "authorization": "Bearer " + TOKEN},
    )
    assert response.status_code == 200
    value = response.json()
    return value["session_id"], {
        "origin": FIXTURE_ORIGIN,
        "authorization": "Bearer " + value["session_token"],
        "x-safevision-session": value["session_id"],
    }


def test_http_session_generation_replay_restart_and_close() -> None:
    with TestClient(create_app(ResearchConfig(TOKEN)), base_url=BASE) as client:
        sid, auth = session(client)
        body = sample(sid)
        assert (
            client.post(
                "/v1/frame",
                content=body,
                headers={**auth, "content-type": "application/octet-stream"},
            ).status_code
            == 409
        )
        assert (
            client.post(
                "/v1/reset", json={"protocol_version": 1, "generation": 7}, headers=auth
            ).status_code
            == 200
        )
        result = client.post(
            "/v1/frame", content=body, headers={**auth, "content-type": "application/octet-stream"}
        )
        assert result.status_code == 200 and decode_frame(result.content)[0].kind == 2
        assert (
            client.post(
                "/v1/frame",
                content=body,
                headers={**auth, "content-type": "application/octet-stream"},
            ).status_code
            == 409
        )
        assert (
            client.post(
                "/v1/reset", json={"protocol_version": 1, "generation": 7}, headers=auth
            ).status_code
            == 200
        )
        assert (
            client.post(
                "/v1/reset", json={"protocol_version": 1, "generation": 8}, headers=auth
            ).status_code
            == 200
        )
        assert (
            client.post(
                "/v1/frame",
                content=body,
                headers={**auth, "content-type": "application/octet-stream"},
            ).status_code
            == 409
        )
        assert (
            client.post(
                "/v1/frame",
                content=sample(sid, 8, 1),
                headers={**auth, "content-type": "application/octet-stream"},
            ).status_code
            == 200
        )
        assert client.delete("/v1/session", headers=auth).status_code == 204
        assert (
            client.post(
                "/v1/reset", json={"protocol_version": 1, "generation": 9}, headers=auth
            ).status_code
            == 401
        )


def test_websocket_binary_result_and_invalid_generation_closed() -> None:
    with TestClient(create_app(ResearchConfig(TOKEN)), base_url=BASE) as client:
        sid, auth = session(client)
        client.post("/v1/reset", json={"protocol_version": 1, "generation": 7}, headers=auth)
        protocols = ["safevision.v1", "session." + sid, "bearer." + auth["authorization"][7:]]
        with client.websocket_connect(
            "ws://127.0.0.1:8765/v1/frames",
            subprotocols=protocols,
            headers={"origin": FIXTURE_ORIGIN},
        ) as ws:
            ws.send_bytes(sample(sid))
            assert decode_frame(ws.receive_bytes())[0].frame == 9
            ws.send_bytes(sample(sid, 6))
            assert ws.receive_json() == {"error": {"code": "STALE_FRAME"}}


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"origin": "https://example.com"},
        {"origin": "null"},
        {"origin": FIXTURE_ORIGIN, "host": "evil.example"},
    ],
)
def test_origin_host_and_auth_denied(headers: dict[str, str]) -> None:
    with TestClient(create_app(ResearchConfig(TOKEN)), base_url=BASE) as client:
        result = client.post("/v1/sessions", json={"protocol_version": 1}, headers=headers)
        assert result.status_code in (400, 401, 403)
        assert TOKEN not in result.text


def test_limits_expiry_control_and_cors() -> None:
    with TestClient(create_app(ResearchConfig(TOKEN)), base_url=BASE) as client:
        auth = {"origin": FIXTURE_ORIGIN, "authorization": "Bearer " + TOKEN}
        assert (
            client.post(
                "/v1/sessions?token=forbidden", json={"protocol_version": 1}, headers=auth
            ).status_code
            == 403
        )
        assert (
            client.post("/v1/sessions", json={"protocol_version": True}, headers=auth).status_code
            == 400
        )
        session(client)
        session(client)
        assert (
            client.post("/v1/sessions", json={"protocol_version": 1}, headers=auth).status_code
            == 429
        )
        response = client.options(
            "/v1/frame",
            headers={
                "origin": FIXTURE_ORIGIN,
                "access-control-request-method": "POST",
                "access-control-request-headers": "authorization,content-type,x-safevision-session",
            },
        )
        assert (
            response.status_code == 200
            and response.headers["access-control-allow-origin"] == FIXTURE_ORIGIN
        )
        assert "access-control-allow-credentials" not in response.headers
    with TestClient(create_app(ResearchConfig(TOKEN, ttl_seconds=-1)), base_url=BASE) as client:
        assert (
            client.post("/v1/sessions", json={"protocol_version": 1}, headers=auth).status_code
            == 401
        )


def test_payload_cap_before_decode_and_slot_recovery() -> None:
    with TestClient(create_app(ResearchConfig(TOKEN)), base_url=BASE) as client:
        sid, auth = session(client)
        client.post("/v1/reset", json={"protocol_version": 1, "generation": 7}, headers=auth)
        response = client.post(
            "/v1/frame",
            content=b"x" * (MAX_MESSAGE + 1),
            headers={**auth, "content-type": "application/octet-stream"},
        )
        assert response.status_code == 413
        assert (
            client.post(
                "/v1/frame",
                content=sample(sid),
                headers={**auth, "content-type": "application/octet-stream"},
            ).status_code
            == 200
        )
