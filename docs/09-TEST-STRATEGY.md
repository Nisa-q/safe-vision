# 09 — Test stratejisi ve kalite kapıları

WP03: ortak golden binary Python/TS contract; malformed/version/size/non-finite,
Origin/Host/auth/session/expiry/replay/gen/reset, bounded worker/backpressure,
geç eski generation/deadline/stop sonucu, backend failure ve WS disconnect
regresyonları. Gerçek ayrı Python süreci HTTP+WS OpenCV pixel doğrulaması ve
process cleanup içerir. Performance eşikleri shared CI'da iddia edilmez.
Başlatıcı PID'si Windows'ta gerçek motor değildir; benchmark actual child seçer.
İlk launcher-only CPU/RSS sonucu geçersiz sayıldı; nihai ölçüm ayrı artifact'tır.
[Rapor](reports/M2-WP03.md), [manuel native guide](testing/M2-WP03-MANUAL.md).
Unit/process ölçümü native loaded-extension veya audio/platform kanıtı değildir.

Targeted WP02 review: teknik baseline57 extension/247 backend manager ACCEPTED.
0.0.3 yeni4 mock regression ile61 extension PASS: playing rearm/no duplicate,
40 loop/seek ve stale callbacks, hidden durumda aktif watchdog, bounded frozen
trace/neutral output. Reproducer playing listener olmadan exit1, düzeltmeyle suite
exit0. Eski93-kare native timeout'un kök nedeni bu mock'tan çıkarılmaz.
Yeni120s native ve sayısal kanıtlar [hedefli raporda](reports/M2-WP02-TARGETED-REVIEW.md).
Gerçek ajan native VOD152.4s ve live-like144.8s, sayısal seek/resize/DPR restore ve
source-change nötr failure PASS. Hidden negatif kontrolde pending callback ile
FRAME_TIMEOUT/BLOCKED; background continuity FAIL/unsupported. Unit/mock sonuçları
bu native kanıtın yerine geçmez; eski93-kare olayının nedeni hâlâ UNKNOWN.

M2-WP02:57 extension unit testi (önceki33 dahil) ve247 backend regresyonu yerelde
PASS. Yeni mock testler loopback izin sınırı, sender/message reddi, injection
cleanup, geometry/DPR, deterministik transform, concealment kaybı, mute, seek,
watchdog ve restart sayacı sıfırlamayı kapsar. Unit/mock sonuçları native MV3
kanıtı değildir. [WP02 raporu](reports/M2-WP02.md), [Chrome rehberi](testing/M2-WP02-MANUAL.md).
Son native ölçüm ve NOT RUN gate'leri raporda ayrıca belirtilir; sessiz fixture
gerçek audio routing/A-V sync veya YouTube/canlı platform desteğini doğrulamaz.
Ajan UI otomasyonu Escape sonrası BLOCKED; kullanıcı-assisted93 kare timeout ve
494 kare foreground Restart/Pause JSON'ları ayrı provenance ile rapordadır.
Kullanıcı195 kare live-like/pause, removal sonrası değişmeyen sayaç/BLOCKED JSON'u,
reload cleanup ve gri Canvas fullscreen beyanını da verdi. Native resize/DPR-change,
seek sayısal doğrulaması ve source-change geçişi NOT RUN kalır.
Aşağıdaki WP01 test sayıları ve sıfır izin kayıtları tarihsel sürüme aittir.

Güncel entegrasyon:247 backend/33 extension regression suite; runtime kaynakları
accepted da62203 ile aynı. Loaded-MV3 popup smoke kullanıcı/manager kanıtıyla PASS;
ajan rerun değildir. [Kabul kaydı](reports/M2-WP01-ACCEPTANCE-INTEGRATION.md).
Bu popup kabulü gelecekteki WP02 loaded-extension capture testinin yerine geçmez.

M2 targeted review:13 yeni mock probe regression ile33 extension test. CORS
denial/no-decoded timeout/decoded-but-no-denial/unexpected-frame/error/cancel
sonuçları ve bounded tek-source online probe test edilir. Native Chrome
kontrollü/lifecycle/CORS ve bir izinli online dosya PASS kanıtı ayrıdır:
[review](reports/M2-WP01-TARGETED-REVIEW.md),
[JSON](reports/evidence/M2-WP01-NATIVE-REVIEW-2026-12-26.json).
Bu browser koşuları public CI'da çalıştırılmaz; CI yeni unit/build ve main'den
gelen176 backend regresyonunu korur. Loaded-MV3 smoke hâlâ NOT RUN.

M2-WP01:18 mock capture unit testi +2 mevcut popup testi; gerçek browser kanıtı
ayrıdır. In-app Chromium'da aynı üretilmiş video ile üçer rVFC/rAF ölçümü,
pause/resume/seek/stop/kaldırma/kaynak değişimi ve ayrı hostname video için gerçek
CANVAS_BLOCKED/0 frame sonucu kaydedildi. CI Vitest/build çalıştırır; bu gerçek
browser testleri CI'da koşuyor diye sunulmaz. [Rapor](reports/M2-WP01.md),
[kanıt](reports/evidence/M2-WP01-BROWSER-2026-12-26.json),
[manuel rehber](testing/M2-WP01-MANUAL.md). Online kaynak/MV3 yükleme smoke NOT RUN.

