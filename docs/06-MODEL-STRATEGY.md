# 06 — Model stratejisi ve kabul

## Latest user direction and PROPOSED candidates

Age7-12; cigarette instance segmentation/inpainting and physical violence/fight
skip research. Full active-smoking concealment not claimed. Open-source/commercial
release undecided; modular adapters preferred with separate code/checkpoint/data
rights. [Proposed table, stages and metrics](datasets/M1-WP03-RIGHTS-AND-RESEARCH-DECISIONS.md)
supersedes older generic emphasis: SAM2.1 Tiny offline only, RTMDet-Ins-tiny priority,
YOLO26n-seg/YOLO11n-seg alternatives, MobileNetV3+GRU/MoViNet,
Telea/LaMa/ProPainter, ORT/OpenVINO. None installed/selected.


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

## Gelecek araştırma alternatifleri — PROPOSED, uygulanmadı

Kullanıcıyla değerlendirilen aşağıdaki alternatifler kesin mimari/model kararı değildir.
Yalnız yetkili M1/M4/M7 deney paketlerinde, veri/annotation/code/weight/derived-model
hakları, etik ve kategori kararı sonrasında değerlendirilecek; bu WP01 eğitimi veya
implementasyonu başlatmaz. Ayrıntılı giriş/kanıt kuyruğu:
[verification queue](research/VERIFICATION-QUEUE.md#gelecek-m1m4m7-deney-kuyruğu--proposed).

| Aşama | Araştırma alternatifi ve karşılaştırma | Ön koşul / beklenen kanıt |
|---|---|---|
| M1 annotation planı; M4 object deneyi | Offline SAM ile bbox→mask aday annotation üretimi + insan kalite kontrolü; runtime'da SAM çalıştırmayan hafif instance segmentation alternatifi | Bbox, mask ve türetilmiş annotation hakları ayrı; küçük nesne/kenar/örtüşme QC, provenance ve sürümlü annotation. Üretilen maskeler otomatik ground truth değildir; bağımsız insan maskeleriyle değerlendirme |
| M4 object baseline; M7 temporal karşılaştırma | Ayrı object segmentation + temporal event detection baseline ile shared-backbone multi-task learning | Eşleştirilmiş/grouped split, frame/pixel ve zaman etiketleri, ortak değerlendirme protokolü. Önce ayrı baseline; paylaşımın kalite/maliyet ve negative transfer etkisini ölçmeden backbone kararı yok |
| M1 etiket kapsam audit; M4/M7 fine-tuning deneyi | Incremental fine-tuning versus joint fine-tuning | Eski “negatifler” yeni sınıflar için bilinmeyen/etiketsiz olabilir: re-annotation bütçesi ve kapsam kontrolü; yanlış background etiketi üretme. Aynı grouped holdout üzerinde eski/yeni sınıf metrikleri ve catastrophic forgetting değerlendirmesi |

Deney planında mask IoU/Dice, small-object recall/AP ve temporal coverage görev bazında
raporlanacak; uygulanmayan metrik N/A gerekçesiyle ayrılacak. Aynı donanım, input,
resolution/clip length, split ve bütçeyle latency P50/P95, FPS, CPU, peak RAM ve
eğitim maliyeti (GPU türü/süre, run sayısı ve varsa gerçek ücret) karşılaştırılacak.
Offline annotation/QC maliyeti ile runtime inference maliyeti ayrı kaydedilecek.
Eski sınıf performans değişimi unutma ölçütüdür; aynı frozen holdout korunacak,
test üzerinde tuning yapılmayacak. Hiçbir sayı henüz ölçülmedi; model/weight seçilmedi.
