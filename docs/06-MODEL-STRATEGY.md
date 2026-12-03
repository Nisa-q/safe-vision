# 06 — Model stratejisi ve kabul

Özgün katkı yeni model icadı değildir; pretraining + fine-tuning, modüler adapter, güvenli karar, doğal tamamlama ve video performansı. Model ve kategori seçimi M1–M4/M7 verilerine bağlı. Model code/license/weights/data rights ayrı. Public repo AGPL şartlarını kendiliğinden karşılamaz. Aşağıdakiler aday, kurulmuş model değil.

| Görev | Adaylar | Karar yöntemi |
|---|---|---|
| Object detection | YOLOX Nano/Tiny, SSDLite (Torchvision), uygun lisanslı Ultralytics nano | F1/recall, small-object AP, CPU latency, export, rights |
| Segmentation | Hafif instance segmentation, MobileSAM benzeri promptable mask, bbox mask baseline | Mask IoU/Dice, latency, residual objects, context |
| Tracking | IoU/optical flow, ByteTrack | drift, ID continuity, new object miss, cost |
| Scene analysis | MobileNet feature + GRU/TCN, MoViNet, lightweight video classifiers; MOB/MMOB baselines | clip accuracy/PR, temporal coverage, CPU, domain shift |
| Image inpainting | OpenCV Telea/NS, LaMa pretrained | ROI vs full, PSNR/SSIM/LPIPS clean ref, perceptual artifact, latency |
| Video inpainting | ProPainter pretrained, online/streaming alternatives | temporal consistency, required future context, memory, license |
| OCR/logo | PaddleOCR, label/brand detector, synthetic permitted data | P2; context false positives |
| Runtime | PyTorch reference, ONNX Runtime CPU, OpenVINO; optional supported GPU | parity, throughput, RAM, compatibility |

No mandatory scratch training. Fine-tune detector and if necessary scene model in Colab; segmenter start pretrained, fine-tune only if labels/quality warrant; inpainting pretrained first, no huge retraining; tracking/OCR existing algorithms; deterministic policy no training. A small scratch ablation only if budget and research value. NudeNet ONNX candidate for feasibility only under ethical approval; not automatic policy or approved dataset. Do not use uncertain/sensitive media to test initial pipeline. Prepared COCO-type neutral object + synthetic clip for first integration.

## Candidate screening

1. Rights and reproducibility: official source, release/commit, code license, checkpoint license, distribution restrictions, input shape, classes, availability. Verify all model downloads hash; prefer safe format, do not execute arbitrary remote code/untrusted pickle.
2. Small deterministic smoke inference on safe fixture, output validation (schema, finite values, class mapping, coords), export support. Reference runtime vs optimized backend parity.
3. Train/fine-tune if necessary, validation PR curve, class-wise metrics, errors and domain coverage. For scene classification use time-labeled eval; clip-level labels only weak supervision, not precise intervals. Calibrate thresholds on validation (recall/precision tradeoff).
4. Measure on target CPU: model warm and cold, stage P50/P95, throughput, peak RAM, ROI/clip length. Shortlist by Pareto quality/speed; compare under same inputs/conditions. Safety gate not bypassed for speed. Test protected pipeline with representative negative and small/short-lived object.
5. Freeze model selection before test. Registry promotion review with evidence and known limitations; never automatically replace approved model on training completion.

## Registry lifecycle and artifact

TRAINED → CANDIDATE → VALIDATED → EXPORTED → PARITY_CHECKED → BENCHMARKED → APPROVED → RELEASED. REJECTED/DEPRECATED statuses. One active compatible model set in runtime config, last known good separate. `models/registry/<id>.json` public metadata only; `docs/models/` canonical model cards. Artifact in private Drive unless explicit distribution rights. Model format ONNX candidate; keep PyTorch checkpoint private and trusted; output version manifest references SHA.

Required metadata: model_id/version, task, architecture, upstream repo/commit/checkpoint hash and license, dataset/split version/hash, training config hash, training code commit, environment (framework/CUDA), run_id, class map/taxonomy, input shape/layout/dtype/color/normalization/letterbox, output schema, confidence/NMS thresholds, opset/provider compatibility, metrics per class, latency reference hardware, limitations, approval reviewer/date, artifact SHA256 and size. Validate checksum + schema + compatibility at startup; invalid model not ready; fallback previous safe compatible version or BLOCK. Model version independent from protocol, backend, extension release; release manifest binds exact combination.

## Acceptance gates

- Rights approved (including weights and any public distribution); provenance complete, validation/test separation and no leakage.
- Model adapter unit/contract/smoke tests, output shape and numerical validity. Export parity on fixed fixture/validation subset: tolerances per output and task metric deltas documented before test; not exact float equality. Quantization must be separately evaluated.
- Validation thresholds determined from baseline, e.g. precision .85, recall .90, F1 .85 provisional; use class-specific and rare-class results, not aggregate alone. Safety-related FN / temporal misses reported. If not met, reject or explicitly mark limited experimental model; do not claim approved protection.
- Target hardware runtime benchmark and bounded memory/queue; no unverified raw frames. Reproducible report and model card. Final test once locked for thesis. Model promotion PR references evidence and policy/threshold change. Rollback tested with valid previous artifact.

## M0-WP03 compatibility incelemesi

[Exact version/source matrix](ENVIRONMENT-COMPATIBILITY.md) metadata/doküman düzeyinde PyTorch/Torchvision/NumPy/OpenCV/ONNX/ORT/OpenVINO ve YOLOX/Ultralytics/MobileSAM/LaMa/ProPainter adaylarını inceler. Wheel bulunması model kabulü değildir; model/weight indirilmedi, final mimari seçilmedi. Legacy ortam, export/provider ve lisans riskleri actual task smoke ile sonraki paketlerde doğrulanacak.