## M1-WP03 synthetic canonical verification

Former WP03 plan-only entry is historical. New unit/contract negatives cover YOLO
bounds, corrupt images, missing labels, complete vs unknown coverage, schema/types,
duplicate conflicts, transitive source+duplicate groups, deterministic config,
insufficient groups, missing/extra/duplicated fold entries and metadata tampering.
E2E repeats byte-identically across two roots; altered publication fails without
overwrite. Python3.13 grammar plus actual required3.13 CI; runtime/backend3.14.
Old seven-file WP02/Colab contract intact. [Results](reports/M1-WP03.md).
Actual Python3.13.18 CI51967193716 smoke PASS; full summary equals local evidence
on implementation6b1ede4. [Execution record](reports/evidence/M1-WP03-PY313-CI.json).
No real annotation accuracy or model benchmark claim.


Test pyramid: saf iş kuralları/unit çoğunluk, contract/integration kritik sınırlar, sınırlı E2E. CI deterministik, offline/synthetic fixtures; gerçek platform, GPU ve hassas veriye bağlı değerlendirme özel/manual. ML testleri yazılım doğruluğunun yerine geçmez; bilimsel değerlendirme ayrı. Gerçek CI yokken badge/başarı iddiası yok.

| Katman | Örnekler | Ortam |
|---|---|---|
| Unit | bbox/letterbox, maske ROI, interval, policy precedence, config, buffer | every PR |
| Contract | JSON schema, binary length, Python/TS golden, incompatible version, stale generation | every PR |
| Architecture | core framework import etmiyor, adapter sınırı, ML runtime bağımlılığı yok | every PR |
| Integration | FastAPI health/auth, fake model frame pipeline, model registry validation, timeout | every PR |
| Data | synthetic labeled fixture, archive path traversal, duplicate/split/leakage, class map | data changes |
| Model smoke | safe small fixture, fixed hash, finite output, export parity | model changes/manual |
| E2E | local HTML5 video, MV3 Chromium persistent context, controlled output | E2E job |
| Security / fault | origin/token, oversized decode, malformed input, disconnect, stale result, CPU worker failure | PR + M11 |
| Regression | baseline behavior and accepted model outputs with tolerances | changes |
| Benchmark | throughput, p95, memory, exposure, AV drift | manual target hardware |
| Academic | frozen test, real online examples, ablation | M12 private/approved environment |

## Safety test matrix (mandatory before protected playback claims)

| Scenario | Expected |
|---|---|
| initial video visible before model ready | blocked until source concealment + valid coverage |
| backend timeout/disconnect/process crash | neutral frame + mute; no raw fallback |
| seek/video changed while inference running | increment generation, cancel/flush, stale outputs discarded |
| no mask/empty/malformed or residual content | remove rejected, BLOCK or verified SKIP |
| scene risky but localized object removed | scene risk overrides REMOVE |
| unknown scene end/live stream | do not blind seek, block |
| queue full/slow inference | bounded memory/backpressure, unchecked frame never shown |
| audio when video blocked/skipped | mute/skip synced; resume only verified coverage |
| fullscreen/DPR/resize/tabCapture recapture | crop correct; no original visibility or loop |
| model hash incompatible / wrong taxonomy | not ready, fail closed |
| invalid request / cross-origin / invalid token | reject, no data leak |
| user explicitly exits protection | UI clearly unprotected; no silent auto-exit |

Use synthetic labeled fixtures (colored objects, generated moving shapes, safe clips) and fake detector to assert UI frame identity and timing, audio mute, stale generations. Tests with real harmful media only if ethical and approved, never in public CI/logs. Use Playwright Chromium extension persistent context; Chrome permissions/user gesture tests may require manual local run. Test true controlled source/processed player, not only screenshots of overlay. Negative tests cover harmless lookalikes and contexts.

## Test conventions

Arrange-act-assert, deterministic seeded fixtures, fake clock for timing logic, no sleeping/flaky network. Test behavior not private implementation. `pytest` and Vitest, Python Ruff/type checker, TS ESLint/tsc. Coverage candidate general ≥80%, safety/policy ≥95% after baseline; don't enforce arbitrary early thresholds over unimplemented code, set no regressions and critical branches tested; ratchet at M3/M8. No disabling failures to merge. E2E and GPU checks may be not-run with explicit reason; required gate fails if required applicable job failed/cancelled. Document manual checks and environment. Tests and results accompany each WP.

## Acceptance

WP complete if deliverables present, criteria demonstrated, relevant CI green (or explicitly blocked not complete), docs updated, no known critical issue. Milestone requires all in-scope WPs done, risks reviewed, evidence attached, changelog/roadmap/current-state synchronized. [AGENTS report](../AGENTS.md) and [milestone template](milestones/CLOSURE-TEMPLATE.md). A research experiment can complete with negative result if protocol and evidence delivered; it does not mean capability passed.

## M0 gerçek runtime privacy regresyonu

