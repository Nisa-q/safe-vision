"""Explicitly enabled, loopback-only authenticated research frame endpoints."""

import asyncio
import json
import secrets
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from typing import cast

import cv2
import numpy as np
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse, Response
from starlette.middleware.cors import CORSMiddleware
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from safevision.frame_protocol import MAX_MESSAGE, ProtocolError, decode_frame

FIXTURE_ORIGIN = "http://127.0.0.1:8767"


class ResearchIngress:
    """Bound HTTP request/response lifetimes, including slow bodies and sends."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app
        self.active = 0

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or not scope["path"].startswith("/v1/"):
            return await self.app(scope, receive, send)
        if self.active >= 2:
            response = JSONResponse(
                {"error": {"code": "BUSY"}}, status_code=429, headers={"cache-control": "no-store"}
            )
            return await response(scope, receive, send)
        self.active += 1

        async def no_store(message: Message) -> None:
            if message["type"] == "http.response.start":
                message["headers"] = list(message.get("headers", [])) + [
                    (b"cache-control", b"no-store")
                ]
            await send(message)

        try:
            await self.app(scope, receive, no_store)
        finally:
            self.active -= 1


@dataclass(frozen=True)
class ResearchConfig:
    token: str
    port: int = 8765
    ttl_seconds: float = 900


@dataclass
class Session:
    secret: str
    expires: float
    generation: int = 0
    last_frame: int = 0


def transform(data: bytes) -> bytes:
    header, pixels = decode_frame(data)
    start = time.perf_counter()
    array = np.frombuffer(pixels, dtype=np.uint8).reshape(header.height, header.width, 4)
    gray = cv2.cvtColor(array, cv2.COLOR_RGBA2GRAY)
    inverted = cv2.bitwise_not(gray)
    output = cv2.cvtColor(inverted, cv2.COLOR_GRAY2RGBA)
    return replace(header, kind=2, processing_ms=(time.perf_counter() - start) * 1000).encode(
        output.tobytes()
    )


class FrameEngine:
    def __init__(self, config: ResearchConfig) -> None:
        self.config = config
        self.expires = time.monotonic() + min(config.ttl_seconds, 900)
        self.sessions: dict[str, Session] = {}
        self.busy = False
        self.sockets = 0
        self.worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="research-frame")
        cv2.setNumThreads(1)

    def boundary(self, host: str | None, origin: str | None, query: bytes) -> None:
        if host != f"127.0.0.1:{self.config.port}" or origin != FIXTURE_ORIGIN or query:
            raise ProtocolError("ORIGIN_DENIED", 403)

    def authenticate(self, sid: str | None, bearer: str | None) -> Session:
        item = self.sessions.get(sid or "")
        if item is None or time.monotonic() >= min(item.expires, self.expires):
            raise ProtocolError("SESSION_UNAVAILABLE", 401)
        if bearer is None or not secrets.compare_digest(bearer, "Bearer " + item.secret):
            raise ProtocolError("AUTH_DENIED", 401)
        return item

    async def process(self, sid: str, item: Session, data: bytes) -> bytes:
        header, _ = decode_frame(data)
        if header.kind != 1 or header.session != sid or header.generation != item.generation:
            raise ProtocolError("STALE_GENERATION", 409)
        if header.frame <= item.last_frame:
            raise ProtocolError("STALE_FRAME", 409)
        item.last_frame = header.frame
        future = asyncio.get_running_loop().run_in_executor(self.worker, transform, data)
        future.add_done_callback(lambda _done: setattr(self, "busy", False))
        try:
            output = await asyncio.wait_for(asyncio.shield(future), 1)
        except TimeoutError as error:
            raise ProtocolError("PROCESS_TIMEOUT", 503) from error
        except Exception as error:
            raise ProtocolError("PROCESS_FAILED", 503) from error
        if self.sessions.get(sid) is not item or item.generation != header.generation:
            raise ProtocolError("STALE_GENERATION", 409)
        if time.monotonic() >= min(item.expires, self.expires):
            raise ProtocolError("SESSION_UNAVAILABLE", 401)
        return output

    def reserve(self) -> None:
        if self.busy:
            raise ProtocolError("BUSY", 429)
        self.busy = True


async def bounded_body(request: Request, limit: int) -> bytes:
    try:
        if int(request.headers.get("content-length", "0")) > limit:
            raise ProtocolError("TOO_LARGE", 413)
    except ValueError as error:
        raise ProtocolError("INVALID_LENGTH") from error
    result = bytearray()
    async for chunk in request.stream():
        if len(result) + len(chunk) > limit:
            raise ProtocolError("TOO_LARGE", 413)
        result.extend(chunk)
    return bytes(result)


async def control(request: Request, keys: set[str]) -> dict[str, object]:
    data = await asyncio.wait_for(bounded_body(request, 1024), 1)
    try:

        def unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
            result: dict[str, object] = {}
            for key, item in pairs:
                if key in result:
                    raise ValueError("DUPLICATE_KEY")
                result[key] = item
            return result

        value: object = json.loads(data, object_pairs_hook=unique)
    except (ValueError, UnicodeError) as error:
        raise ProtocolError("INVALID_CONTROL") from error
    if not isinstance(value, dict):
        raise ProtocolError("INVALID_CONTROL")
    record = cast(dict[str, object], value)
    if (
        set(record) != keys
        or type(record.get("protocol_version")) is not int
        or record.get("protocol_version") != 1
    ):
        raise ProtocolError("INVALID_CONTROL")
    return record


def install_transport(app: FastAPI, config: ResearchConfig) -> FrameEngine:
    engine = FrameEngine(config)
    app.add_middleware(ResearchIngress)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[FIXTURE_ORIGIN],
        allow_methods=["POST", "DELETE"],
        allow_headers=["authorization", "content-type", "x-safevision-session"],
        max_age=600,
    )

    @app.exception_handler(ProtocolError)
    async def protocol_error(_request: Request, error: ProtocolError) -> JSONResponse:
        return JSONResponse(status_code=error.status, content={"error": {"code": error.code}})

    def authorize(request: Request) -> tuple[str, Session]:
        engine.boundary(
            request.headers.get("host"),
            request.headers.get("origin"),
            request.scope["query_string"],
        )
        sid = request.headers.get("x-safevision-session", "")
        return sid, engine.authenticate(sid, request.headers.get("authorization"))

    @app.post("/v1/sessions")
    async def create_session(request: Request) -> dict[str, object]:
        engine.boundary(
            request.headers.get("host"),
            request.headers.get("origin"),
            request.scope["query_string"],
        )
        if time.monotonic() >= engine.expires or not secrets.compare_digest(
            request.headers.get("authorization", ""), "Bearer " + config.token
        ):
            raise ProtocolError("AUTH_DENIED", 401)
        await control(request, {"protocol_version"})
        engine.sessions = {k: v for k, v in engine.sessions.items() if v.expires > time.monotonic()}
        if len(engine.sessions) >= 2:
            raise ProtocolError("SESSION_LIMIT", 429)
        sid = secrets.token_hex(16)
        item = Session(secrets.token_urlsafe(32), min(time.monotonic() + 300, engine.expires))
        engine.sessions[sid] = item
        return {
            "protocol_version": 1,
            "session_id": sid,
            "session_token": item.secret,
            "max_width": 640,
            "max_height": 360,
            "max_inflight": 1,
            "protection_available": False,
        }

    @app.post("/v1/reset")
    async def reset(request: Request) -> dict[str, object]:
        _, item = authorize(request)
        value = await control(request, {"protocol_version", "generation"})
        generation = value["generation"]
        if (
            type(generation) is not int
            or not item.generation <= generation <= 0x7FFFFFFF
            or generation < 1
        ):
            raise ProtocolError("STALE_GENERATION", 409)
        if generation > item.generation:
            item.generation, item.last_frame = generation, 0
        return {"protocol_version": 1, "generation": generation}

    @app.delete("/v1/session")
    async def close(request: Request) -> Response:
        sid, _ = authorize(request)
        engine.sessions.pop(sid, None)
        return Response(status_code=204)

    @app.post("/v1/frame")
    async def frame(request: Request) -> Response:
        sid, item = authorize(request)
        if request.headers.get("content-type") != "application/octet-stream":
            raise ProtocolError("INVALID_CONTENT_TYPE", 415)
        engine.reserve()
        submitted = False
        try:
            data = await asyncio.wait_for(bounded_body(request, MAX_MESSAGE), 1)
            # Validate before worker admission; the worker callback retains the slot on timeout.
            header, _ = decode_frame(data)
            if (
                header.kind != 1
                or header.session != sid
                or header.generation != item.generation
                or header.frame <= item.last_frame
            ):
                raise ProtocolError("STALE_FRAME", 409)
            submitted = True
            output = await engine.process(sid, item, data)
            return Response(output, media_type="application/octet-stream")
        finally:
            if not submitted:
                engine.busy = False

    @app.websocket("/v1/frames")
    async def frames(socket: WebSocket) -> None:
        admitted = False
        try:
            engine.boundary(
                socket.headers.get("host"),
                socket.headers.get("origin"),
                socket.scope["query_string"],
            )
            protocols = [
                p.strip() for p in socket.headers.get("sec-websocket-protocol", "").split(",")
            ]
            if (
                len(protocols) != 3
                or protocols[0] != "safevision.v1"
                or not protocols[1].startswith("session.")
                or not protocols[2].startswith("bearer.")
            ):
                raise ProtocolError("AUTH_DENIED", 401)
            sid = protocols[1][8:]
            item = engine.authenticate(sid, "Bearer " + protocols[2][7:])
            if engine.sockets >= 2:
                raise ProtocolError("SESSION_LIMIT", 429)
            engine.sockets += 1
            admitted = True
            await socket.accept(subprotocol="safevision.v1")
            while True:
                data = await asyncio.wait_for(
                    socket.receive_bytes(), min(300, max(0.1, item.expires - time.monotonic()))
                )
                engine.authenticate(sid, "Bearer " + item.secret)
                if engine.busy:
                    await socket.send_json({"error": {"code": "BUSY"}})
                    continue
                engine.reserve()
                submitted = False
                try:
                    header, _ = decode_frame(data)
                    if (
                        header.kind != 1
                        or header.session != sid
                        or header.generation != item.generation
                        or header.frame <= item.last_frame
                    ):
                        raise ProtocolError("STALE_FRAME", 409)
                    submitted = True
                    output = await engine.process(sid, item, data)
                    await socket.send_bytes(output)
                except ProtocolError as error:
                    await socket.send_json({"error": {"code": error.code}})
                    if error.code != "BUSY":
                        await socket.close(code=1008)
                        return
                finally:
                    if not submitted:
                        engine.busy = False
        except ProtocolError, TimeoutError, ValueError, KeyError, TypeError:
            await socket.close(code=1008)
        except WebSocketDisconnect:
            pass
        finally:
            if admitted:
                engine.sockets -= 1

    return engine
