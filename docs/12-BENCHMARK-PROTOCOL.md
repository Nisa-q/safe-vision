# 12 — Benchmark ve performans protokolü

Targeted M2 review ek kanıtı: [native Chrome](reports/evidence/M2-WP01-NATIVE-REVIEW-2026-12-26.json).
Yeni kontrollü Blob ile üçer koşu ve tek CC0 online orijinal1920×1080 dosyada
35 callback/30 metrik örneği. Online örnek penceresi898.7ms; sürdürülebilir
throughput/speedup veya başka platformlara genelleme yapılmaz. Önceki in-app
fixture hash'i farklıdır; iki koşu arasındaki fark optimizasyon kazancı sayılmaz.

M2-WP01 controlled capture micro-measurements now exist; no AI/E2E benchmark.
[Actual metrics and limits](reports/M2-WP01.md),
[JSON evidence](reports/evidence/M2-WP01-BROWSER-2026-12-26.json).
Three repeats per method, five warm-up callbacks, same in-memory Blob,320×180 VP8.
Callback FPS is distinct from unique decoded video throughput; rAF can reread pixels.
Power/GPU/RSS/thermal state unmeasured; no statistical or target-product performance claim.

Reference CPU Intel i5-1240P, RAM 16 GB per application; actual M0 inventory. Colab GPU for training and optional inference comparative experiments; do not conflate different hardware with algorithm gains. Report exact OS, CPU/GPU, threads, RAM/VRAM, power mode, versions, commit/model hash, resolution, codec, FPS, clip/source IDs (sanitized), warm-up, duration, concurrency and config. Same input/hardware across comparisons; no claims beyond tested environment.

## Measurements

| Metric | Definition |
|---|---|
| Stage latency | monotonic per-frame capture/encode/transport/decode/detect/segment/track/scene/inpaint/validate/render; queue wait separate |
| E2E latency | frame capture to approved display; measure on same clock or synchronized calibration, not subtract host clocks blindly |
| Throughput | processed frames / wall time; displayed approved unique FPS separately; incoming FPS and dropped/blocked count |
| Memory | process RSS peak/steady, GPU peak allocated/reserved when applicable; queue size and bytes |
| A/V drift | difference of audio media time and displayed video timestamp; P95/max, mute gaps |
| Exposure | annotated disallowed duration actually shown / total annotated disallowed duration; object frame and scene duration separate, include missed detections; overlapping intervals union; no denominator -> N/A |
| Overblocking | allowed time suppressed / total allowed time; unnecessary mask area and false positive intervention |
| Skip quality | temporal IoU, start/end absolute error, harmful duration not skipped, safe duration skipped |
| Quality | mask IoU/Dice; PSNR/SSIM/LPIPS only paired clean ref; real unpaired artifacts and temporal flicker |
| Stability | timeout/crash/stall counts, buffer underrun, restart, dropped old generation, blocked duration |

Measure P50/P95, mean, std, median; count, min/max when useful; sample size and uncertainty. Warm-up e.g. 20–50 frames before steady timing; cold load separately; same fixed clip/seed across methods, 3 repeats minimum candidate if feasible; note thermal throttling/background load. GPU timings synchronize where needed. Record raw metrics privately and aggregate public. Benchmark model-only vs end-to-end distinct. CI runner smoke not acceptance on target CPU. 30fps sustained requires ~33.3ms/frame effective throughput; buffer only absorbs jitter; measure real incoming and displayed FPS not claimed fps from model alone.

## Optimization order

Profile first; model load once + warmup; avoid unnecessary copies/encoding; bound queues and backpressure; compare lightweight candidate; ONNX vs PyTorch, CPU vs OpenVINO, FP32 vs INT8 after calibration train/val; ROI crop/padding and composite; resolution 320/416/640; tracking/detection interval; scene sampling/scheduler; buffer 0.5/1/2s candidate. Change one variable or controlled factorial; each compare quality/recall/exposure as well as speed. No unchecked display to increase FPS. Quantization parity and rare class recall required. Log latency of model and overall, report trade-off Pareto.

Initial working targets CPU 5 fps baseline, 10–15 optimized, 24–30 ideal; not promise. Set measurable final gates after M2/M3, before test set access. At least one safe controlled prototype plus actual online feasibility. If sustained rate insufficient, block/hold/pause explicitly and report non-real-time; optional GPU comparison, no covert cloud routing.

## Report structure

Use [benchmark template](benchmarks/TEMPLATE.md); baseline and variant with identical inputs, timestamped run IDs, config hashes, table of results and differences; notes on failure/exposure, raw artifact location safe relative refs, reproduction steps. Keep negative results. No synthetic metrics presented as measured.
