# Risk register

## M2-WP03 residual transport risks

Engine is an opt-in loopback research process, not an authenticated multiuser
service. Host/exact fixture Origin + random TTL token mitigate web/rebinding
access; local user/malware and compromised fixture remain outside this boundary.
Native processing cannot be forcibly interrupted by asyncio cancellation; busy
slot remains held, bounded queues fail closed. Whole process heap/OS socket buffers
are not a fixed two-frame bound. HTTP/WS process metrics exclude Chrome renderer.
Native integration is an independent gate, not replaced by Python RPC testing.
Real platform/first-frame/PiP/hostile DOM/audio/A-V/child-safe remain OPEN.
Manager owns supported-mode acceptance and milestone closure; developer supplies
[WP03 evidence](reports/M2-WP03.md). No WP04/model work is authorized by this record.

Targeted WP02: timeout cause attribution remains OPEN; original93-frame trace has
no visibility/callback history. New16-event bounded diagnostics and playing retry
mitigate an independently reproduced ordering gap, not prove historical cause.
Two-second watchdog unchanged. Developer owns120s/native event evidence, manager
owns supported-mode acceptance; audio/A-V and lawful real-platform gates OPEN.
[Targeted review](reports/M2-WP02-TARGETED-REVIEW.md).

## M2-WP02 controlled player residual risks

Owned-loopback concealment is not a security boundary against hostile page DOM/CSS,
first-frame exposure, PiP or platform UI. R01/CORS/DRM remains OPEN; no capture
bypass/fallback. Whole-tab recursion/crop/audio risks avoided in selected HTML5 path,
not proven solved for tabCapture. activeTab/scripting are temporary user-granted
capabilities; fixture allowlist is an application restriction, not a Chrome host
permission boundary. Background throttling can trigger honest BLOCKED; mute-only
audio has no audible routing/A-V sync evidence. Live-like fixture is not a live
network platform. Developer owns regressions/native evidence, manager owns supported
mode acceptance. [ADR012](adr/ADR-012-CONTROLLED-MV3-PLAYER.md),
[report](reports/M2-WP02.md). No child-safety claim; M2 stays OPEN.

## M1-WP03 residual risks

Exact hashes miss re-encoded/near duplicates. Declared completeness cannot find all
omitted boxes; real all-instance audit/old-negative re-annotation pending. Bad source
metadata may leak real data; fixture grouping is not real provenance proof.
Connected groups block known source/hash leakage; insufficient groups fail instead
of fake balance. Group ratios can differ from image ratios; report both counts.
Rights/consent/ethics/cloud/readiness open. Mask/event schema and model selection
remain deferred. [Contract](adr/ADR-010-SYNTHETIC-CANONICAL-DATA.md).


WP02 review mitigates two verified defects:3.14-only exception formatting in shared
tools (per-file3.13 targets + actual interpreter CI) and existing-manifest read before
full type inventory (lstat/no-follow before read, native POSIX FIFO regressions).
One actual CPU-only Colab3.13.18 synthetic run is now verified against seven pinned source hashes. Future Colab compatibility/quota, Drive access, human rights/ethics and concurrent mutation risks remain OPEN; this is no model-stack or real-ingestion approval. Runtime Python3.14 and M2 ownership are unchanged.

WP02 safety preparation: parser attacks mitigated by bounded ZIP path/type/CRC/size
checks, expected archive SHA256, private temporary extraction and immutable manifest
verification. No claim of hostile-concurrent-writer/crash durability or full DLP.
Actual rights/ethics/consent, source grouping/label quality, quota and Drive proof remain
OPEN; no risk closes because a synthetic smoke passed. Owner developer for parser/index
tests; user/provider/institution/advisor for external decisions. TAR/RAR/7z, real-media decode/annotation audit and transfer remain unsupported/NOT RUN. Actual CPU-only Colab synthetic execution is separately PASS; [proof](reports/evidence/M1-WP02-COLAB-SYNTHETIC.json).

Open risks as of 3 Dec 2026. Probability/impact qualitative initial estimates; evidence updates each WP. Owner `developer` = user/authorized agent; `advisor` = academic approval; `manager` = planning/review. No risk declared closed without evidence.

