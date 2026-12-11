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
9fab149 seed+canonical digest. Keep source entries/associations and decision/condition/
revision prefixes. Assessment changes require base-digest-linked notes; prior ethics/
permission values stay in trusted Git. Manual dispatch is snapshot-only. This is bounded
base-relative preservation, not a signed/tamper-proof complete history framework.

Alternatives: all-rights blanket gate is overrestrictive; unconstrained free-text grants
are unsafe. Chosen explicit scope table + conditions is small enough for current needs.
No dependency/DB/provenance service added; schema migration and meaningful tests required.
Independent manager acceptance remains pending, PR49 OPEN; no actual dataset permission.
