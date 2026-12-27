# ADR-008 — Metadata registry, independent rights gates and provisional scores

Date: 2026-12-11. Status: ACCEPTED implementation choice within authorized M1-WP01;
dataset/category/rights/ethics decisions remain PENDING. REQ-01/02/15.

## Context and decision

Use one stdlib JSON registry with explicit structural/cross-field/history validation.
Separate rights dimensions, ethical decision, actual access/download/technical audit
and training readiness. Public URL, code license or provider ethics statement cannot
promote media. Metadata-only WP01 refuses any file-audit/readiness promotion.

The provisional manager-proposed weights applied in the authorized package supersede the previous six-factor 25/25/15/15/10/10 plan:
annotation30%, suitability30%, diversity20%, quantity10%, access/storage practicality10%.
Scores0–5 require basis/source; unknown=null and total=null unless all known. Rights
and ethics are mandatory independent gates; high technical score cannot override them.
Shortlist is a review order, not final class selection or permission to download.

## Alternatives and consequences

YAML adds a parser; JSON Schema adds a dependency without replacing semantic/history
checks; neither needed now. Database/service and lifecycle-wide speculative tooling
rejected. Future WP02/03 can extend versioned contract only with actual audit evidence.
Trade-off: manual schema code must evolve with tests and metadata is verbose. Human
approvals/authenticity, actual quality and legal provenance remain outside schema proof.

Large archives never land on the personal computer. User-approved direction is
official authorized source → remote CPU/cloud temporary workspace → verified staging
→ private Drive SafeVision structure. No ingestion, cloud access or purchase here.
Drive quota, paid plan suitability and actual sizes are WP02 user decisions.

## Review remediation — schema2, 2026-12-11

Supersedes v1 all-six-permissions approval gate. Use eight explicit research/use scopes
mapped to eleven operation dimensions; optional raw-media redistribution is not required
for a private pilot. Required unknown/prohibited rights fail, conditional rights need
recorded fulfilled conditions, readable evidence and human review. Scoped ethics/purpose
must cover required operations. Metrics/media publication and derived-model use/distribution
are separate. Limited approval never promotes WP01 data or broadens purpose.

Append-only decisions/condition checks with explicit supersession preserve reviewer/date/
evidence/limitations, including revocation/restriction. Coarse v1 declarations retained
as legacy_permissions; no fabricated conversion to a grant. All real decisions empty.
Durable tests allow future legitimate scoped grants instead of requiring reviewer=null.

Existing docs CI compares current data against event PR-base SHA/main-before, full Git
history fetch, argv-only data reads. With no registry in current main, use exact reviewed
reviewed v1 seed+canonical digest (durable file decision below). Keep source entries/associations and decision/condition/
revision prefixes. Assessment changes require base-digest-linked notes; prior ethics/
permission values stay in trusted Git. Manual dispatch is snapshot-only. This is bounded
base-relative preservation, not a signed/tamper-proof complete history framework.

Alternatives: all-rights blanket gate is overrestrictive; unconstrained free-text grants
are unsafe. Chosen explicit scope table + conditions is small enough for current needs.
No dependency/DB/provenance service added; schema migration and meaningful tests required.
Independent manager acceptance remains pending, PR49 OPEN; no actual dataset permission.

## Final review remediation — nullable pending dates and squash-safe seed

An initial pending condition can be undated: null means no recorded decision date.
Superseding entries must be dated, no later than checked_at and nondecreasing against
any known prior date. Unknown prior date imposes no fabricated date; immutable prefix,
same-operation coverage, human reviewer/readable evidence for satisfied/revoked and
ethical approval requirements remain. Requiring dates on all existing pending entries
was rejected: it would invent dates or require rewriting already accepted metadata.

The old bootstrap Git object dependency is superseded by the committed metadata-only
`datasets/registry/history/reviewed-v1.json`, canonically pinned to the SAME SHA256
cc049f61fb372018fa7da2bc55b75e1ddcb057146c7f6fee927689f7242cbcf0. 9fab149 remains
historical provenance only. PR base/main-before without registry reads this seed from
the checkout and verifies integrity; a base with registry always uses that Git snapshot.
Missing base/seed, malformed seed or changed digest fails. No special feature fetch,
retained branch/tag, workflow privilege change or fail-open path. A single frozen
legacy snapshot costs duplication but is simpler than permanent refs/services and
survives squash/deletion/clean clone. Code/hash changes still need independent review;
this is not a signed audit ledger or proof of legal authorization.

## CigDet manager activation — 2026-12-27

The manager accepted the narrow internal risk-review proposal after PR60/09c4d57
technical acceptance. One explicit decision review_basis=cigdet-private-inspection-v1
adds structured project_review evidence/controls to schema2 decisions. It applies
ONLY to cigdet-v1/version1 and scope private_cloud_pilot (four operations), relying
on actual CC BY4 observation, owner authority, manager authority and recorded risk
assessment. Conditional permissions still need human-reviewed satisfied controls.
Institution status stays UNDETERMINED; the legacy ethics record stays pending, not
IRB approved/exempt. This internal review cannot authorize a concrete legal barrier.
Mandatory operation blockers, revocation, missing evidence/controls, another dataset/
version/scope or prohibited permission fail closed. Ordinary decisions without this
basis retain the original ethics requirement. Other16 candidates and all training/
publication/model scopes remain gated. Append-only prefixes and base-linked revision
note retained. No real dataset audit/readiness promotion is implied.

[Actual authority](../datasets/CIGDET-INSPECTION-AUTHORIZATION.md),
[institution/privacy assessment](../datasets/CIGDET-INSTITUTION-PRIVACY-ASSESSMENT.md).

## Manual acquisition route, same narrow scope

The explicit owner CigDet v1 browser-to-private-Drive transport exception is recorded
append-only, not inferred from CC BY or the four-operation grant. The manual helper
requires its readable decision-record evidence in an active approved scope after
ordinary full validation/history/preflight. No general gate or external ethics status
changes. [Recorded authority](../datasets/CIGDET-MANUAL-INTAKE-AUTHORITY.md).
