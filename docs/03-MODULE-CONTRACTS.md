# 03 — Modül sözleşmeleri ve protokol

WP02 targeted0.0.3 additive DOM snapshot: buildTag, outputState ve RUNNING'de
diagnostics, BLOCKED'de failureState (cleanup öncesi frozen). Son16 sabit event,
sayısal media/currentTime, visibility/focus, actualFrameAge/watchdogAge ayrımı ve
capture instance-lifetime counters içerir. Root pause/mute/neutral cleanup sonrasıdır;
frozen active/pending değeri halen çalışan capture anlamına gelmez. Session frames
Restart'ta sıfırlanır, callback sayaçları aynı instance ömrünü korur. Transport/wire
protokolü değildir. [Hedefli rapor](reports/M2-WP02-TARGETED-REVIEW.md).

WP02 yalnız yerel DOM araştırma sözleşmesi ekler: popup'ın top-frame ISOLATED script
injection'ı exact loopback allowlist ile sınırlıdır. Runtime kontrolü yalnız kendi
extension popup sender'ından SV_DEMO_STATUS/SV_DEMO_STOP kabul eder; tab sender ve
diğer mesaj reddedilir. Version1 aggregate snapshot phase/reason, sabit false
protectionAvailable, frame sayısı, native çözünürlük/CSS contain/DPR koordinatları
ve sınırlı CPU maliyeti içerir; kaynak URL/piksel taşımaz. Bu FastAPI/wire protokolü
değildir. Tek seçilmiş video → ayrı Canvas; source gizleme yalnız kontrollü fixture
deneyidir. [ADR012](adr/ADR-012-CONTROLLED-MV3-PLAYER.md).

M2-WP01 gerçek yerel capture sınırı: `VideoCapture` callback'i `CapturedFrame`
verir: generation, mediaTimeSeconds, timestampSource (mediaTime/currentTime),
width/height, paused, playbackRate, captureTimeMs, processingMs, RGBA ImageData.
Consumer senkron ve piksel tutmadan çalışır; transport/session/wire sözleşmesi
değildir. Seek generation ve callback epoch geçersiz işi reddeder; kaynak değişimi
ve hatalar temiz stop gerektirir. Sabit hata kodları kaynak URL/exception içeriği
taşımaz. Maksimum3840×2160 piksel; bir callback; kuyruk yok.
[ADR-011](adr/ADR-011-HTML5-CAPTURE-SPIKE.md). Aşağıdaki tam protokol hâlâ taslaktır.

Tasarım taslağı v1; M2/M3 ile gerçek schema, golden fixtures ve generated/validated types. Bu belge semantik kaynaktır; uygulama şemaları `schemas/` altında sürümlenir. Basit JSON kontrol mesajı + binary frame aday; Base64 prototip sadece benchmark karşılaştırması. WebSocket seçimi fizibiliteye bağlı; HTTP health/readiness adaydır. Değişen wire contract için protokol sürümü.

## Domain sözleşmeleri

| Tip | Zorunlu alanlar ve kurallar |
|---|---|
| FrameRef | session_id, generation_id, frame_id (generation içinde artan), media_timestamp_ms (media time), width,height, pixel_format/encoding; capture_monotonic zamanı ayrı |
| Frame | FrameRef + decoded pixel buffer; uint8 RGB/BGR açıkça belirlenir; boyut limitleri; mutability kuralı: paylaşılmış input değiştirilmez |
| Detection | class_id/taxonomy_version, confidence [0,1], bbox_xyxy (orijinal kare pixel, [x1,y1,x2,y2) sınırlar), model_ref, optional track_id |
| Mask | frame_ref, bbox/ROI offset, same image shape veya explicit ROI, binary bool/uint8; mask confidence; empty/invalid rejected |
| SceneResult | session/generation, covered_start_ms,end_ms (half-open), class/risk, confidence, model_ref, uncertainty; clip label ≠ doğrulanmış interval |
| Decision | action PASS/REMOVE/SKIP/BLOCK, reason_code, frame/interval ref, policy_version, model refs, optional mask/skip interval, validation status |
| ProcessedFrame | FrameRef, decision, output bytes/encoding only when approved, stage timings, quality status; BLOCK no raw payload |
| Error | machine code, retryable flag, safe message, request/session ID; no media bytes/secrets |

Coordinates transform inverse letterbox/resize before mask, check finite values, clipping and nonzero area. Class order belongs to manifest, canonical taxonomy mapped by adapter; unknown class treated as uncertainty. Confidence not calibrated probability by default. Clip timestamps and seek intervals use ms, `[start,end)`; wall-clock monotonic only for latency.

## Ports (semantic signatures)

