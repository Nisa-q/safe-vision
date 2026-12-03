# Model card — <model-id> <version>

Status CANDIDATE / APPROVED / REJECTED / DEPRECATED. Task, intended use, out-of-scope, owner/date. Upstream architecture/repo/commit/checkpoint source & SHA, code/weight/data licenses, redistribution allowed? Evidence. Dataset/split/version/hash and taxonomy class map; training run ID, git commit, resolved config hash, seeds, hardware/framework/CUDA versions. Input layout/color/size/normalization, output schema, thresholds/NMS, coordinate inverse transform, ONNX opset/provider, artifact path alias/hash/bytes.

## Evaluation

Validation metrics per class (precision/recall/F1/mAP/IoU as applicable), sample size, threshold calibration and errors/domain shift; temporal boundaries if applicable. Final test only after lock; link independent report. Export parity fixture, tolerance and result; target CPU benchmark p50/p95, throughput/RAM, warm/cold. No made-up metrics; NOT RUN explicit. Comparison to prior candidate and reasons for change.

## Safety and acceptance

Known FP/FN, context and age limits, failure/missing model behavior, no protection guarantee. Rights check, contract/smoke tests, parity, hardware, metrics gate, safety invariants, compatibility set and rollback reference. Reviewer/date and approve/reject reason; registry status and promotion PR. No private links, raw images or weights in public card.
