# ADR-009 — Bounded offline staging and manifests before DVC

Status: ACCEPTED implementation choice within synthetic/offline M1-WP02 preparation;
manager acceptance of the delivered implementation and real data permissions remain separate.
Requirements: REQ-02/14/15/17. Depends on accepted WP01 technical gates and successful
PR49 squash/main CI9af1cf3, run51767424798. WP01 remains PARTIAL.

## Decision

Use stdlib-only offline ZIP extraction plus deterministic JSON manifests/SHA256.
`scripts/ingestion.py` separates registry preflight, low-level archive safety and
gated orchestration. Supported future real-data entry `stage_dataset` requires
separate explicit execution authorization, fully validated scoped human rights/ethics
for private_cloud_pilot, and staging outside all Git checkouts before payload I/O.
Public `extract_zip` is a parser primitive, not an authorization boundary or permission
grant; application callers must use the gated entry. Python code is not a security sandbox.
Current CLI exposes preflight and self-generated synthetic smoke only, no real staging,
URL fetch, OAuth/Drive, registry mutation, canonicalization, split/freeze or training.

ZIP_STORED/DEFLATED only: reject other archive/compression formats, encryption,
absolute/traversal/backslash/ADS/nonportable paths, case aliases/duplicates, links,
reparse points, special files and file/directory collisions. Accept only bounded,
portable ASCII member names. SHA256 is checked on the same open source handle before
ZIP parsing. Enforce archive/member/expanded/count/ratio limits, CRC and streamed
byte limits. All extraction uses a newly owned temporary directory; publish only after
success by same-filesystem rename. Never overwrite existing stages; verify their
manifest and file hashes on repeat. No extraction API that trusts archive paths is used.

Manifest v1 records archive hash, relative file names/sizes/hashes, provenance,
limits, synthetic marker, staged_not_validated and training_ready=false. No user
paths, Drive IDs, credentials or timestamps. Actual private filenames/manifests still
must stay outside Git; metadata minimization does not anonymize names automatically.
Defaults are deliberately tiny prototype budgets, not approved real ingestion sizes.

## Alternatives / DVC evaluation

DVC is deferred, not installed. Current needs are one bounded offline transaction,
content hashes, deterministic manifests and a separate future approved cloud transfer.
DVC would add dependencies, authentication and remote/quota administration without
solving unresolved rights or actual Drive access. Reconsider only when approved real
artifacts need multi-version/remote synchronization and measured benefits justify it.
No `.dvc` remote or cloud credentials/configuration is created. Git LFS is not a substitute
for media rights and is not used. TAR/RAR/7z support is deliberately absent; adding it
requires format-specific safety tests and a new authorized need, not automatic fallback.

## Consequences and limits

No downloader/resume, Drive client, image/video decoder, annotation-quality validator,
dedup/group split, model or notebook is added. Payload index guard catches prohibited
paths/extensions (even force-added ignored paths) in existing docs CI; it is not content
classification/DLP and cannot detect every renamed or copied annotation. Diff review
remains required. A hostile concurrent writer or filesystem crash durability is outside
this private single-writer prototype; use a private scratch directory, never a shared
untrusted extraction target. Human/legal authenticity is external, not inferred from JSON.

Real data staging/Drive verification and institutional/ethical approvals are absent:
M1-WP02 remains PARTIAL. Future rights-approved remote CPU/cloud → verified scratch →
private Drive transfer needs a separate prompt and user authorization.
