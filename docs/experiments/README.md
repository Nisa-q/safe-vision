# Deney planı

No runs yet. Experiment IDs below are candidate matrix, not mandatory exhaustive grid. Baseline and one-variable comparisons first; budget/rights gate; report negative results. All experiments use [template](TEMPLATE.md), [methodology](../14-RESEARCH-METHODOLOGY.md), [benchmark](../12-BENCHMARK-PROTOCOL.md). Run artifacts Drive, sanitized aggregate report here.

| ID | Question / variants | Metric / milestone |
|---|---|---|
| E00 | controlled capture vs actual online vs tabCapture | access/latency/concealment M2 |
| E01 | neutral detector + bbox mask + Telea/NS | latency/quality baseline M3 |
| E02 | Nano/Tiny vs SSDLite/other | PR/F1/AP, CPU M4 |
| E03 | resolutions 320/416/640, freeze/unfreeze | quality/runtime M4 |
| E04 | bbox vs pixel mask; tracker vs each-frame | IoU/recall/flicker M5 |
| E05 | OpenCV vs LaMa; ROI vs full | paired quality/latency M6 |
| E06 | independent frame vs ProPainter/streaming | temporal quality, memory, future context M6 |
| E07 | scene model lightweight baseline vs alternative | temporal IoU, boundary errors, F1 M7 |
| E08 | preanalysis vs accessible lookahead vs block | exposure/lost safe time M7/M8 |
| E09 | blur vs skip-only vs remove-only vs hybrid | exposure/quality/lost safe time M12 |
| E10 | PyTorch vs ONNX vs OpenVINO; FP32/INT8 | parity/FPS/RAM M10 |
| E11 | sampling/tracking/ROI/buffer/scheduler | throughput vs missed exposure M10 |
| E12 | unseen actual online video (≥3 target) | full system metrics/limitations M12 |

Freeze selection prior to final test; optional seed repeats and appropriate statistics. Test set not used for tuning. No child participants. Model-specific native optimizer, actual GPU time budget and failed attempts logged.