| ID | Risk | Likelihood / impact | Mitigation and fallback | Gate / owner |
|---|---|---|---|---|
| R01 | CORS/DRM limits real video capture | H/H | M2 early controlled/real/tabCapture tests; no bypass, mark unsupported | M2 developer |
| R02 | raw video/audio leak or capture recursion | H/H | separate output, conceal/mute, generation gate, block; not safe if failed | M2/M9 developer |
| R03 | no future frames for skip | H/H | known interval seek only; conceal+scan or pause; live no future seek | M7/M9 developer |
| R04 | CPU below incoming throughput | H/H | profile, lightweight/ROI/ONNX, bounded buffer, block/pause, compare GPU | M10 developer |
| R05 | dataset unavailable, weak/incorrect label | H/H | audit multiple alternatives, safe small pilot, restricted status | M1 developer |
| R06 | license/ethics/age ambiguity | H/H | hard gate, no CSAM, approved source, advisor review, no cloud unless allowed | M1 advisor |
| R07 | Colab quota/preemption/VRAM | H/M | local staging, checkpoint/resume, smaller models, user-approved alternative | M4 developer |
| R08 | model FN / domain shift | H/H | class/temporal validation, negatives, uncertainty, limitations | M4/M7/M12 developer |
| R09 | inpainting residual/flicker/artifact | H/H | mask/ROI checks, video method comparison, block fallback | M6 developer |
| R10 | train/test leakage | M/H | group split, duplicates cross-dataset, frozen test | M1/M12 developer |
| R11 | public repo secret/weights/data leak | M/H | ignore, scanning, private storage, review, rotate | M0/M11 developer |
| R12 | malicious origin or model artifact | M/H | token/host/origin, SHA, decode limits, untrusted weights excluded | M2/M11 developer |
| R13 | overengineering / scope creep | H/M | single distribution, P0/P1, no unneeded infrastructure, WP gates | all manager |
| R14 | literature novelty overclaimed | M/H | verify related work, precise contribution, advisor review | M0/M12 advisor |
| R15 | project name/owner/license ambiguity | M/M | temporary name, explicit owner and license decision before public code | M0 user |
| R16 | AV synchronization drift | H/H | media timestamps, controlled player, mute/seek/reset tests | M9/M10 developer |
| R17 | real platform changes | M/H | capability tests, adapters, limited supported list, no CI reliance | M2/M9 developer |
| R18 | schedule and thesis delayed | H/H | M1/M2 early, one object+one scene, freeze features April, May/June experiments | manager |
| R19 | model release incompatibility | M/H | compatibility manifest, hash, rollback/block | M4/M13 developer |
| R20 | GPU/Drive private resource access unavailable to agent | M/M | user-run authorized notebooks/commands; report blocker, no invented results | M1/M4 user |

For each new risk add trigger, mitigation, residual risk, evidence date and status. Critical risk blocks protected release. Negative research result is valuable but not a pass of an unmet capability.

## M0 foundation bulguları — 2026-12-03

R11: ignore ve yayın denetimi uygulanıyor, secret scanning/push protection uzakta enabled olarak okundu; son kanıt raporda. R15: ad ve owner kesin, kaynak lisansı/kurum hakları açık. Python 3.11 executable Windows tarafından engellendi; mevcut Python 3.14 ile test edildi, eğitim uyumluluğu henüz bilinmiyor. GitHub Projects ek OAuth scope istiyor; kapsam genişletilmedi. Bu bulgular video güvenliği risklerini kapatmaz.

Son doğrulama: restore CI 47103912395 success, kasıtlı hata 47103480423 gate failure. Main ruleset 28654954 active; o ilk uygulama raporunda kritik blocker kalmadığı kaydedilmişti; sonraki review P1 log sızıntısı buldu. R01–R10 ve video/ML güvenlik riskleri bu teslimde çözülmüş sayılmaz.

## Review remediation riskleri — 2026-12-03

| ID | Bulgu / durum | Önlem ve kalan sınır | Atanan paket |
|---|---|---|---|
| R21 | P1: sanitized 500 sonrası Uvicorn traceback’inde exception verisi; REPRODUCED → FIX IMPLEMENTED / ACCEPTED (9421c49) | Default log sink exception alanlarını sanitize eder; gerçek süreç regression. Özel logger/config kapsam dışı | M0-WP02 remediation, #2 |
| R22 | Python 3.14 runtime ile PyTorch/OpenCV/ONNX Runtime/OpenVINO ve aday modellerin uyumu UNKNOWN | Uyumluluk matrisi ve Colab/runtime karar kanıtı; Windows Application Control aşılmaz, burada sürüm/ML değişmez | M0-WP03, #3; NOT STARTED |
| R23 | Global *.ipynb ignore planlanan source notebook tracking’i engelliyor | Sonraki pakette onaylı ml/notebooks kaynaklarını track et; checkpoint/output/credential/private path/sensitive data hariç tutma testleri | M0-WP03, #3; NOT STARTED |

[Remediation kanıtı](reports/M0-WP02-REVIEW-REMEDIATION.md); M0-WP02 teknik kabulü 9421c49 için verildi; foundation merge ayrı doğrulanacak. Video/ML güvenlik riskleri bu düzeltmeyle kapanmış sayılmaz.

## M0-WP03 kanıt güncellemesi

