# M1-WP03 — User research direction and pending external decisions

## Recorded user preferences

Age7–12; first object cigarette (CigDet primary candidate); first event physical
violence/fight (UBI-Fights and VID candidates). Cigarette regions are intended for
instance segmentation/inpainting; fight events for scene skipping evaluation.
No claim that this hides the whole act of smoking. These are research preferences,
not final dataset/taxonomy/advisor/rights/ethics approvals. Open-source versus
commercial release strategy remains undecided. Prefer modular model adapters to
preserve commercial-use options; compatibility still needs evidence per component.

## Proposed candidates only — no model decision or installation

| Task | PROPOSED candidates | Future evaluation |
|---|---|---|
| Offline annotation | SAM 2.1 Tiny | M1 permitted mask preparation/QA only, no SAM in runtime |
| Instance segmentation | RTMDet-Ins-tiny priority review; YOLO26n-seg, YOLO11n-seg alternatives | M4/M5 isolated comparisons, not a selected stack |
| Temporal event | MobileNetV3 + GRU; MoViNet alternative | M7 event coverage/timebase and skip feasibility |
| Inpainting | OpenCV Telea baseline; LaMa, ProPainter research candidates | M6 quality and video consistency |
| CPU execution | ONNX Runtime / OpenVINO | Export/parity and provider measurements after model selection |

Check code, checkpoint, training data and derived-model/distribution rights separately.
Offline bbox→SAM mask annotation needs human QA; runtime instance segmentation can
avoid SAM. Compare separate object/event baselines with shared-backbone multi-task
learning only in relevant M4/M7 experiments; incremental versus joint fine-tuning
must assess catastrophic forgetting and re-annotation of old negatives for new classes.
Measure mask IoU/Dice, small-object recall/AP, temporal coverage, latency P50/P95,
FPS, CPU, RAM and training cost on the same inputs/hardware. No experiment started.

## Source observation, not a grant

Existing [rights follow-up](M1-WP01-RIGHTS-FOLLOWUP.md) records CigDet and related
Smoker Detection CC BY4 declarations. The additional review of
[Khan et al., Sensors2022,22,892](https://doi.org/10.3390/s22030892)
confirmed the article's Informed Consent Statement describes search-engine sourcing
and asserts open-license compliance for human images; its data-availability section
says request-based access. This is an author declaration, not per-person consent
proof, a third-party ownership audit or a new SafeVision human-use approval.
No watermark is not evidence of permission. Do not transfer the paper's article
license to every dataset asset. Original metadata registry and grants are unchanged.

## Short pending checklist — user/provider/institution responsibilities

- CigDet and Smoker Detection: confirm asset/parent/subset lineage, annotation rights,
  per-asset provenance/consent, negative completeness and allowed cloud/secondary use.
- Open Images: review per-image license/attribution, source/person rights and annotation
  scope; dataset-level availability does not settle every image's use.
- UBI-Fights and VID: confirm media/annotation licensing, participant/source consent,
  permitted cloud/derived/model use and event coverage/timebase.
- Advisor/institution: age7–12/context criteria, taxonomy and research ethics decision;
  separate provider scopes for inspection, cloud pilot, training and publication.
- User: authorize any future small real-data pilot and private Drive action separately.

All real grants stay PENDING/restricted, no registry lifecycle promotion. Existing
[provider inquiry drafts](PROVIDER-INQUIRY-DRAFTS.md) preserved and NOT SENT.
