# CURRENT STATE — 2026-12-27

## Güncel M2-WP03 — bağımsız yetkiyle araştırma

Manager PR61 exact3353eba/CI52089715956 teknik kapsamını ACCEPTED değerlendirdi.
Koruma/head/CI değişmediği doğrulanarak protected squash main
`9ff725a4a02a586bca79e1890742e953a24399b6` yapıldı; push
[CI52093276589](https://github.com/Nisa-q/safe-vision/actions/runs/52093276589)
SUCCESS. Sonra aynı backend worktree'de `codex/m2-wp03-frame-transport` açıldı.
M1 worktree/PR60/veri/hak/kabul durumu değiştirilmedi.

WP03 issue10/REQ-07/08/09/11/16/17:0.0.4 MV3 opt-in binary HTTP/WS→local
OpenCV→ayrı Canvas araştırması. Session/gen/clock sözleşmesi, bounded latest-frame
backpressure, auth/Host/Origin ve nötr hata çıkışı; [rapor](reports/M2-WP03.md),
[ADR013](adr/ADR-013-LOCAL-BINARY-FRAME-TRANSPORT.md),
[Türkçe Chrome rehberi](testing/M2-WP03-MANUAL.md).
WP03 PARTIAL; manager kabulü/gerçek platform/audio-A/V ve M2 exit gate'leri OPEN.
[Draft PR62](https://github.com/Nisa-q/safe-vision/pull/62); native Chrome motor
entegrasyonu görünür pencere/reload/Start erişimi beklediği için NOT RUN/BLOCKED.
265 backend/71 extension yerel PASS; gerçek süreç benchmark14 koşu ve kaynak
SHA256 kanıtları raporda. Bunlar native veya platform kanıtı değildir.
WP02 teknik kapsam ACCEPTED/MERGED, genel WP02 PARTIAL; tarihsel93-kare neden
UNKNOWN, hidden unsupported/BLOCKED, watchdog2000ms aynı. Sonraki paket/model,
v0.1 release veya M2 kapanışı yok. Aşağıdaki pending/no-WP03 ifadeleri tarihsel
snapshot'tır; güncel yetki yukarıdaki kayıttır.

## M2-WP02 targeted manager review

Manager e69a913/CI52015691955 ve247 backend/57 extension PASS sonuçlarını bağımsız
doğruladı: teknik geliştirme alt kapsamı ACCEPTED; genel WP02 PARTIAL.
0.0.3 / implementation56b5859 yeni playing retry ve bounded tanılama ekler;
watchdog2000ms değişmedi.61 extension/247 backend yerel PASS. Özgün93-kare olayının
kök nedeni UNKNOWN; yeni mock ordering reproducer bu olaya nedensellik kanıtı değildir.
[Hedefli rapor](reports/M2-WP02-TARGETED-REVIEW.md) yeni native120s/sayısal gate'leri
ayrı kaydeder: ajan native VOD152.413s/2659 kare/17.4394FPS ve live-like144.847s/
2806 kare/19.3653FPS PASS. Seek/generation, resize,100→110→100 zoom/DPR restore,
Restart öncesi SOURCE_CHANGED/BLOCKED ve nötr output PASS. Yeni hidden negatif
kontrolde pending callback/2421.9ms starvation → FRAME_TIMEOUT/BLOCKED; ham fallback
yok, background continuity FAIL/unsupported. Bu eski93-kare nedenini kanıtlamaz.
Yeni review bağımsız manager değerlendirmesi bekler. PR61 draft,
M2/issue9 OPEN; WP03/transport/model yok. M1 kaynak/kabul/hak/Colab/veri gate'leri
korunur. Önceki aşağıdaki snapshot manager kabulünden önceki tarihsel kayıttır.

## M2-WP02 e69a913 teslim snapshot'ı

M2-WP01 COMPLETE/ACCEPTED/MERGED: PR58 protected squash main
`23edae0fd9a7e5ecfb6402aa84cd2a1653088867`;
[son PR CI51970435198](https://github.com/Nisa-q/safe-vision/actions/runs/51970435198)
ve [main CI51970714897](https://github.com/Nisa-q/safe-vision/actions/runs/51970714897)
5/5 SUCCESS doğrulandı. M1 PR59 kaynak/test/kanıtları aynen korunarak yalnız ortak
belgeler uzlaştırıldı; M1 ADR010 korunur, M2 HTML5 ADR011 oldu.

Bu başarılı A gate'inden sonra aynı backend worktree'de ayrı
`codex/m2-wp02-controlled-capture` main23edae0'dan açıldı. WP02 **PARTIAL**,
issue9 / REQ-07/08/09/11/16/17: opt-in loaded-MV3, kendi sessiz VOD/live-like
fixture'ı, tek-video capture, ayrı deterministik Canvas ve araştırma concealment.
0.0.2 yalnız activeTab/scripting; tabCapture/offscreen gerekmiyor ve uygulanmadı.
[Rapor](reports/M2-WP02.md), [ADR012](adr/ADR-012-CONTROLLED-MV3-PLAYER.md),
[Chrome rehberi](testing/M2-WP02-MANUAL.md). 57 extension/247 backend yerel test PASS;
ajan native UI otomasyonu kullanıcı Escape sonrası BLOCKED. Kullanıcı-assisted
son VOD JSON: ilk93 kare FRAME_TIMEOUT (kesintisiz capture FAIL), foreground
Restart/Pause494 kare/33.399s/14.7608FPS/mean2.0413ms PASS kısa örnek.
Live-like195 kare/9.934s/19.5285FPS, removal BLOCKED, reload cleanup ve fullscreende
gri Canvas kullanıcı-assisted smoke PASS. Diğer native gate'ler raporda NOT RUN;
timeout nedeni açık. Önceki373 kare gözlemi
son artifact benchmark'ı değildir. Bağımsız manager kabulü beklenir; WP02 merge
edilmez, issue9/M2 OPEN, WP03/transport/model başlamadı. Hedef çevrimiçi video
eklentisi olarak tanımlanmaya devam eder; video upload akışı eklenmedi.
YouTube/canlı platform desteği ve güvenli çocuk oynatımı doğrulanmadı.

M1 synthetic teknik subset ACCEPTED/MERGED; full M1-WP03 PARTIAL,
training_ready=false ve hak/etik/advisor/Drive/gerçek veri gate'leri açık.
Aşağıdaki önceki tarihli pending/draft/planned kayıtlar tarihsel snapshot'tır.

## Güncel kabul ve entegrasyon

M2-WP01 **COMPLETE / ACCEPTED**: manager accepted da62203 ve CI51967179070;
native kontrollü/lifecycle/CORS/CC0 online PASS. Kullanıcı-loaded MV3 popup smoke
manager tarafından PASS doğrulandı; ajan rerun değildir, kişisel görüntü yayımlanmadı.
[Kabul/entegrasyon kaydı](reports/M2-WP01-ACCEPTANCE-INTEGRATION.md).
PR58 için yalnız main uzlaştırma/belge/ADR değişiklikleri ve başarılı son CI
sonrasında korumalı squash merge yetkili. M2 milestone OPEN; WP02 ancak merge ve
yeni main push CI PASS sonrasında ayrı branch'te başlayabilir; WP03 yetkili değil.

Main54d2b81 (PR59) ve CI51968946428 SUCCESS doğrulandı. M1-WP03 synthetic technical
subset ACCEPTED/MERGED; full WP03 PARTIAL/training_ready=false; M1 gerçek hak/etik/
advisor/Drive/veri gate'leri açık. M1 ADR-010 korunur, M2 HTML5 ADR'si ADR-011'e
taşındı. Aşağıdaki eski PARTIAL/NOT RUN/draft durumları tarihsel snapshot'lardır.

## M2-WP01 targeted review — güncel teslim

Genel WP01 **PARTIAL** kalır. Manager önceki head6e3a9fb kontrollü capture
kanıtını bağımsız doğruladı. CORS probe artık beklenmeyen kareyi hemen FAIL yapar;
decoded veri sonrası red eksikliği de FAIL, gerçekten decoded kare yoksa NOT RUN.
13 yeni regresyon ile33 extension testi; main uzlaştırması sonrası176 backend
testi PASS. Native Chrome'da kontrollü/lifecycle, gerçek CORS reddi ve yalnız
yetkili CC0 Wikimedia Bumblebee dosyasından1920×1080/35 kare capture PASS.
[Güncel review raporu](reports/M2-WP01-TARGETED-REVIEW.md),
[native kanıt](reports/evidence/M2-WP01-NATIVE-REVIEW-2026-12-26.json).
Tek online dosya sonucu diğer platformlara genellenmez. Yeni review manager kabulü
PENDING; PR58 draft/unmerged, issue8/M2 milestone açık; WP02/03 başlamadı.
Loaded-MV3 smoke kullanıcı adımı olarak NOT RUN, başka extension yüklemesi değiştirilmedi.

PR57'nin main `d59c57c3493a1fa72a60b8a307733fc7868f7bce` squash merge'i
doğrulandı; bu main yalnız M2 branch'ine normal `d74ec85` merge commit'iyle alındı.
M1-WP02 teknik hazırlığı ACCEPTED/MERGED, gerçek kullanıcı CPU-Colab kanıtı PASS;
genel paket PARTIAL, rights/ethics/advisor/Drive/gerçek ingestion gate'leri açık.
Aşağıdaki eski draft/unmerged/M2 NOT RUN ifadeleri bu güncel kayıttan önceki
snapshot'lardır. M1 worktree, M1-WP03 geliştirmesi ve898d değiştirilmedi.

## Güncel M2-WP01 teslimi — önceki M2 plan kayıtlarını supersede eder

M0 CLOSED. Kullanıcı/proje sahibi/manager kararıyla M2, M1 veri/model işlerinden
bağımsız paralel yürütülür; M1 kapanışı ön koşul değildir. M1 ayrı çalışma alanında
devam eder; aşağıdaki M1 kayıtları bu branch'in9af1cf3 tabanından gelen tarihsel
snapshot'tır, paralel M1 durumunu geriye götürmez. M1 worktree/PR57 ve898d değişmedi.

M2-WP01 **PARTIAL**: HTML5 rVFC/Canvas modülü, sessiz kontrollü fixture, gerçek
in-app Chromium'da üçer yöntem ölçümü, lifecycle ve gerçek CORS taint reddi PASS.
İzinli gerçek üçüncü taraf online kaynak ve manager kabulü PENDING. Extension
manifest'i sıfır izinli MV3 olarak kaldı; otomatik site injection/transport/model yok.
Raw görünüm protection değildir. [Rapor](reports/M2-WP01.md),
[kanıt](reports/evidence/M2-WP01-BROWSER-2026-12-26.json),
[Chrome adımları](testing/M2-WP01-MANUAL.md),
[ADR-011](adr/ADR-011-HTML5-CAPTURE-SPIKE.md).
[Draft PR58](https://github.com/Nisa-q/safe-vision/pull/58); implementation2331f70.
Son CI ref'i rapor ve PR açıklamasında; merge/issue8 kapanışı yapılmaz.
M2 milestone açık, M2-WP02/WP03 başlamadı. Önceki “M2 yetkisiz/başlamadı” ifadeleri
2026-12-26 öncesindeki kararları anlatır.

## M1 kayıtları — main üzerinden uzlaştırılmıştır


## Current M1-WP03 synthetic delivery - 2026-12-26

PR57 accepted head48486e94df365cd2eeb52bb9b1c448d7071431a3 and CI51927674102
5/5 SUCCESS rechecked before protected squash merge. Main is
d59c57c3493a1fa72a60b8a307733fc7868f7bce; actual main push
[CI51928934831](https://github.com/Nisa-q/safe-vision/actions/runs/51928934831)
5/5 SUCCESS. Squash-only/branch rules unchanged; issue5 and M1 OPEN.
WP02 synthetic/CPU-Colab subset ACCEPTED/MERGED; whole WP02 PARTIAL.

Separate codex/m1-wp03-canonical-data implements version1 synthetic canonical/YOLO,
completeness, exact dedup/conflicts, connected source+duplicate split and leakage
regressions. [WP03 report](reports/M1-WP03.md),
[contract](adr/ADR-010-SYNTHETIC-CANONICAL-DATA.md),
[user decisions/pending rights](datasets/M1-WP03-RIGHTS-AND-RESEARCH-DECISIONS.md),
[preferred private Drive plan](datasets/PRIVATE-DRIVE-ORGANIZATION-PLAN.md).
[Draft PR59](https://github.com/Nisa-q/safe-vision/pull/59): implementation6b1ede4,
[CI51967193716](https://github.com/Nisa-q/safe-vision/actions/runs/51967193716)5/5 SUCCESS;
actual Python3.13.18 report fully matches local evidence. Final documentation head
is separately checked in PR59 CI; code/fixture fingerprints unchanged.
Whole WP03 PARTIAL; synthetic subset awaits independent manager draft review.
Rights/ethics/advisor PENDING; Drive/real ingestion/training NOT RUN;
training_ready=false. M2 untouched; next package not started.

## Historical progress below - superseded by current state above


## M1-WP02 real Colab evidence acceptance

Actual user CPU-only Colab run: Python3.13.18, source45d8bb5fc122656cf5d8a6362baba501c469fa96, tracked_changes=false, source/syntax/synthetic_repeat PASS. [Original validated JSON](reports/evidence/M1-WP02-COLAB-SYNTHETIC.json) and [acceptance report](reports/M1-WP02-COLAB-EVIDENCE-ACCEPTANCE.md). All seven SHA256 values match pinned GitHub source bytes and local Git blobs. Synthetic/Colab technical subset COMPLETE; whole WP02 PARTIAL, independent delivery review pending, PR57 DRAFT/unmerged. Real data rights/ethics PENDING; Drive/real ingestion NOT RUN.

[WP03 synthetic-only technical plan](datasets/M1-WP03-SYNTHETIC-TECHNICAL-PLAN.md) prepared, implementation NOT STARTED; needs a separate manager prompt. No real readiness promotion or M2 changes.

M1-WP02 targeted remediation (PR57, still DRAFT/PARTIAL): per-file Python3.13 tooling,
full no-follow/lstat staging inventory before reads and pinned CPU synthetic notebook
ready. Core45d8bb5fc122656cf5d8a6362baba501c469fa96 / [CI51772060501](https://github.com/Nisa-q/safe-vision/actions/runs/51772060501)
5/5 SUCCESS, actual CPython3.13.18 syntax+repeat smoke+index guard PASS. Local3.13
unavailable; runtime remains3.14.2. [Targeted report](reports/M1-WP02-REVIEW-REMEDIATION.md),
[user Colab steps](datasets/M1-WP02-COLAB-SMOKE.md). Actual CPU-only Colab now PASS: user supplied the real JSON, manager independently verified it, and schema/source/hash checks below are complete. Real rights/ethics remain PENDING; Drive/real ingestion NOT RUN; no merge. M2 is separately managed and untouched.

M0 **FORMALLY CLOSED** 2026-12-11; all three work packages ACCEPTED/MERGED.

| Paket | Uygulama / kabul / merge | GitHub |
|---|---|---|
| M0-WP01/02 + privacy | COMPLETE / ACCEPTED / MERGED | #1/#2 closed; PR35 merged |
| M0-WP03 | COMPLETE / ACCEPTED / MERGED | #3 closed; PR42 merged |
| M1-WP01 | PARTIAL; technical scope ACCEPTED/MERGED; user research preferences approved; advisor/rights/ethics pending | #4 OPEN; PR49 squash MERGED |
| M1-WP02 | PARTIAL; synthetic/CPU-Colab technical preparation COMPLETE, evidence verified; real rights/ethics/Drive/ingestion still open | #5 OPEN; codex/m1-wp02-safe-ingestion; PR/CI in delivery |

PR42 main `c5482ff3eda340e0de26f33ec0c4c9e44a5e8e8d`, main CI48737207029 SUCCESS.
M0 milestone CLOSED at2026-12-11T07:34:42Z; [formal proof](reports/M0-CLOSURE.md).
M1-WP02 limited offline preparation started only after successful main CI. M1-WP03/M2/model/train
not started. User untracked methodology preserved/unpublished.

## Güncel merge ve kontrollü WP02 kanıtı

PR49 son karar head01828aaf56ee4e2d5fe6663fa19cbb83881d9a83 için
[CI51767142495](https://github.com/Nisa-q/safe-vision/actions/runs/51767142495)5/5 SUCCESS
sonrası squash merge yapıldı: main9af1cf371b9d404e3dd08e93588e8d09deb5066e.
[Gerçek main push CI51767424798](https://github.com/Nisa-q/safe-vision/actions/runs/51767424798)
5/5 SUCCESS; ilk main push'ta kalıcı v1 seed history PASS logu doğrulandı.
Ruleset/squash-only değişmedi; issue4 ve M1 milestone OPEN. M0 CLOSED reconciliation
artık main'de; önceki aşağıdaki preparation/openPR kayıtları tarihseldir.

WP02 issue5 için ayrı codex branch'te offline scoped preflight, SHA256, bounded safe ZIP,
atomik/content-addressed staging+manifest, Git index payload guard ve self-generated
sentetik smoke var. Gerçek CLI yalnız preflight/synthetic-smoke sunar.17 adayda
gerçek grant yok; registry/karar özeti/provider taslakları değiştirilmedi.
[Plan ve manuel adımlar](datasets/M1-WP02-INGESTION-PLAN.md), [ADR009](adr/ADR-009-OFFLINE-INGESTION.md),
[teslim](reports/M1-WP02.md). DVC deferred; yeni dependency yok. No download/Drive/OAuth/
mesaj/satın alma/eğitim. WP02 PARTIAL, bağımsız teslim kabulü ve gerçek dış kapılar bekliyor.

Aşağıdaki eski durumlar tarihsel ilerleme kaydıdır; güncel durum yukarıdaki tablo ve kanıttır.


Foundation [PR #35](https://github.com/Nisa-q/safe-vision/pull/35) squash merge:
`0c0ea545d4497a1dba1506cf23b7bf2175f298c4`.
[Exact final PR CI 47111472107](https://github.com/Nisa-q/safe-vision/actions/runs/47111472107)
ve [main push CI 47112235518](https://github.com/Nisa-q/safe-vision/actions/runs/47112235518)
SUCCESS. Yerel main fast-forward eşitlendi; 7 root +59 docs Markdown belgesi
remote main blob’larıyla birebir karşılaştırıldı; docs artık default branch’te.
İngilizce README kapsam/plan/gerçek özellikleri ayırır, planned Mermaid ve main CI badge içerir.

M0-WP03 branch: `feat/m0-colab-readiness`, merged main’den oluşturuldu. Preflight
CLI `scripts/environment_check.py`, notebook validator, source notebook ve
inspection-only profile var. Notebook core source SHA `8b15285e29e4e5146dba31d98e6f5f94366e5390`.
Python3.14.2 runtime kaldı; yeni ağır dependency yok. [Matris](ENVIRONMENT-COMPATIBILITY.md),
[ADR-007](adr/ADR-007-RUNTIME-TRAINING-ENVIRONMENTS.md), [WP03 raporu](reports/M0-WP03.md).

Yerel gerçek stdlib CPU smoke PASS; Torch CPU/GPU NOT RUN (kurulu değil),
nvidia-smi MISSING. Fake GPU testleri hardware execution kanıtı değildir.
2026-12-11: kullanıcı girişi sonrası exact pinned notebook ücretsiz T4 üzerinde
çalıştı: stdlib CPU/Torch CPU/Torch CUDA PASS, actual cuda:0, exit0. Python3.13.18,
Torch2.14.1+cu130, driver580.82.07, driver CUDA max13.0 ve Torch build CUDA13.0.
[Sanitize ölçüm](reports/evidence/M0-WP03-COLAB-2026-12-11.json); authentication blocker
çözüldü. Runtime serbest bırakıldı; ücret/Drive/model/data install yok. Training stack
approved=false; recommended3.12 baseline ile actual3.13 uyuşmazlığı kaydedildi.
Önceki implementation head
`35a016bd1bba659c4cbc1528264a466f959f52c9` için [CI47116598478](https://github.com/Nisa-q/safe-vision/actions/runs/47116598478)
beş iş SUCCESS; [PR #42](https://github.com/Nisa-q/safe-vision/pull/42) final head/checks kaynağıdır.
[Closure adayı](reports/M0-CLOSURE-CANDIDATE.md) tarihsel hazırlık; [formal closure](reports/M0-CLOSURE.md) gerçek sonuçtur.
[Research queue / M1-M2 girişleri](research/VERIFICATION-QUEUE.md) hazır; yalnız M1-WP01 yetkili, M2 başlamadı.

Çalışan ürün hâlâ health-only loopback API + izinsiz durum popup’ıdır. AI/capture/
inpainting/skip/model/data/training/Drive/release yok. Manual Chrome popup smoke
NOT RUN/non-blocking: önceki native tool policy stop’u tekrarlanmadı; manifest
metni gerçek popup kanıtı sayılmaz. Kaynak kod lisansı/kurum hakları açık.

Önceki iki implementation/remediation raporu tarihsel olarak değişmeden korundu.
Main ruleset/ci-gate/squash/least privilege korunur. PR42 squash merge/M0 closure exact head/main CI sonrası gerçekleşti;
M1 PR kendi kabulü olmadan merge edilmeyecek.

## M1-WP01 ilk uygulama — 9fab149 tarihsel özeti

17 metadata-only aday/27 primary source; JSON registry + stdlib validator + sentetik
testler ve mevcut docs CI job’unda validator. Hak/etik gate teknik skordan bağımsız;
unknown=null, tam skor yoksa toplam yok. Hiçbir dataset payload indirilmedi/inspect
edilmedi. [Audit/decisions](datasets/M1-WP01-AUDIT.md), [rapor](reports/M1-WP01.md).
Yerel methodology dosyası unchanged/untracked; [governance map](DEVELOPMENT-GOVERNANCE.md).
M1 PR acceptance pending; #4 açık. M1-WP02/M2/training/Drive/purchase yok.

Dedicated [M1 PR49](https://github.com/Nisa-q/safe-vision/pull/49); implementation
`fce9c2b5d8a756491b807cc9bfc6a457e57b1376`; exact final-head CI in PR checks.


## M1-WP01 review remediation — 2026-12-11

PR49 manager review CHANGES REQUIRED; package remains PARTIAL. Schema2 scoped
rights/conditions/revocation and trusted-base history CI implemented;17 candidates,
37 source observations (old27 retained+10 focused observations), no actual grants.
[Decision brief](datasets/M1-WP01-DECISION-BRIEF.md), [follow-up](datasets/M1-WP01-RIGHTS-FOLLOWUP.md),
[remediation report](reports/M1-WP01-REVIEW-REMEDIATION.md).7–12/cigarette/physical
violence (fear alternative) manager proposals, all user/advisor decisions PENDING.

M0 GitHub closure is verified. **Main c5482ff still contains closure-preparation docs**;
actual closure-report reconciliation lives in this OPEN PR49, not yet merged to main.
No change to historical M0 evidence. User methodology unchanged/unpublished.

Remediation implementation `0d6fa0ba5039075665f52b42e23ba0cd8454434e`,
[CI48747609602](https://github.com/Nisa-q/safe-vision/actions/runs/48747609602)
5 jobs SUCCESS; trusted-base comparison gerçekten PASS. Final doc head checks PR49’da.

## M1-WP01 limited final review remediation

Başlangıç head9de874e remote PR49 ile doğrulandı. Null-date pending condition artık
tarih uydurmadan append-only satisfied/revoked insan kararıyla supersede edilebilir;
known-date chronology/reviewer/evidence/ethics gate'leri korunur. Bootstrap kalıcı
digest-pinned v1 metadata dosyasından okunur; squash + deleted branch + clean clone
regresyonu gerçek CLI ile PASS, eski feature object gerekli değil. Eksik baseline
fail-closed. Yerel 112 backend (58 registry/history) +2 extension test PASS.
[Final rapor](reports/M1-WP01-FINAL-REVIEW-REMEDIATION.md); exact latest-head CI PR49
checks/teslimde doğrulanacak, önceki CI yeni değişikliklerin kanıtı sayılmaz.

M1/M4/M7 için offline SAM annotation/instance segmentation, ayrı vs shared-backbone
multitask ve incremental vs joint fine-tuning yalnız PROPOSED deney planlarıdır.
17 gerçek adayın metadata/izinleri, karar özeti/provider taslakları değişmedi;
hak/etik/yaş/kategori ve bağımsız manager kabulü PENDING, M1-WP01 PARTIAL.
PR49 açık/unmerged, issue4 açık; M1-WP02/M2 veya eğitim başlatılmadı.

## Güncel manager kabulü ve kullanıcı kararları (önceki pending önerileri supersede eder)

Manager dfd1d93554c1b7f1cdaf21f71ab5e2cf0ebe20e8 ve CI51766106068'i bağımsız
inceleyerek son tarih geçişleri/squash-safe bootstrap dahil teknik kapsamı ACCEPTED
olarak bildirdi. Kullanıcı7–12 yaş, sigara ve fiziksel şiddet/kavga araştırma yönünü;
CigDet birincil nesne, UBI-Fights/VID olay adaylarını onayladı. Bunlar dataset kullanım,
etik, danışman veya nihai taxonomy onayı değildir.17 adayda gerçek grant yok.
[Karar ayrımı](datasets/M1-WP01-DECISION-BRIEF.md).

Bu commit yalnız kabul/karar kayıtlarını günceller; teknik implementasyon değişmez.
PR49 için tüm kontroller ve yeni head CI sonrası squash merge yetkili; main CI PASS
olmadan WP02 başlamaz. Issue4 ve M1 milestone açık, WP01 PARTIAL kalır. Issue5 için
ayrı branch'te yalnız sentetik/offline ingestion hazırlığı bağımsız olarak yetkili;
gerçek retrieval/Drive erişimi/mesaj/eğitim veya WP03/M2/model yetkisi yoktur.
