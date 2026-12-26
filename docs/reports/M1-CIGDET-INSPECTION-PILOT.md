# Work package report — M1-WP02/03 CigDet inspection pilot

- Status: **PARTIAL**. Authorized preparation completed for manager review; actual
  Colab/Drive/dataset/interactive-widget execution NOT RUN. training_ready=false.
- Scope / requirements: existing issues5/6, REQ-01/02/15/17. Real inspection readiness
  continues WP02 ingestion/WP03 audit; no new synthetic WP or M1-WP04.
- Branch / commit / PR / CI: codex/m1-cigdet-inspection-pilot, base
  23edae0fd9a7e5ecfb6402aa84cd2a1653088867 / mainCI51970714897 all5 SUCCESS verified.
  Tool implementation/pinned notebook source cbeb0fa893f31d363e9a6dbef85af2d55a29f4d5.
  [Draft PR60](https://github.com/Nisa-q/safe-vision/pull/60) / final commit/exact-head CI are recorded in PR checks and final
  handoff; PR remains draft/unmerged for independent manager review.

## Actual outputs

- scripts/cigdet_pilot.py: remote Colab-only orchestration, unchanged existing scoped
  rights preflight/history validation before payload I/O, official source/version,
  fixed redirect origins, bounded stream, SHA receipt, safe ZIP staging and private
  Drive copy. No downloader was executed against real media. Metadata request only403.
- scripts/cigdet_audit.py: verified manifest inventory/types/hashes; real image decoder,
  normalized YOLO validation without clipping, corrupt/missing/empty/ambiguous/invalid
  labels, observed path split counts, instances/histograms/resolutions/box distributions,
  small-area fraction, exact duplicate/annotation conflict/cross-split pairs and bounded
  8x8 average-hash near-candidate triage. Original files/train-test partitions unchanged.
- scripts/cigdet_review.py: bounded2048px overlay preview, previous/next/zoom/split/
  category controls and initial max30 diverse deterministic samples. correct/incorrect/
  suspicious events saved as separate private JSON, never mutate raw labels. Actual
  Colab widget operation NOT RUN; preview/save logic tested with own images.
- ml/notebooks/02_cigdet_inspection_pilot.ipynb: output-free source;12 numbered stages,
  exact pinned Git source/cleanliness/hash checks, CPU-only standalone tools (runtime
  package remains3.14), user-controlled Drive consent, automatic folder creation,
  gate-dependent execution and numeric-only aggregate report/private review separation.
- Existing WP03 synthetic converter accepts only P3/red-square fixtures. Real images
  are never relabeled synthetic to bypass this contract. Reused digest/serialization,
  ZIP/hash/manifest and registry primitives; separate observation schema, no canonical
  freeze/split rewrite/model stack or readiness promotion.

## Authority, license and policy — separate records

[Official CigDet v1](https://data.mendeley.com/datasets/6hyrr8typ7/1), DOI10.17632/6hyrr8typ7.1,
CC BY4 declaration confirmed. Licensor-granted rights do not require redundant provider
permission. Attribution/terms and third-party privacy/provenance remain separate.
Owner explicitly authorized limited private academic inspection; no institution/IRB
approval or exemption exists. A mandatory institution condition was NOT established.
The current stop is ADR008's project-internal scoped human/ethics gate, not proof
of external law/policy. [Manager proposal](../datasets/CIGDET-INSPECTION-POLICY-PROPOSAL.md)
provides a narrow internal risk-review option without inventing IRB/exempt status;
it is **PROPOSED / NOT APPLIED**. Registry/ADR008 safety gates were not weakened.
No fake reviewed registry, approval boolean workaround or duplicate provider request.

## Official source access investigation

Normal urllib requests to the official versioned metadata endpoint returned HTTP403;
web text access to the official landing page worked. This is client/route-specific
observation, not global unavailability or a license refusal. API docs page was a
loading shell, not validated archive/file metadata. No dataset content requested.
No retry/proxy/mirror/UA spoof/cookie/token/anti-bot bypass used.

Notebook defaults to the official API in remote Colab (actual result NOT RUN). It
also supports explicit operator-copied file metadata from normal official web UI:
exact v1 source page/id/version, one ZIP, official CigDet download URL, exact byte
size and optional publisher SHA256. It is NOT an automatic fallback after403 and
passes the same existing rights/source/size/ZIP checks. If those metadata cannot
be verified normally, stop. Actual archive type/size/API shape/layout remain unknown;
RAR/TAR/multiple files or unexpected origins are not silently accepted.

Explicit separate pilot ceilings:256MiB archive,16MiB/member,512MiB expanded,
2500 members,ratio100,20MP/image. Original WP02 default Limits unchanged. These are
proposed execution budgets, not measured CigDet sizes. A recorded SHA without a
publisher checksum is repeat/transfer integrity, not independent authenticity proof.

## Commands and test results

All local commands ran in the M1 folder; extension commands in its apps/extension.
Python `.venv/Scripts/python.exe`3.14.2, Ruff `.venv/Scripts/ruff.exe`.

| Command | Exit | Actual result |
|---|---|---|
| python -m pytest -q | 0 | 287 passed (247 existing +35 preserved pilot +5 notebook) |
| python -m pytest tests/test_cigdet_notebook.py tests/test_cigdet_pilot.py -q | 0 | 40 passed |
| ruff check . | 0 | PASS |
| ruff format --check . | 0 | PASS (140 files at final local check) |
| python -m pyright | 0 | 0 errors/warnings after typed-list correction |
| python scripts/smoke_health.py | 0 | real loopback/process cleanup PASS |
| npm run lint / format:check / typecheck | 0 each | PASS |
| npm test | 0 | existing33 tests PASS |
| npm run build / verify:build | 0 each | version/manifest/assets PASS |
| python scripts/check_dataset_registry.py --base-ref 23edae0fd9a7e5ecfb6402aa84cd2a1653088867 | 0 |17 unchanged candidates/history PASS |
| python scripts/check_notebooks.py | 0 |3 source notebooks/0 errors |
| python scripts/cigdet_pilot_smoke.py | 0 | own tiny PNG decoder/audit PASS; not CigDet |
| python scripts/ingestion_smoke_check.py --environment local --json ingestion-runs/cigdet-preparation-wp02.json | 0 | preserved WP02 smoke PASS |
| python scripts/prepare_synthetic_data.py --output ingestion-runs/cigdet-preserved-wp03 | 0 | preserved42/40/20 and same accepted artifact hash |
| python scripts/check_data_git.py | 0 |0 prohibited indexed paths; repeated after staging |
| python scripts/check_docs.py | 0 |103 Markdown files/0 errors |

Local actual Python3.13 NOT RUN (interpreter absent); required docs CI installs pinned
Pillow13 wheel and runs own-image decoder smoke under actual3.13. Backend Linux/Windows
remains3.14. Backend checkout full history enables pinned-source Git blob contract
without network in tests. No new action pin/permission or gate bypass.

## Acceptance and artifacts

PASS: source-only notebook privacy/pinning/12 stages/failed-gate skip, existing35
regressions retained, five notebook contracts, safe stream/metadata/redirect and
no-I/O-before-approval tests, actual own-image decode/preview and immutable review events.
PENDING: independent manager delivery acceptance and scope policy decision.
NOT RUN: real Colab, Drive folders/mount/copy, official payload download/extraction,
real counts/labels/30-example manual audit, interactive widget in Colab and real suitability.
No real archive hash/image metrics are fabricated.

[Safe preparation evidence](evidence/M1-CIGDET-PREPARATION.json) explicitly records
observed_dataset_statistics=null and real_data_accessed=false. Source notebook and
code commit above are the only new versions; real dataset source is declared v1,
not locally inspected. Existing WP02 Colab JSON/seven hashes, M0 reports/notebooks and
WP03 synthetic artifact preserved. No actual model/benchmark artifact exists. The pinned feature source must remain
fetchable; before a future authorized branch deletion, repin to a reviewed permanent
main revision and verify hashes. Source unavailability fails closed, never falls back to main.

## Documentation, dependency decision and known limits

CURRENT-STATE/roadmap/M01/README/CHANGELOG/test strategy/risk/limitations updated;
[scoped ADR](../adr/ADR-M1-CIGDET-INSPECTION.md), [policy proposal](../datasets/CIGDET-INSPECTION-POLICY-PROPOSAL.md)
and [Turkish user steps](../datasets/CIGDET-COLAB-INSPECTION.md). Drive layout adds
interim while preserving masks/splits/models/experiments/reports; only preparation.
Pillow13.0.0 is the sole new dev decoder dependency, MIT-CMU upstream license, uv.lock
updated; no runtime/ML dependency. ipywidgets8 is a Colab host prerequisite.
Notebook privacy patterns unchanged; only one explicit source inventory entry added.

Empty labels are unverified negative candidates, missing annotations remain unknown;
valid boxes are observations, not proof of full all-instance coverage. Near hash is
heuristic; real person/session/source grouping unknown. Actual paths/type/size may
block strict portable extraction. Expected class0=cigarette mapping must be checked
against actual class metadata; unknown mapping is not silently coerced. Preview is not full-resolution review. Thirty
samples are not complete dataset validation; all_annotations_manually_verified stays false.
CigDet's Smoker Detection Smoking parent relationship is documented for future
cross-source dedup; parent data not downloaded or merged. Real negative/hard-negative
budget, SAM bbox suitability, label fixes and diversity are NOT decidable before
measurements/manual review; no made-up thresholds/sample sufficiency conclusion.

## Security, Git and user steps

No real payload on local PC/GitHub, no actual Drive/OAuth, no provider messages,
paid service, SAM/model download, mask/training/fine-tune or M1-WP04. No M2 worktree,
branch or PR operation. Base already included independently merged M2 work; its files
are preserved and existing tests run, no M2 development. Issues4/5/6/M1 stay open.
Private methodology remains ignored/unchanged. No reset/force/stash/deletion/new worktree.

Open the linked notebook, choose free CPU, use a private output-free saved copy,
run environment/source then user-controlled Drive mount/folders. Current cell4 should
stop with PROJECT_POLICY_PENDING. Manager decides the narrow internal policy, not
an invented external IRB requirement; only then run5-12 with normal official access.
Use previous/next/boxes/zoom/split/filter and separate review events; optionally download
only aggregate JSON. Detailed steps are in the Turkish guide. [Draft PR60](https://github.com/Nisa-q/safe-vision/pull/60) unmerged;
manager review awaited; no next work package started.

## Final review corrections

Initial push CI52013921439 on b507d477 failed before jobs due to the unquoted YAML
pip command containing a colon/space. Command moved to a YAML block; no failed test
was hidden or skipped. Subsequent exact-head CI is verified in the final handoff/PR.
Existing private raw archive reuse now verifies regular type/size/SHA first; equal
bytes reused without overwrite, mismatches fail. Own-byte regression added; source
module pin cbeb0fa remains unchanged. Other private reports retain unique run IDs.
