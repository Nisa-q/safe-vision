# 02 — Sistem mimarisi

Güncel WP03/0.0.4 araştırma yolu: açık popup → ISOLATED capture → tek inflight ve
latest pending1 → binary HTTP veya WS → tek local OpenCV worker → doğrulanmış
session/gen/timestamp sonucu → ayrı Canvas. Health-only varsayılanı korunur;
engine explicit private bootstrap ile açılır. [ADR013](adr/ADR-013-LOCAL-BINARY-FRAME-TRANSPORT.md)
wire/bounds/clock/güvenlik kararının kaynağıdır. Model/AI/audio routing yok.
Aşağıdaki no-transport ifadeleri WP02 tarihsel uygulamasıdır; genel pipeline plan.

2026-12-27 güncel uygulama: M2-WP02, kabul edilmiş VideoCapture modülünü değiştirmeden
popup kullanıcı eylemi → activeTab/scripting → isolated controlled-entry → seçilmiş
HTMLVideoElement → tek senkron deterministik transform → ayrı Canvas yolunu ekler.
Yalnız kendi loopback fixture'ı; background/offscreen/tabCapture/transport yok.
0.0.2 manifest izinleri activeTab/scripting; aşağıdaki sıfır izin kaydı WP01 tarihidir.
[ADR012](adr/ADR-012-CONTROLLED-MV3-PLAYER.md), [teslim](reports/M2-WP02.md).

2026-12-26 uygulama farkı: [M2-WP01](reports/M2-WP01.md) bağımsız TS HTML5
capture modülü ve ayrı araştırma sayfası ekler. Popup/manifest sıfır izinli kalır;
content script, transport ve korumalı output yoktur. Yalnız kontrollü light-DOM
video ve CORS hata davranışı gerçek browser'da kanıtlandı; tam pipeline hâlâ plan.
[ADR-011](adr/ADR-011-HTML5-CAPTURE-SPIKE.md).

Durum: M0 health-only API ve bağımsız durum popup’ı uygulanmıştır; aşağıdaki tam pipeline hedef tasarımdır, mevcut kod değildir. Karar değişimi ADR ile. Amaç tek geliştiriciye uygun modüler monolit, bağımsız tarayıcı eklentisi ve ayrılmış ML eğitim akışı. Bir modülün sorumluluğu değişmediğinde diğer modülleri yeniden yazmamak; yeni model eklerken adapter/config/test ile sınırlı değişiklik. Tek Python dağıtımı bağımsız PyPI paketleri zorunluluğunu kaldırır. Ağır framework ve boş iskelet yok.

## Sistem bağlamı

```mermaid
flowchart LR
    V[Çevrim içi video] --> E[MV3 extension: capture + player]
    E <-->|Sürümlü yerel protokol| B[Python local runtime]
    B --> D[Detector / Scene analyzer]
    D --> T[Mask / tracking]
    T --> P[Policy engine]
    P --> I[Remove / Skip / Block / Pass]
    I --> G[Output safety gate]
    G --> E
    GH[GitHub: code + config] --> C[Colab GPU: train + evaluate]
    DR[Private Drive: approved data] --> C
    C --> DR
    DR --> M[Approved model artifact + manifest]
    M --> B
```

Online playback sırasında Drive/Colab bağımlılığı yok; indirilen onaylı model dosyası yerel diskten yüklenir. Eğitim verileri ve kullanıcı video akışı ayrı güvenlik alanlarıdır. AI modeli sonucu bildirir; deterministik politika karar verir; oynatıcı kararı uygular. Browser kendi session ve generation doğrulamasını yapar. Hata halinde iki tarafta fail-closed. Model doğruluğu mutlak güvenlik değildir.

## Katmanlar ve sınırlar

| Bölüm | Sorumluluk | Bağımlılık |
|---|---|---|
| domain | Frame kimliği, tespit, maske, zaman aralığı, karar, hata türleri | stdlib, gerekirse hafif temel veri tipleri |
| ports | Detector, Segmenter, Tracker, SceneAnalyzer, Inpainter, ModelProvider, MetricsSink, OutputValidator protokolleri | domain |
| policy | Deterministik karar tablosu, kategori politikası ve eşikler | domain/ports, model framework yok |
| safety | Çıkış ve session invariants, risk ve kalite değerlendirmesi | domain/ports |
| application/pipeline | Use case, scheduler, buffer, lifecycle, karar orkestrasyonu | domain/ports/policy/safety |
| adapters | ONNX/PyTorch/OpenCV/diğer somut uygulamalar, ölçüm ve dosya sağlayıcıları | ports/domain + harici lib |
| runtime/bootstrap | Model yükleme, provider seçme, constructor injection, config | somut adapter + application |
| api | FastAPI route/WebSocket framing, validation, auth | application; core API'yi import etmez |
| observability | yapılandırılmış log, stage timing, ölçüm sink | ports/domain; ham veri kaydı yok |
| extension | capture/transport/player/popup/background/offscreen, UI state | sadece sürümlü protokol |
| ml | dataset prep, train/eval/export, notebook | gerektiğinde ortak şema; runtime training'i import etmez |

Domain ve policy FastAPI/PyTorch/Chrome bilmez. Model adapter'ları arası doğrudan bağımlılık yok; pipeline çağırır. Somut bileşenler bootstrap'ta bağlanır. Python `Protocol`/dataclass, sınırda Pydantic; görüntü tamponu için NumPy kullanımı gerekiyorsa hafif sınır olarak belgeleyin, büyük piksel payload'u JSON'a çevirmeyin. TypeScript schema validation; ortak golden mesaj fixture. Import Linter veya sade import testleri; TS lint sınırları gerektiğinde. İnce katmanlar tek dosyada kalabilir, yalnız gerçekten gereken modüller ayrılır.

