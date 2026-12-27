# Work package report — M1-WP02/03

- **Status: PARTIAL.** Manual-intake technical preparation implemented; independent
  manager review of this continuation pending. Actual archive intake/inspection NOT RUN,
  institution_ethics=UNDETERMINED, training_ready=false. No next package started.
- **Scope / requirements:** Existing issues5/6, REQ-02/14/15/17. Only CigDet v1
  user-performed official browser temporary local transport to private Drive incoming;
  agent payload/cloud access forbidden. Existing rights/history and risk review retained.
- **Branch / commit / PR / CI:** codex/m1-cigdet-inspection-pilot, [PR60](https://github.com/Nisa-q/safe-vision/pull/60)
  stays draft/unmerged. Manager accepted prior51ff15b/CI52018042456. New implementation
  pin72979961e01507ebfa87ba18cdf86805e698c2cb; notebook/docs follow in final commit.
  Exact final publication head and CI run are recorded in PR60 delivery and handoff,
  after this report is committed. No pre-publication CI success is asserted here.
- **Implemented outputs:** Fixed private incoming CigDet_dataset.zip route; active
  owner-evidence check after full scoped/history preflight; remote-only/mounted Drive
  boundary; lstat/regular-file/link/type checks before reading, bounded immutable copy,
  source-change detection, actual bytes/local SHA256, ZIP recognition, existing bounded
  extraction/CRC/manifest. Private source/transfer receipt distinguishes owner attestation
  from independent publisher authentication. Raw and incoming files are not overwritten.
- **Changed files:** scripts/cigdet_manual.py (small stdlib transport adapter),
  cigdet_pilot.py (incoming folder/source hash inventory), cigdet_session.py (fixed safe
  STOP categories and invalidation), cigdet_pilot_smoke.py (own ZIP copy in required3.13 CI),
  registry (append-only owner transport evidence/superseding decision), notebook02
  (manual default, conditional ipywidgets8 install/restart, immutable source pin),
  tests/test_cigdet_manual.py and notebook contracts. No M2/extension source changes.
- **Commands and test results:** Results below are actual local executions. Intermediate
  missing-report links, fixture exception expectations and strict fixture typing were
  corrected; notebook pin checks now pass. No failed test is hidden or disabled.

| Command | Exit | Actual result |
|---|---|---|
| .venv/Scripts/python.exe -m pytest -q | 0 |339 PASS,2 SKIP; two POSIX FIFO/symlink cases execute in Linux CI |
| .venv/Scripts/ruff.exe check . | 0 | lint PASS |
| .venv/Scripts/ruff.exe format --check . | 0 |149 files formatted |
| .venv/Scripts/python.exe -m pyright | 0 |0 errors/warnings |
| .venv/Scripts/python.exe scripts/smoke_health.py | 0 | loopback service/cleanup PASS |
| .venv/Scripts/python.exe scripts/check_notebooks.py | 0 |3 source notebooks,0 errors |
| .venv/Scripts/python.exe scripts/check_dataset_registry.py --base-ref 23edae0fd9a7e5ecfb6402aa84cd2a1653088867 | 0 | history PASS,17 records,no training-ready data |
| .venv/Scripts/python.exe scripts/check_data_git.py | 0 |0 prohibited indexed paths; rechecked after staging |
| .venv/Scripts/python.exe scripts/cigdet_pilot_smoke.py | 0 | Python3.14.2 own-image audit/manual copy/recorded preflight PASS |
| npm run lint / format:check / typecheck / test / build / verify:build | each0 |33 tests,manifest/assets PASS in M1 extension checkout |

- **Acceptance criteria:** PASS fixed route/no overwrite/source receipt/local hash
  distinction, scoped/history gate, ZIP/CRC/extraction safety, safe error categories,
  rerun invalidation, source pin and own-fixture regressions. Python3.13 grammar PASS;
  actual local3.13 NOT RUN (not installed); required CI selects actual3.13. New Colab
  runtime/widget/manual archive behavior, real source mapping and actual private payload
  audit NOT RUN. Earlier Colab preflight/widget fix/official403 are owner-reported,
  not an agent rerun or independently supplied binary report.
- **Data/model/benchmark versions and artifact paths:** CigDet v1 source metadata only;
  official displayed33.1MB rounded, exact publisher bytes/hash unknown. No actual archive
  hash or counts invented. [Safe readiness metadata](evidence/M1-CIGDET-MANUAL-INTAKE-READINESS.json)
  contains exact pinned Git-blob source hashes and local own-fixture outcomes, not a real dataset report.
  Windows CRLF working-copy hashes differ from Git LF bytes; a regression verifies the
  evidence against the pinned blobs actually fetched by Colab.
  Private incoming → content-addressed raw/extraction/receipt paths documented in
  [Turkish guide](../datasets/CIGDET-COLAB-INSPECTION.md). No model/benchmark.
- **Documentation updates:** CURRENT-STATE,roadmap,M01,test strategy,risk register,
  CHANGELOG,Drive plan,Turkish guide and scoped ADR; historical reports/M0 evidence kept.
- **Decisions and deviations / ADR:** [ADR008](../adr/ADR-008-DATASET-METADATA-GATES.md)
  and [scoped inspection ADR](../adr/ADR-M1-CIGDET-INSPECTION.md). Actual
  [owner authority](../datasets/CIGDET-MANUAL-INTAKE-AUTHORITY.md) is a transport-only
  exception to prior no-local-copy rule. No provider repermission for CC BY rights,
  fabricated ethics approval or general gate removal. ipywidgets8.1.9 is conditional
  Colab-host setup only, BSD3-Clause per upstream; no backend dependency/ML stack added.
- **Security, privacy, licensing checks:** Other16 candidate records and CigDet external
  ethics unchanged; seven archived WP02 source hashes validated against their original
  45d8bb5 revision. Private methodology hash unchanged/unpublished. No actual dataset,
  Drive OAuth/mount, provider message, model download, training, payment or M2 operation.
  No proxy/token/cookie/UA spoof. Local hash is not publisher authenticity proof.
- **Blockers, known limitations, unresolved risks:** Actual archive/Drive inspection
  proof pending. Institution applicability remains UNDETERMINED; stop concrete mandatory
  external barriers. Personal cloud/privacy and pilot-copy retention risks remain.
  Remote main advanced to9ff725a4a02a586bca79e1890742e953a24399b6 during continuation;
  GitHub reports PR60 conflicting. No automatic M2/shared-document merge was attempted.
  Standalone exact-head CI, if used, does not certify merge compatibility or replace
  protected integration review. Previous automatic command review failed due to quota;
  work resumed only through normal approval after the user's continuation, without bypass.
- **Recommended next package (başlatılmadı):** None created. User runs this same pilot
  notebook on private incoming, then manager reviews aggregate findings/actual intake
  evidence and integration needs. Issues4/5/6 and M1 remain open; no M1-WP04/model work.

## Kullanıcının yapacağı işlemler

1. [Güncel Colab notebook](https://colab.research.google.com/github/Nisa-q/safe-vision/blob/codex/m1-cigdet-inspection-pilot/ml/notebooks/02_cigdet_inspection_pilot.ipynb)
   açın; CPU/None ve özel kopya kullanın. İç kaynak pin7297996 doğrulanır.
2. Hücre1 ve verified-imports: ipywidgets8 yoksa8.1.9 kurulup RESTART_REQUIRED verir;
   Runtime → Restart session seçip hücre1’den başlayın. Çıktılı notebook yayımlamayın.
3. Hücre2 Drive yetkisini yalnız siz verin; hücre3 incoming dahil klasörleri oluşturur.
   Mevcut özel SafeVision/incoming/CigDet_dataset.zip dosyasının upload'u tamamlanmış,
   adı doğru ve tek kopya olduğunu Drive arayüzünden kontrol edin. Codex'e yüklemeyin.
4. Hücre4 INTERNAL_REVIEW_PASS; kurumUNDETERMINED/training_ready=false beklenir.
   Hücre5 manual_incoming varsayılanıyla intake,6 yerel SHA,7 güvenli CRC/extraction.
   STOP kategorisi varsa sonraki hücreye geçmeyin/limitleri gevşetmeyin.
5. Hücre8-10 yapı/etiket/kalite,11 etkileşimli bbox inceleme; class mapping doğrulanmazsa
   sigara sayısı null kalır. Hücre12 yalnız güvenli aggregate. Özel görüntü/manifest/token
   paylaşmayın; kullanıcı/manager gerçek kanıtı değerlendirmeden tam kabul iddia etmeyin.
