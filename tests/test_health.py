"""Health, host boundary, and sanitized error integration checks."""

from fastapi import FastAPI
from fastapi.testclient import TestClient
from pytest import LogCaptureFixture

from safevision.api import app, unexpected_error
from scripts.smoke_health import probe_runtime


def test_health_is_liveness_only() -> None:
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert "access-control-allow-origin" not in response.headers


def test_unknown_host_rejected() -> None:
    with TestClient(app) as client:
        assert client.get("/health", headers={"host": "attacker.example"}).status_code == 400


def test_no_media_or_readiness_endpoint() -> None:
    with TestClient(app) as client:
        for path in ("/ready", "/inference", "/docs", "/openapi.json", "/__synthetic_failure"):
            assert client.get(path).status_code == 404


def test_handler_response_and_application_event_are_sanitized(caplog: LogCaptureFixture) -> None:
    failing_app = FastAPI()
    failing_app.add_exception_handler(Exception, unexpected_error)

    @failing_app.get("/failure")
    async def failure() -> None:
        raise RuntimeError("private-sensitive-detail")

    with TestClient(failing_app, raise_server_exceptions=False) as client:
        response = client.get("/failure?private=secret")
    assert response.status_code == 500
    assert response.json() == {"error": {"code": "INTERNAL_ERROR"}}
    assert "private-sensitive-detail" not in caplog.text


def test_real_runtime_exception_privacy_and_recovery() -> None:
    result = probe_runtime(inject_failure=True)
    assert result.health_status == 200
    assert result.failure_status == 500
    assert result.failure_body == '{"error":{"code":"INTERNAL_ERROR"}}'
    for sentinel in (result.exception_sentinel, result.query_sentinel):
        assert sentinel not in result.failure_body
        assert sentinel not in result.stdout
        assert sentinel not in result.stderr
    assert 'ERROR:    {"event":"request_failed","code":"INTERNAL_ERROR"}' in result.stderr
    assert 'ERROR:    {"event":"runtime_exception","code":"INTERNAL_ERROR"}' in result.stderr
    assert "Application startup complete." in result.stderr
    assert "Traceback" not in result.stderr
    assert result.recovery_status == 200
    assert result.child_stopped