## Hedef repository ağacı (aşamalı; tamamı uygulanmış değildir)

```text
safe-vision/
├── .github/ (workflows/, ISSUE_TEMPLATE/, dependabot.yml, CODEOWNERS*, PR template)
├── apps/extension/ (public/manifest.json, src/, tests/, package.json, package-lock.json)
│   └── src/ (background/, content/, offscreen/, capture/, transport/, player/, popup/, settings/)
├── src/safevision/
│   ├── domain/  ports/  application/  pipeline/  policy/  safety/
│   ├── adapters/ (detection/, segmentation/, scene_analysis/, tracking/, inpainting/, inference/)
│   ├── runtime/  api/  observability/  bootstrap.py
├── ml/ (datasets/, preprocessing/, training/, evaluation/, export/, notebooks/)
│   └── training/ (detection/, segmentation/, scene_analysis/)
├── configs/ (datasets/, training/, models/, runtime/, policies/)
├── schemas/ (protocol/, dataset/, model/)
├── data/ (registry/, manifests/; local raw/cache ignored)
├── models/ (registry/, cards/ metadata or links; weights ignored)
├── tests/ (unit/, integration/, contract/, architecture/, security/, regression/, e2e/, fixtures/)
├── benchmarks/  scripts/  docs/
├── pyproject.toml  uv.lock  .gitignore  .env.example  .editorconfig
└── README.md  AGENTS.md  CHANGELOG.md  CONTRIBUTING.md  SECURITY.md
```

`CODEOWNERS` only if valid account/maintainer known, no invented owner. Root LICENSE and CITATION.cff after owner/license approved. `experiments/` code/aggregate output only if needed; raw run output in Drive. Canonical human model cards under docs/models, registry points there; avoid duplicates. Root pyproject single distribution; ML deps separate optional group/extra or separately locked training environment if CUDA/Colab compatibility needs it; runtime minimal. No install of CUDA training libs in normal CPU CI. Backend lives in `src/safevision/api`, not duplicate `apps/local-server`. Older `packages/*` layout superseded by this proposal. M0 initial tree only actual needed files.

## Video pipeline and resources

1. Session handshake + capability negotiation, initial source hidden/muted in controlled playback mode. Identify video element and media timeline. Capture safe test source. No protected-content bypass.
2. Timestamped frame goes through bounded queue (per session, initially one active session); optional clip accumulator for scene detection. Receiver validates shape, limits, monotonicity. CPU inference must not block asyncio event loop: bounded executor/worker, thread count chosen by profiling, no unbounded task spawn. Model loaded once, warmup before ready; no unnecessary process duplication. Process isolation only if profiling or fault isolation warrants it.
3. Object detector and temporal analyzer schedule by policy; segmentation/tracking for region; validate mask; policy chooses intervention. If model unavailable or result stale, block. Tracking cannot guarantee new object absence; sample rate risk measured. Keep frame metadata and masks only in bounded memory.
4. REMOVE uses ROI where valid, pad context, map mask correctly, composite outside unchanged, check artifacts/residual content. Scene risk overrides remove. SKIP only known interval + safe resume verified; otherwise BLOCK while analyze. PASS only valid analyzed coverage. No blind fixed seek.
5. Output safety gate checks session/generation/frame ID, media timestamp, completeness and decision; send result. Browser checks again; discard stale/out-of-order results; audio muted/paused as needed. Scheduler backpressure, watchdog, cancellation, seek reset, teardown/free memory. No raw frame fallback on errors.

### Capture feasibility and limitations

M2 tests in sequence: same-origin controlled HTML5 page `requestVideoFrameCallback` + Canvas; permitted real online playback; if CORS/tainted canvas prevents read, user-gesture `chrome.tabCapture` with offscreen document/service worker lifecycle, crop correct video region (DPR, resize, fullscreen), independent output view preventing capture recursion. TabCapture may see raw tab, may have audio routing implications; verify concealment before child-safe claim. No circumvent CORS/DRM, no scraping forbidden media. Alternate local/within-browser/remote processing options compare quality/privacy/hardware; local-first baseline. Unverified platform is unsupported; no fake demonstration.

### Timing and fallback

30fps incoming means ~33.3 ms/frame sustained; extra initial buffer covers jitter only, not sustained deficit. Bound by frames/bytes/time, e.g. provisional 0.5–2 s and explicit upper cap set from benchmark. Drop policy cannot silently display unchecked frames; use hold approved frame for brief period or neutral blocked display, mute audio, then recover. Live stream cannot seek future; no future assumptions. VOD forward analysis only if lawful accessible media and actual coverage; otherwise conceal while scanning or pause. A/V sync follows media timestamps not wall clock. During seek, generation increments, pending work canceled, buffers flushed, resync before display. Capture raw source may require user activation; document permissions and do not present unsafe prototype as child protection.

## Extension distribution

MV3 minimal permission, host scope per supported site, local bundled code (no remote executable code), content script isolated world, service worker lifecycle/offscreen if needed. Popup state not source of truth; session controller manages lifecycle. User opt-in for capture, visible indicator; distinguish protection active/degraded/unavailable. Controlled player is only output while protected mode active. Native Messaging alternative only if WebSocket origin/security/installation fails; decide via ADR. No automatic cloud inference.

## Uygulanan M0 sınırı

Tek Python dağıtımı `src/safevision`, health route `api.py`, loopback başlatıcı `__main__.py`. Bağımsız TS popup `apps/extension`; domain/ports/training veya video pipeline dosyaları henüz yok. [ADR-006](adr/ADR-006-FOUNDATION-TOOLCHAIN.md).
