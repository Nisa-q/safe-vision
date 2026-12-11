# Candidate registry v1

`candidates.json` is metadata only. No data, thumbnails, sample IDs, private storage
links or model weights. Source dates and checked_at distinguish publication from
verification. Sources are primary documentation, terms or original papers; reading
documentation/indexed text is not verification of payload access or label quality.

Run from repository root:

```shell
uv run --locked python scripts/check_dataset_registry.py
uv run --locked python scripts/check_dataset_registry.py candidates.json --previous previous.json
```

The second form compares two approved local metadata snapshots; example paths are
placeholders. Exit0 means structurally consistent metadata, not legal approval.
Exit1 gives safe field diagnostics. No network operations or state mutations occur.

## Contract

Top-level schema_version1, work_package=M1-WP01, checked_at, sources and records.
Strict named fields reject omissions/unknown keys; duplicate JSON keys/IDs, invalid
types/enums/dates, broken evidence references and non-public-HTTPS source URLs fail.
Record ID includes release where appropriate; unknown upstream version is explicitly
`unverified-release` or dated README observation, never an invented release.

| Section | Meaning |
|---|---|
| source_ids / citation | Primary evidence index; publication date may be null/year/month, checked_at is full ISO date |
| tasks / taxonomy_mappings | Detection/masks vs clip/frame/interval tasks; draft semantic mapping direct/context/proxy |
| counts | Reported unit/count versus verified/unique=null; not interchangeable |
| annotation / quality | Provider-reported format/granularity, negatives, imbalance, grouping/leakage and unknowns |
| access / storage | Landing page, request or unavailable; actual file access unverified; sizes null |
| rights | Separate media/annotation/code/weight/trained-model layers and six independent use dimensions |
| ethics | Project eligibility pending/approved/excluded with decision owner/date, never inherited from provider approval |
| lifecycle | Download not_downloaded, technical_validation not_run, canonical/frozen/training_ready false |
| scores / disposition | Provisional technical evidence and review shortlist; no approval or auto promotion |

`registered` records a candidate, `rights_approved` requires a recorded human
rights/ethics decision and all six dimensions permitted, `restricted` records terms,
`blocked` an unresolved gate, `rejected` a terminal snapshot decision. Pending is
not approved. Unknown conditions remain unknown; a public license declaration does
not establish consent, image ownership, derivative-model rights or project approval.

`--previous` preserves IDs/history, disallows release mutation under the same ID and
rejected→approved revival. Reconsider a rejected release through a separately
reviewed record. No current record is approved. Approved synthetic tests are fictitious.
All downloaded/validated/canonical/frozen/training-ready states are rejected in WP01.
WP02/03 must deliberately extend the versioned contract with actual retrieval/hash,
sample/group/split/freeze evidence and tests; there is no hidden ingestion implementation.

## Alternatives and limitations

Stdlib JSON + explicit validator avoids YAML/parser/schema-framework dependencies,
works in current CI, and keeps metadata reviewable. JSON Schema could later aid
external editors; it would not replace cross-field rights/history rules. A database
or downloader is unnecessary here. Manual checks cannot be fully automated: schema
consistency cannot authenticate a reviewer or establish copyright/ethical eligibility.
No exact technical total is produced when any score is null. See
[audit/shortlist](../../docs/datasets/M1-WP01-AUDIT.md) and
[ADR-008](../../docs/adr/ADR-008-DATASET-METADATA-GATES.md).
