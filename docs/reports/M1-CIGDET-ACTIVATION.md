# Work package report — M1-WP02/03 CigDet activation

- Status: **PARTIAL**. Manager accepted prior technical preparation and the narrow
  internal policy. Four-operation metadata preflight activates; actual remote
  Colab/Drive/dataset inspection NOT RUN, training_ready=false. Updated implementation
  remains subject to independent manager review in the same draft PR60, unmerged.
- Scope / requirements: existing issues5/6, REQ-01/02/15/17. No new work package,
  model development or M1-WP04. Accepted09c4d57 / CI52014427432 rechecked5/5 SUCCESS.
- Branch / commit / PR / CI: codex/m1-cigdet-inspection-pilot; implementation source
  9e72505d6a3a8f027f2d056ceebcac8140f0bf19. [PR60](https://github.com/Nisa-q/safe-vision/pull/60)
  latest delivery head/CI recorded in checks and final handoff. No merge or main push.

## Recorded authority and minimal rights change

[Owner/manager record](../datasets/CIGDET-INSPECTION-AUTHORIZATION.md) captures actual
provided decisions, not fabricated ethics. [Source-based assessment](../datasets/CIGDET-INSTITUTION-PRIVACY-ASSESSMENT.md)
records KBÜ Software Engineering capstone,2209-A application prepared/active award
unconfirmed, personal Google account. Institution ethics remains **UNDETERMINED**;
legacy ethics.status=pending and its original reviewer/date/evidence unchanged.

Schema2 decisions optionally carry a typed review_basis/project_review pair. The
only permitted internal basis is cigdet-private-inspection-v1, only cigdet-v1/version1,
only private_cloud_pilot (retrieval,inspection,cloud_storage,cloud_processing). Owner,
manager and assessment evidence must be distinct readable decision records; official
CC BY4 observation cannot substitute for those decisions. All fixed controls required;
conditional permissions still need satisfied human review. No concrete mandatory
blocker may intersect approved operations. General decisions retain original ethical
approval requirements; explicit exclusions/prohibitions, revocation and other scopes
cannot be overridden. Other16 records exactly unchanged. Source/decision/condition
prefixes retained and a base-digest-linked revision appended. No training-ready promotion.

The current grant is an internal scope decision, not all-person consent, external
board approval/exemption or a cloud legal-compliance finding. KBÜ directive/guide,
conditional2209-A document requirements, private Colab/Drive behavior and KVKK risks
are assessed. Specific external applicability remains undetermined; a confirmed
requirement or unauthorized/sensitive content stops further relevant processing.
No duplicate provider permission for rights already granted by CC BY4; no messages sent.

## Class mapping and honest counts

CigDet audit summary schema2 separates generic valid class0 boxes from confirmed
cigarette instances. Actual staged classes.txt/obj.names/classes.names or a strict
one-class names metadata subset, its hash and observed annotation IDs must agree.
Incompatible nc, other class IDs or conflicting metadata give CONFLICT. Missing
metadata gives UNVERIFIED. cigarette_instances stays null unless mapping VERIFIED;
then it counts valid labeled instances, not all objects or complete annotation truth.
Evidence refs stay in private audit, not aggregate. Class metadata is not an orphan
label. Viewer shows mapping status; source labels/splits are unchanged.

## Notebook rerun safety and pin

A synchronous fixed dependency graph invalidates each rerun's own value and all
transitive downstream values BEFORE execution. Successful reruns also invalidate
old evidence; failure cannot retain prior PASS. Every operational cell invalidates
before early parsing/file work. Setup and import cells clear old session state before
imports/network; origin checks reject cached modules from another checkout. Narrow
E402 lint annotations are only for this necessary reset-before-import ordering.
No test, privacy rule or execution permission gate is skipped. Session reset required
when source imports are stale. This is state hygiene, not a sandbox against an operator
editing Python. Actual I/O entry points still validate the scoped registry.

Notebook source pin9e72505 includes actual approved registry and updated9 module
fingerprints, including rights and session helper. No old pending snapshot is used
as a grant. An old private reviewed-registry.json that drops new decision/history
fails closed. Source unavailability never falls back to main. Before future branch
deletion, a reviewed durable pin is needed; branch not deleted here.

## Commands and measured local results

| Command | Exit | Result |
|---|---|---|
| python -m pytest -q |0|322 passed: existing287 +33 activation negatives/mapping/session +2 notebook reset contracts |
| python -m pytest tests/test_cigdet_activation.py -q |0|33 passed, no real media |
| ruff check . / ruff format --check . |0 each|PASS;145 files formatted |
| python -m pyright |0|0 errors/warnings |
| python scripts/smoke_health.py |0|real loopback cleanup PASS |
| npm run lint / format:check / typecheck |0 each|PASS |
| npm test |0|33 existing extension tests PASS |
| npm run build / verify:build |0 each|PASS; M1 folder only |
| python scripts/check_dataset_registry.py --base-ref 23edae0fd9a7e5ecfb6402aa84cd2a1653088867 |0|17 candidates/history PASS, none training-ready |
| python scripts/ingest_dataset.py preflight --candidate cigdet-v1 --scope private_cloud_pilot |0|recorded scoped preflight PASS; execution authority still separate |
| python scripts/cigdet_pilot_smoke.py |0|own-image decoder + actual metadata-only scoped preflight PASS |
| python scripts/check_notebooks.py |0|3 clean source notebooks,0 errors |
| python scripts/check_data_git.py |0|0 prohibited indexed paths, repeated after staging |
| python scripts/ingestion_smoke_check.py --environment local --json ingestion-runs/cigdet-activation-wp02.json |0|new shared-code synthetic smoke PASS on3.14.2 |
| python scripts/prepare_synthetic_data.py --output ingestion-runs/cigdet-activation-preserved-wp03 |0|same accepted42/40/20 artifact f97b81c... |
| python scripts/check_docs.py |0|106 local Markdown files,0 errors |

Runtime stays3.14.2; no dependency added. Required CI also executes actual3.13 own-image
smoke with recorded metadata preflight; actual Colab remains a distinct NOT RUN.
Full exact latest-head CI is verified before delivery, with real run/head in PR checks.

## Acceptance, artifacts and limitations

PASS: traceable four-op decision; general gates/other16 records; scope/version/
license-vs-authority/missing-control/blocked/revoked/prohibited negatives; mapping
metadata/ID/nc/unknown-count contracts; successful/failed transitive reruns and setup
before imports. PENDING: new delivery manager acceptance, actual institution/funding/
privacy applicability when concrete facts require it. NOT RUN: real Colab, personal
Drive OAuth/copy, CigDet extraction/quality/30-example audit, SAM/models/training.

[Activation metadata evidence](evidence/M1-CIGDET-ACTIVATION.json), no real dataset
metric/hash fabricated. Registry2, inspection summary2, canonical1. Historical
preparation report/JSON, M0 artifacts, original WP02 Colab45d8bb5 evidence and prior
manager reviews preserved. Current rights code intentionally differs from old Colab
hashes; old evidence is validated against its original pinned revision, never rewritten.

## Documentation, security and next action

ADR008, scoped pilot ADR, registry/history tests, policy proposal/current status,
roadmap/M01/test strategy/risks/limitations/README/CHANGELOG and Turkish user guide
updated. New authorization and institution/privacy assessment record actual sources.
No M2 worktree/branch/PR change, backend implementation, new dependency, provider
message, paid action, real payload on PC/GitHub, OAuth, model or training. Private
methodology unchanged/unpublished; no reset/force/stash/branch deletion/worktree.

User opens the current notebook in free CPU, runs environment/source, user-consented
Drive2 and automatic folders3, then4 (expected INTERNAL_REVIEW_PASS with institution
UNDETERMINED). Continue5-12 only on PASS and normal official access. Respect403/no
bypass and strict unknown archive/mapping limits. Rerun downstream after changing a
prerequisite; restart session on stale imports. See [current Turkish steps](../datasets/CIGDET-COLAB-INSPECTION.md).
Manager review awaited; full WP02/03 PARTIAL and M1 open; no next package started.
