# M1-WP03 — Authorized synthetic canonical preparation

Status: synthetic technical implementation delivered for independent manager review;
whole WP03 PARTIAL. The previous proposed plan was authorized by the current WP03
prompt after accepted PR57 squash merge and successful main CI. Historical WP02
reports and original Colab evidence are unchanged. REQ-01/02/15/17, issue6.
[Delivery report](../reports/M1-WP03.md), [contract decision](../adr/ADR-010-SYNTHETIC-CANONICAL-DATA.md).

## Implemented scope

Own neutral red squares and blue lookalike negatives only, no cigarette/fight images.
Version1 canonical sample identity, source family, image/label SHA256, relative refs,
dimensions, synthetic class-map version, coverage and absolute pixel xywh boxes.
YOLO conversion rejects malformed/missing labels and invalid boxes; complete+empty
is negative, partial/unknown is unknown and cannot be split. Completeness cannot
independently discover an omitted real bounding box; future permitted sample audit
must inspect all-instance coverage and re-annotate old negatives for new classes.

Exact dedup keeps aliases/provenance; conflicting duplicate annotations block.
Source and duplicate relations form indivisible transitive components. Deterministic
70/15/15 group allocation with seed42 is an initial synthetic configuration; not a
fixed real-data split or claimed class balance. Too few groups blocks. Unique
representatives enter folds once, all aliases retain the same fold. Independent
coverage/leakage and malformed/tampered contract regressions are included.

CLI (no external input option):

```powershell
python scripts/prepare_synthetic_data.py --output ingestion-runs/wp03-local
```

Generated output is content-addressed under the ignored directory: manifest.json and
payload/{canonical.json,dedup.json,splits.json,summary.json,source-manifest.json,images,labels}.
Outputs carry source/config/code fingerprints, synthetic flags and training_ready=false.
Repeat verifies existing files instead of overwriting. Source ZIP and publication reuse
WP02's bounded staging primitive; existing seven-file Colab evidence remains valid.

## Deferred real-data and annotation work

Masks require instance IDs, dimensions, pixel geometry/occlusion and reviewed mask
quality. Bboxes are not mask ground truth. Temporal events require clip/source IDs,
timebase/FPS, start/end inclusivity, ambiguous-boundary policy and coverage audit;
frame/clip labels are not automatically complete event intervals. No schema claim
for these unimplemented tasks and no SAM/model implementation.

After separate rights/ethics/access approval, the user should inspect a small private
read-only contact sheet/table with positive, negative and hard-negative examples,
missing boxes, corrupt media, duplicate aliases and source-family identifiers. Keep
families together; resolve conflicts before freeze. No real audit, data retrieval,
Drive, GPU, training or subsequent work package was started.
