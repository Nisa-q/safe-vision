# ADR-008 — Metadata registry, independent rights gates and provisional scores

Date: 2026-12-11. Status: ACCEPTED implementation choice within authorized M1-WP01;
dataset/category/rights/ethics decisions remain PENDING. REQ-01/02/15.

## Context and decision

Use one stdlib JSON registry with explicit structural/cross-field/history validation.
Separate rights dimensions, ethical decision, actual access/download/technical audit
and training readiness. Public URL, code license or provider ethics statement cannot
promote media. Metadata-only WP01 refuses any file-audit/readiness promotion.

The user’s new weights supersede the previous six-factor 25/25/15/15/10/10 plan:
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