R21 ACCEPTED ve foundation PR #35 merged. R22 source/metadata matrix + ADR-007 ile
runtime/training sınırı belirlendi; legacy aday actual import/ops/CPU/CUDA uyumu hâlâ
açık. R23 tek source notebook allowlist + output/metadata/credential/path validator
ve pozitif/negatif testlerle engineering açısından giderildi; semantic/obfuscated
veri riski için diff review gerekir. R20 actual Colab/GPU execution kanıtı 2026-12-11
free T4 Torch CPU/CUDA PASS, actual cuda:0 ve exit0 ile sağlandı; authentication blocker
çözüldü. Gelecek free GPU kota/availability riski sürer. Formal M0 closure manager
review bekler; model-stack approval değildir. M1/M2 başlatılmadı.

## M1-WP01 metadata denetimi — 2026-12-11

R05/R06 açık: public license/link actual payload access, ownership/consent/cloud/derived-model
onayı değil. RWF privacy withdrawal, VID article-vs-data license, per-image COCO/OI
rights ve SVAD research forms gate’leri [audit](datasets/M1-WP01-AUDIT.md).
R10 açık: VID originals/masked copies, same actors/trailers/film/source ve augmentation
yüzünden leakage; actual dedup/group/split WP03. Annotation completeness, masks ve
exact interval gaps ölçülmedi. Owner: developer metadata/technical audit; advisor/user
rights/ethics/age scope. R20 GPU smoke M0’da kanıtlandı; future quota/Drive izinleri açık.
No ingest/mount/purchase. Schema yüksek skoru rights gate yerine geçirmez.


## M1-WP01 review correction

P1 blanket rights approval and temporary reviewer=None test invariant corrected:
operation-specific gates, fulfilled license conditions and scoped human evidence;
revoked/restricted grants cannot authorize. Rights/ethics/age still PENDING; no risk
closed by schema alone. P2 base-relative history enforced in PR CI, with explicit
digest-pinned durable v1 bootstrap while main lacks registry; omitted facts/workflow edits/human
identity and unmerged intermediate histories still require review. LIRIS EULA
institutional/access/publication and per-film license risks documented separately.

Final review: null-date pending transition bug corrected without inventing historical
dates or relaxing human/ethical gates. Squash/deleted-feature bootstrap availability
risk mitigated by committed hash-verified metadata seed, tested in a clean clone with
no feature objects. Missing/corrupt seed or missing trusted base fails closed; code/hash
changes and legal authenticity still require review. Research-only M1/M4/M7 proposals
add annotation QC, re-annotation of old negatives, negative transfer/catastrophic
forgetting and compute-budget risks; no model choice/training or new permission.

## M2-WP01 — 2026-12-26

R01/R17: controlled HTML5/rVFC capture and cross-origin Canvas rejection tested in
real Chromium. Permitted third-party online source NOT RUN; platform support and
access/rights remain open. Trigger: taint/encrypted/source change; capture stops,
no permission escalation or DRM bypass. Owner: developer evidence, manager scope.
R03/R16: measured only 320x180 capture micro-cost/callback FPS; no AI/E2E/audio
synchronization proof. rAF callbacks can repeat decoded pixels; cannot claim60 video FPS.
R11/R12: no capture transport/storage/logging; zero-permission manifest unchanged.
Only a self-generated silent test fixture saved locally for the CORS check; no
media committed. Pixel limit and single callback bound memory but browser decoder
resource use and hostile-media safety remain unverified.
R24: source visible and no analysis/concealment. Explicit research/unprotected
warning required; protected child-safe use unsupported. Mitigation: separate
research page, no automatic injection. Residual: this spike is never child protection.
R25: local Pyright launcher blocked by Windows Application Control. No policy
change or test bypass; exact-head standard CI result required. Manager review and
online authorization remain open. [Evidence](reports/M2-WP01.md).

## M2-WP01 targeted review — 2026-12-26

CORS probe timeout could classify unexpected readable frames as NOT RUN. Fixed:
first delivered frame immediately FAIL, decoded source without expected denial at
timeout FAIL; no decoded source may be NOT RUN. Nine mocked CORS lifecycle/result
regressions and four bounded online-probe regressions pass. R01/R17 now have one
expressly authorized CC0 Wikimedia file tested via normal HTML5 anonymous CORS in
native Chrome. Other platforms/access/DRM remain unverified; no bypass or fallback.
R03/R16 remain open: short1080p sample is not sustained throughput/A-V evidence.
R24 raw view remains unprotected; loaded-MV3 smoke and independent review pending.
M1 actual Colab/technical acceptance/PR57 merge and rights gates preserved after
main d59c57c import. No M1-WP03 work performed. [Review](reports/M2-WP01-TARGETED-REVIEW.md).
