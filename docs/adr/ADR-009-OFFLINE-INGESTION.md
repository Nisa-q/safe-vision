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

## Targeted remediation — Python 3.13 and existing-stage reads

The Python3.14 runtime/distribution decision remains unchanged. The seven offline
stdlib ingestion scripts (including their registry imports and smoke reporter) have
per-file Ruff target py313. Parenthesized exception tuples must not be rewritten to
Python3.14-only syntax. Grammar checks alone are not interpreter proof: the existing
docs job selects actual Python3.13 AFTER its normal3.14 checks, then requires real
compilation/synthetic repeat and index guard. Failure still fails required ci-gate;
no new job, dependency, GPU or Drive credential. Core45d8bb5/CI51772060501 observed
CPython3.13.18 and actual synthetic PASS. Local3.13 unavailable, not fabricated.

Existing stage verification first inventories the ENTIRE tree with lstat, refusing
symlinks/junctions and every non-regular/non-directory entry before any manifest/file
content read. Check expected inventory, THEN manifest bytes and payload hashes.
No rglob/is_file filtering that could silently omit FIFO/socket entries. POSIX tests
create actual FIFOs; Windows tests simulate FIFO metadata without bypassing policies.
Manifest link/junction tests assert read_bytes is not reached. Private single-writer
and concurrent-mutation limits above remain; this is not a hostile-filesystem sandbox.

A source-only CPU synthetic notebook is now explicitly allowlisted alongside the
unchanged M0 notebook. Its full SOURCE_COMMIT pins45d8bb5fc122656cf5d8a6362baba501c469fa96;
exact fetch/checkout mismatch or unavailable revision stops, never falls back to main.
The script owns all smoke logic; notebook is a thin bootstrap, validated safe report
display and browser JSON download. Report v1 contains only allowlisted source hashes,
revision/dirty state, actual Python, fixed checks/counts/artifact hashes and false real
data/Drive/training-ready flags; no raw filenames/paths/errors or device/user metadata.
Public source fetching is not dataset/model retrieval. The earlier Colab NOT RUN state is superseded by the user-executed CPU-only JSON evidence below; CI3.13 itself is still not Colab/Drive evidence.


## Actual CPU-Colab evidence acceptance

User supplied the real report and manager independently verified it. Existing validator PASS; seven SHA256 values match full pinned GitHub bytes and local Git objects at45d8bb5fc122656cf5d8a6362baba501c469fa96. Original safe JSON is archived unchanged at [M1-WP02-COLAB-SYNTHETIC.json](../reports/evidence/M1-WP02-COLAB-SYNTHETIC.json). Source clean, Python3.13.18, all three checks PASS; real_data_accessed/drive_accessed/training_ready=false. Synthetic/Colab technical preparation COMPLETE; full WP02 PARTIAL. No runtime, architecture, dependency or authorization change; real rights/ethics/Drive/ingestion gates remain independent.
