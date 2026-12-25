# Candidate registry v2 — scoped decisions and base-relative history

Metadata only: no media, annotation payloads, private links or weights. v2 migrates the
reviewed v1 contract;17 candidates remain unapproved, no download/validation/readiness.

```shell
uv run --locked python scripts/check_dataset_registry.py
uv run --locked python scripts/check_dataset_registry.py candidates.json --previous previous.json
uv run --locked python scripts/check_dataset_registry.py --base-ref c5482ff3eda340e0de26f33ec0c4c9e44a5e8e8d
```

First command checks current shape/semantics; second compares explicit local metadata
snapshots (example paths); third reads data from a full trusted local Git commit.
Exit0 means consistent recorded evidence, not legal approval or execution permission.
No network/download/mutation; Git read failures or unknown baselines fail closed.

## Scope-specific rights

Human `rights.decisions` are append-only, each with id/status/purpose/scopes/reviewer/
date/evidence/limitations/conditions_reviewed/supersedes. Purpose must match the
record’s authorized academic_research purpose. No decision may imply other scopes.

| Scope | Required permission dimensions |
|---|---|
| retrieval_inspection | retrieval, inspection |
| private_cloud_pilot | retrieval, inspection, cloud_storage, cloud_processing |
| academic_training_evaluation | private_cloud_pilot dimensions +training,evaluation |
| metrics_publication | metrics_publication only |
| media_publication | media_publication only |
| derived_model_use | derived_model_use |
| derived_model_distribution | derived_model_use, derived_model_distribution |
| raw_media_redistribution | raw_media_redistribution only |

Required unknown/prohibited permissions block the corresponding scope. Conditional
permissions require explicit applicable `condition_checks`, all active checks satisfied
with reviewer/date/readable evidence; a decision must record conditions_reviewed=true.
Checks remain in history and can be superseded, never silently overwritten. Required
operations also need scoped ethical approval with reviewer/date/evidence. A declared
license or provider consent statement is not a human project approval.

Optional raw redistribution may remain prohibited while a legitimate private pilot
is recorded. In that case rights.status=limited_approval, record.status=rights_approved
means **only the active decision scopes**, never unrestricted rights or training-ready.
Restrictions/revocations supersede prior grants; overlapping active decisions are rejected
until explicitly resolved. Scopes outside active grants are not authorized, even when a
source declares them permitted. WP01 still rejects all dataset lifecycle promotion.
All actual decisions are empty; positive approval examples/tests are fictitious.

Condition date contract: an initial pending check may have `date=null` (no recorded
decision date). Every superseding entry needs a valid ISO date no later than
`checked_at`; it must be at least the prior date when that date is known. A null
prior date adds no invented lower bound. Satisfied/revoked entries still require
human reviewer and readable evidence. Known dates cannot regress to null or an
earlier date. Supersession retains operations and the immutable original entry;
an unresolved/revoked active condition cannot authorize an operation.

Publication of metrics is distinct from reproduction of media. Derived-model use and
weight distribution do not follow automatically from permission to inspect/train. Private
cloud storage is distinct from processing. Commercial/nonacademic purpose is outside
this contract. `legacy_permissions` retains the six ambiguous v1 declarations but never
grants a v2 operation; inspection/cloud processing and publication/model splits remain
unknown until clarified. Code/media/annotation/pretrained-weight/model layers stay separate.

## Other fields and evidence

schema_version2, work_package=M1-WP01, checked_at, sources, records, revisions. Strict
field/type/ID/date/count/source-reference checks; duplicate JSON keys rejected.
Source publication date may be null/year/month; checked_at is a full ISO date.
`source.supersedes` appends an observation while retaining the old source entry.
`access.provider_page` records documented page-reading evidence (actor in method);
`access.payload` is not_attempted/request_required/provider_withdrawn, never verified
payload access in WP01. A failed tool fetch does not establish global dataset unavailability.

Counts reported vs verified/unique=null; sizes null; annotation/quality descriptions
are provider claims, not sample inspection. `evidence_level=primary_metadata_only`.
Draft taxonomy IDs and provisional scores are not training classes/rights approval.
Weights30/30/20/10/10 are a provisional manager proposal used in the authorized package,
not a claim that the user designed them. Unknown scores remain null; no partial ranking.

## What history CI actually enforces

The existing docs job fetches Git history with credentials disabled. For PRs the event’s
**base SHA** is passed via environment (not interpolated as shell code) to --base-ref.
For main pushes it uses event.before; manual dispatch’s current SHA is a snapshot check,
not a retrospective audit. The SHA must be40 lowercase hex characters, and Git data is
read with argv-only subprocess calls, never executed. Missing commits fail, not skip.

PR49’s c5482ff base has no registry. Only for an absent base registry, use the durable
[reviewed v1 metadata seed](history/reviewed-v1.json), canonical JSON SHA256
`cc049f61fb372018fa7da2bc55b75e1ddcb057146c7f6fee927689f7242cbcf0`.
This exact historical metadata was reviewed at 9fab149; that commit is provenance,
not a Git object dependency. The seed survives squash merge/feature branch deletion.
Missing, malformed or digest-mismatched seed fails; no fallback to current data or
skipping comparison. An unavailable trusted base SHA still fails. Once the base has
a registry, its actual Git snapshot takes precedence; the seed cannot override it.
One frozen legacy metadata copy is the only added snapshot; no archive/media is included.

Against that base, existing dataset IDs/releases and source associations remain;
source entries cannot be edited/deleted (append a superseding source). v2 decision,
condition and revision lists retain immutable prefixes. A changed assessment, including
current ethics/permissions, requires an appended reviewer/date/reason/evidence revision
linked to the exact previous canonical digest. Previous values are retained in trusted
Git history, not repeated as full copies in every JSON. v1 coarse declarations retained.

Limits: this compares to the trusted base/seed, not every unmerged PR intermediate
head. A superseded current ethics/permission assessment is reconstructed from Git+revision
note; not an independent signed event ledger. Code/workflow changes still require review;
CI cannot authenticate humans, licenses, omitted facts or a rewritten repository. No claim
of complete or tamper-proof audit history. Later WP02/03 deliberately extend the contract
with actual retrieval/hash/sample/split/freeze evidence; no ingestion exists here.

[Scope/rights schema rationale](../../docs/adr/ADR-008-DATASET-METADATA-GATES.md),
[focused follow-up](../../docs/datasets/M1-WP01-RIGHTS-FOLLOWUP.md),
[Turkish decision brief](../../docs/datasets/M1-WP01-DECISION-BRIEF.md).
