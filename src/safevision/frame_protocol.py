"""V1 bounded raw-RGBA research envelope. No codec, file, model or transport I/O."""

import math
import re
import struct
from dataclasses import dataclass

HEADER = struct.Struct("!4sBBBB16sIIHHddddI")
MAX_WIDTH, MAX_HEIGHT = 640, 360
MAX_PAYLOAD = MAX_WIDTH * MAX_HEIGHT * 4
MAX_MESSAGE = HEADER.size + MAX_PAYLOAD


class ProtocolError(Exception):
    def __init__(self, code: str, status: int = 400) -> None:
        super().__init__(code)
        self.code, self.status = code, status


@dataclass(frozen=True)
class FrameHeader:
    kind: int
    clock: int
    session: str
    generation: int
    frame: int
    width: int
    height: int
    media_ms: float
    source_ms: float
    capture_ms: float
    processing_ms: float = 0

    def validate(self) -> None:
        if self.kind not in (1, 2) or self.clock not in (1, 2):
            raise ProtocolError("INVALID_KIND")
        if not re.fullmatch(r"[0-9a-f]{32}", self.session):
            raise ProtocolError("INVALID_SESSION")
        if any(
            type(v) is not int or not 1 <= v <= 0x7FFFFFFF for v in (self.generation, self.frame)
        ):
            raise ProtocolError("INVALID_SEQUENCE")
        if not (1 <= self.width <= MAX_WIDTH and 1 <= self.height <= MAX_HEIGHT):
            raise ProtocolError("INVALID_DIMENSIONS")
        if any(
            not math.isfinite(v) or not 0 <= v <= 1e12
            for v in (self.media_ms, self.source_ms, self.capture_ms, self.processing_ms)
        ):
            raise ProtocolError("INVALID_TIME")
        if self.kind == 1 and self.processing_ms != 0:
            raise ProtocolError("INVALID_TIME")

    def encode(self, pixels: bytes) -> bytes:
        self.validate()
        if len(pixels) != self.width * self.height * 4:
            raise ProtocolError("INVALID_LENGTH")
        return (
            HEADER.pack(
                b"SVF1",
                1,
                self.kind,
                1,
                self.clock,
                bytes.fromhex(self.session),
                self.generation,
                self.frame,
                self.width,
                self.height,
                self.media_ms,
                self.source_ms,
                self.capture_ms,
                self.processing_ms,
                len(pixels),
            )
            + pixels
        )


def decode_frame(data: bytes) -> tuple[FrameHeader, bytes]:
    if not HEADER.size <= len(data) <= MAX_MESSAGE:
        raise ProtocolError("INVALID_LENGTH")
    (
        magic,
        version,
        kind,
        pixel_format,
        clock,
        sid,
        generation,
        frame,
        width,
        height,
        media,
        source,
        capture,
        processing,
        length,
    ) = HEADER.unpack_from(data)
    if magic != b"SVF1" or version != 1 or pixel_format != 1:
        raise ProtocolError("UNSUPPORTED_VERSION")
    header = FrameHeader(
        int(kind),
        int(clock),
        bytes(sid).hex(),
        int(generation),
        int(frame),
        int(width),
        int(height),
        float(media),
        float(source),
        float(capture),
        float(processing),
    )
    header.validate()
    if length != width * height * 4 or len(data) != HEADER.size + length:
        raise ProtocolError("INVALID_LENGTH")
    return header, data[HEADER.size :]
