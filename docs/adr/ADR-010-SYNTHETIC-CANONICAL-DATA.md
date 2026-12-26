# ADR-010 — Synthetic canonical annotations and connected-group splits

Status: ACCEPTED implementation choice for the authorized M1-WP03 synthetic subset;
independent delivery acceptance remains separate. REQ-01/02/15/17, issue6.

## Decision

Use stdlib-only version1 canonical JSON, own bounded ASCII P3 geometric images and
YOLO labels. No external input CLI, real category mapping, retrieval or ML dependency.
The class-map synthetic-v1 contains only synthetic_red_square, not cigarette/fight.
YOLO normalized center boxes convert with Decimal boundary arithmetic to absolute
pixel xywh. No clipping or silent label repair. Reject malformed/missing labels,
unknown classes, invalid dimensions, non-finite/out-of-image/zero-area boxes and
repeated boxes. Empty labels are negative ONLY with declared complete coverage;
partial/unknown coverage stays unknown and cannot enter a split. Completeness is a
validated declaration, not proof that every real object was labeled.

Exact SHA256 duplicate clusters retain every source record and alias; the lowest
sample ID represents the cluster. Semantic annotation conflicts block preparation;
label order/whitespace differences alone do not. Raw label hashes remain provenance.
Union BOTH source-family and exact-image relations, including transitive bridges.
Assign complete components deterministically using SHA256(seed, sorted member IDs).
Allocate integer group counts by largest remainder, ties train/validation/test.
70/15/15 seed42 is the FIRST SYNTHETIC experiment, not a real dataset decision or
stratification claim. Report achieved group and unique sample counts separately.
If any requested fold receives zero groups, block rather than fabricate balance.
An independent leakage check verifies source/hash separation and full alias/representative
coverage, canonical provenance, configuration and aggregate counts.

Reuse ADR009 bounded content-addressed staging for generated source and final output.
Deterministic JSON/ZIP metadata, source manifest, LF-normalized implementation SHA256,
canonical/split hashes and config preserve provenance. Existing artifact tampering
fails closed, without overwriting. Files are only generated under ignored synthetic
output or temporary roots; no media is committed. Schema artifacts always say
synthetic=true and training_ready=false; this is not a promotion of registry records.

## Alternatives and limitations

DVC, DB, schema/annotation frameworks and ML stacks are unnecessary for this bounded
vertical slice. Exact hashes cannot detect re-encoded/near duplicates. Source groups
are trusted fixture metadata; real grouping requires separately reviewed provenance.
No mask/event labels or training consumer, no annotation accuracy/performance claim.
Future schema versions must separately specify mask geometry, occlusion, all-instance
coverage and temporal timebase/interval boundaries. No SAM or runtime model installed.
Runtime remains Python3.14; these offline scripts additionally execute on actual
Python3.13 in required CI, without changing WP02's archived seven-file contract.
