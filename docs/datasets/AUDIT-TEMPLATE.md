# Dataset audit / card — <id> <version>

Status: REGISTERED / RIGHTS_APPROVED / DOWNLOADED / VALIDATED / CANONICAL / FROZEN / TRAINING_READY / RESTRICTED / REJECTED. Date/reviewer: TBD. Task and canonical taxonomy version: TBD. Source URL, citation/DOI, provider, exact release, retrieved_at, access method: TBD.

## Mandatory rights gate

Code/annotation/media licenses separate; rights owner/provenance, training, derived labels/weights, cloud processing/storage, redistribution, attribution, retention, consent/ethics and advisor decision: each YES/NO/UNKNOWN + evidence. No downloads if not approved. Sensitive categories require explicit ethical approval; no CSAM or ambiguous intimate imagery. Public summary excludes raw data/PII/private IDs.

## File and label audit

Published count vs actual files, unique, positives/negatives by class, corrupt/missing/excluded, archive/extracted bytes, hashes, shape/duration/fps, class IDs, annotation type, label granularity and sampled manual review count/method, label errors and representative safe failure types. Group IDs, exact/perceptual duplicates, cross-source leak check, split counts/groups and class balance. Conversion/augmentation script commit and config, manifest hash, storage relative logical path.

## Score and decision

| Criterion | Weight | Score 0–5 / evidence |
|---|---:|---|
| annotation quality | 30 | null until evidence |
| project/domain suitability | 30 | null until evidence |
| diversity | 20 | null until evidence |
| quantity | 10 | null until evidence |
| access/storage practicality | 10 | null until evidence |

[Anchors and current audit](M1-WP01-AUDIT.md); unknown remains null and total is
null if any component unknown. Rights and ethics independent hard gates, never weights.

Total /100, rights/ethics pass separate. Approved use (train/val/test only), constraints, rejected reasons, remaining work, owner/date. Training-ready only if frozen manifest and real audit evidence. Source citation and checked_at. Link issue/WP and safe report.