`tests/test_health.py::test_real_runtime_exception_privacy_and_recovery` gerçek
Uvicorn child sürecini production `main()` ve aynı logging config ile çalıştırır.
Sadece test child’ına sentetik failure route eklenir; production API’da yoktur.
UUID exception/query sentinelleri response/stdout/stderr’de aranır; 200 → güvenli
500 → tekrar 200, ERROR olayları, lifecycle logu ve child cleanup doğrulanır.
TestClient testi yalnız response/application log kontrolüdür, server log kanıtı değildir.

Startup monotonic 10 s deadline, HTTP timeout ve terminate/wait/kill sınırları
vardır. stdout/stderr geçici dosyalara yakalanır; PIPE dolma deadlock’u yoktur;
raw log kalıcı artifact yapılmaz. Port 8765 doluysa test başka süreci öldürmeden
hata verir. Mevcut pytest CI adımı Windows/Linux matrix’inde regresyonu çalıştırır;
yeni workflow ve tarayıcı otomasyon framework’ü eklenmedi.
[Kanıt raporu](reports/M0-WP02-REVIEW-REMEDIATION.md).

## M0-WP03 test sınırı

Environment/schema/missing optional package ve fake NVIDIA/Torch API testleri deterministiktir; fake GPU PASS actual GPU kanıtı değildir. Gerçek yerel stdlib CPU smoke ayrı raporlanır, actual Colab GPU NOT RUN ise açık kalır. Notebook validator temiz kaynak, outputs/count/attachment/metadata/credential/path/embedded-content negatifleri ve Git ignore sınırlarını test eder. Shared script grammar py311 AST ile kontrol edilir; bu gerçek3.11/3.12 execution yerine geçmez. [Rapor](reports/M0-WP03.md).


## M1-WP01 scoped-rights/history regressions

Synthetic metadata tests permit valid limited grants with optional redistribution
prohibited, but reject missing required retrieval/cloud rights, unfulfilled conditions,
missing human evidence/purpose/ethical scope and attempted readiness. Superseded
restricted/revoked grants no longer authorize anything. Committed-data tests assert
scope consistency/lifecycle, not reviewer=None for all time.

History tests exercise source retention/associations, immutable decision/condition/
revision prefixes, explicit supersession and base-digest notes. Temporary local Git
repositories test trusted-base selection, absent-registry bootstrap and fail-closed
missing refs, no network/media. Existing docs CI uses full history and event PR-base
SHA, digest-pinned durable reviewed-v1.json seed when main lacks a registry. See [contract](../datasets/registry/README.md)
for manual-dispatch/base-relative limits; no complete audit-history claim.

Final review regression scope: undated pending→dated satisfied/revoked retains the
original condition; missing/future human dates, reviewer/evidence, operation changes,
known-date regression and absent ethical approval fail. Temporary local Git repos run
real squash + branch deletion + --no-local clean clone: feature commits must be absent,
while the actual CLI passes for PR base/first-main-before and later v2 base. Missing or
altered seed fails closed. No remote data/network/GPU is used by these tests.
Local final review: 112 backend tests (58 registry/history), 2 extension tests PASS;
commands/environment and limitations in [final review report](reports/M1-WP01-FINAL-REVIEW-REMEDIATION.md).

## M1-WP02 offline safety regressions

Registry preflight before payload I/O, separate execution authorization, conservative
cloud-operation scope and outside-Git real staging are tested with fictitious grants.
All actual candidates remain governed by their real active permissions; no temporary
all-reviewers-null test invariant. Generated ZIP fixtures exercise traversal/absolute/
Windows paths, symlinks/special/reparse files, duplicates/case aliases, file-directory
collisions, encryption, unsupported compression, archive/member/total/count/ratio
budgets, wrong SHA256, CRC/truncation and empty archives. Deterministic manifests,
idempotent repeat, changed/extra file detection, no overwrite and failure cleanup tested.
Git index integration force-adds an ignored synthetic payload and must fail; unavailable
index fails closed. No real media/network/Drive/GPU is required. [WP02 evidence](reports/M1-WP02.md).

WP02 targeted regressions reject manifest symlink/junction and extra special files
BEFORE manifest read. POSIX CI creates real FIFOs at manifest/root/payload locations;
Windows uses controlled metadata fixtures (no native FIFO claim). Typed read traps
prove no manifest read on rejection. Existing valid repeat/foreign-file/tamper checks
remain. Full offline import graph parses with3.13 grammar AND is compiled/executed
by actual CPython3.13 in required docs CI. Python3.14 backend tests remain separate.
Safe report allowlist/extra private fields/exception omission, CPU-only pinned notebook,
explicit notebook inventory and source-only privacy rules tested. [Remediation](reports/M1-WP02-REVIEW-REMEDIATION.md).


Actual WP02 CPU-Colab user evidence is archived after existing report validation and exact seven-file SHA256 comparison to pinned GitHub bytes/local Git blobs. This is separate from CI/local smoke. [Acceptance evidence](reports/M1-WP02-COLAB-EVIDENCE-ACCEPTANCE.md); original historical test reports remain unchanged. WP03 synthetic test protocol is a plan only, no implementation.