```python
class ObjectDetector(Protocol):
    def detect(self, frame: Frame) -> list[Detection]: ...


class Segmenter(Protocol):
    def segment(self, frame: Frame, detections: list[Detection]) -> list[Mask]: ...


class Tracker(Protocol):
    def update(self, frame: Frame, detections: list[Detection]) -> list[Detection]: ...
    def reset(self) -> None: ...


class SceneAnalyzer(Protocol):
    def analyze(self, clip: Clip) -> SceneResult: ...


class ImageInpainter(Protocol):
    def inpaint(self, frame: Frame, mask: Mask) -> InpaintResult: ...


class VideoInpainter(Protocol):
    def inpaint_clip(self, clip: Clip, masks: list[Mask]) -> ClipResult: ...
```

Other ports: PolicyEngine.evaluate(context) -> Decision; OutputValidator.validate(frame, decision, evidence) -> ValidationResult; ModelProvider.load(spec) -> capability-specific adapter; MetricsSink.record(event) -> None. Types illustrative, actual implementation M2–M8. Image and video inpainting separated so single-frame methods need not fake future context. Ports synchronous compute in bounded worker; orchestration async. Model lifecycle load/warmup/close at composition root, no repeated per frame loads. Tracker and scene temporal state scoped to session/generation; reset on seek/discontinuity.

## Wire messages (candidate)

Handshake: client HELLO {protocol_version, extension_version, requested_capabilities, nonce}; server READY {accepted_version, session_id, model_versions, limits, capabilities}; authenticate per-session local token, origin validation. Unsupported version → close / block; never silently parse unknown version. GET /health returns minimal process status; readiness true only if required models/config ready. No token in URL or log. Use max bytes/width/height/inflight negotiated caps and validate before decode.

Example metadata for binary frame (illustrative, not live API):

```json
{"type":"FRAME","protocol_version":1,"session_id":"fixture-session","generation_id":2,"frame_id":17,"media_timestamp_ms":1033,"width":640,"height":360,"encoding":"jpeg","payload_bytes":12345}
```

Header/payload binding must be explicit: length-prefixed binary envelope or pair of messages with exact correlation (no ambiguous concurrent pair). Define max length, allowed encodings, endianness, malformed decode, timeout. Binary bytes not JSON. Reply RESULT {session_id,generation_id,frame_id,media_timestamp_ms, action, reason_code, policy_version, model_refs, validated, payload_bytes, timings_ms}. For SKIP include start/end and coverage; no payload on BLOCK/SKIP; PASS output must be exact approved frame. Other control: SEEK_RESET, RESET_ACK, PAUSE, RESUME, CANCEL, CLOSE, ERROR, PING/PONG. Seek reset acknowledged before new generation accepted. Reject unknown type, stale generation, unsupported versions, missing/invalid fields; log sanitized reason.

## State machine

| State | Event | Next / rule |
|---|---|---|
| INITIALIZING | backend ready + user consent + source concealed | BUFFERING |
| INITIALIZING | failure | BLOCKED or STOPPED (not protected) |
| BUFFERING | enough validated coverage & A/V ready | PLAYING |
| PLAYING | pause | PAUSED (only approved frame) |
| PAUSED | resume | BUFFERING / PLAYING after checks |
| PLAYING/PAUSED/BUFFERING | seek or source change | SEEKING; increment generation, flush |
| SEEKING | reset ack & new coverage | BUFFERING |
| any active | timeout/disconnect/uncertain risk/invalid output | BLOCKED; neutral display + audio mute |
| BLOCKED | verified safe interval and recovered | BUFFERING (or seek through SEEKING) |
| any | user stops | STOPPED, release buffers/capture/keys; explicit UI exit |

Cannot guarantee source concealment? Stop protected mode and state unsupported; never silently show raw content as protected. Explicit user exit is not protected playback; do not auto-exit on error. Audio timing and safe seek fallback verified at integration.

## Policy decision table (initial)

| Condition (precedence top to bottom) | Action |
|---|---|
| missing analysis, stale/session mismatch, timeout, incompatible model, unknown safety | BLOCK |
| severe scene risk & known end with approved resume point | SKIP |
| severe scene risk & unknown end | BLOCK + continue permitted analysis |
| localized disallowed object, valid mask and feasible inpainting | REMOVE then validate; on failure BLOCK or verified SKIP |
| no disallowed content in valid required analysis | PASS |
| ambiguous contextual/age category | policy threshold/uncertainty, default BLOCK for unsupported high risk |

Scene-level risk overrides successful object removal. Residual detector and mask/quality checks are heuristics, not proof of safety. Policy config versioned, thresholds calibrated validation only; no silent degrade to PASS for performance. Contract fixtures: empty detections, multiple overlapping boxes, NaN confidence, invalid mask, stale generation, malformed binary, disconnect, known/unknown interval, scene overrides object, timeout; test both Python and TS. Contract major change requires migration and compatibility test.
