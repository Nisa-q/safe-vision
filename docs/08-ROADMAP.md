# 08 — Master roadmap

## Güncel WP03 ve WP02 kabul/entegrasyon — 2026-12-27

WP02 targeted technical ACCEPTED (3353eba/CI52089715956), PR61 MERGED protected
squash main9ff725a; main pushCI52093276589 SUCCESS sonrası bağımsız WP03 yetkisi
uygulandı. WP02 genel PARTIAL; platform/audio/A-V/child-safety açık.
WP03 issue10: opt-in0.0.4 HTTP/WS binary local engine, OpenCV dummy roundtrip,
bounded queue/session/generation/clock/auth, gerçek süreç karşılaştırması.
[Teslim](reports/M2-WP03.md), [ADR013](adr/ADR-013-LOCAL-BINARY-FRAME-TRANSPORT.md).
WP03 PARTIAL ve manager review bekler; PR draft, merge edilmez. M2 OPEN,
WP04/model/release başlamadı. YouTube/izinli gerçek platform fizibilite kapısı
fixture sonucu ile kapatılmaz. M1 kabul/hak/veri gate'leri korunur. Aşağıdaki
eski no-merge/no-WP03 ifadeleri önceki snapshot'lardır.

## M2-WP02 targeted review — 2026-12-27

Manager teknik alt kapsam e69a913/CI52015691955 ACCEPTED; genel WP02 PARTIAL.
0.0.3 tanılama/playing retry ve hedefli regresyonlar; watchdog gevşetilmedi.
Yeni120s native ve sayısal gate'ler [review'da](reports/M2-WP02-TARGETED-REVIEW.md)
ayrılır: VOD152.4s/live-like144.8s ve seek/resize/DPR/source-change nötr hata çıkışı
PASS; hidden callback starvation kontrollü BLOCKED verir, tarihsel neden UNKNOWN.
Gerçek izinli platform fizibilitesi M2 kalan planında OPEN; fixture online
platform desteği değildir. WP03/transport/model başlamadı, PR61 merge edilmez.
M1'in kabul edilmiş/açık gate'leri korunur; aşağıdaki kayıtlar önceki snapshot'lardır.

## Güncel WP02 — 2026-12-27

PR58 accepted WP01 main23edae0'a protected squash MERGED; PR CI51970435198 ve
main CI51970714897 5/5 SUCCESS. WP01 COMPLETE/ACCEPTED; M2 OPEN. Bundan sonra
ayrı backend branch'inde WP02 PARTIAL kontrollü loaded-MV3 HTML5 oyuncu deneyi
uygulandı. [Teslim](reports/M2-WP02.md), [ADR012](adr/ADR-012-CONTROLLED-MV3-PLAYER.md).
Yalnız kendi fixture'ı; platform desteği/AI/child-safe iddiası yok. WP02 draft review
bekler; ajan native otomasyonu Escape sonrası BLOCKED, kullanıcı-assisted foreground
Restart/Pause494 kare kısa koşusu PASS. İlk93 kare koşusunda timeout/kesintisiz capture
FAIL korunur; diğer native gate'ler raporda NOT RUN.
Kullanıcı-assisted live-like195 kare, removal BLOCKED, reload cleanup ve gri output
fullscreen smoke PASS eklendi; gerçek platform/child-safe kabulü değildir.
Merge edilmez. WP03 başlamadı. M1 PR59 synthetic subset kabul/merge ve tüm
açık gerçek veri gate'leri korunur; önceki aşağıdaki plan ifadeleri tarihseldir.

## Kabul/entegrasyon — 2026-12-26

M2-WP01 COMPLETE/ACCEPTED; native capture ve kullanıcı/manager loaded-MV3 smoke PASS.
[Kayıt](reports/M2-WP01-ACCEPTANCE-INTEGRATION.md). M2 milestone OPEN. WP02 ayrı
branch'e yalnız PR58 protected squash ve yeni main CI PASS sonrasında geçer.
M1-WP03 synthetic subset ACCEPTED/MERGED (PR59/main54d2b81, CI51968946428 SUCCESS),
whole WP03 PARTIAL/training_ready=false; hak/etik/Drive/veri gate'leri açık.
M1 ADR-010 ve kabul edilmiş kanıtlar korunur, M2 ADR-011 olur. Eski pending/draft
kayıtları bu güncel karardan önceki durumu anlatır.

## Targeted M2 review — 2026-12-26

M2-WP01 PARTIAL: CORS sonuç düzeltmesi ve native Chrome kontrollü/CORS/tek izinli
Wikimedia online testleri PASS; [review](reports/M2-WP01-TARGETED-REVIEW.md).
Genel paket/bağımsız kabul ve M2 exit gate'leri açık; WP02/03 başlamadı.
Main d59c57c (PR57 merged, M1-WP02 teknik ACCEPTED/MERGED, actual CPU-Colab PASS)
M2 branch'ine uzlaştırıldı. M1'in tüm hak/etik/gerçek veri gate'leri korunur;
aşağıdaki eski no-merge/online NOT RUN kayıtları tarihsel ilerleme kaydıdır.
M1-WP03 bu iş kapsamında başlatılmaz veya yeniden değerlendirilmez.

## Güncel M2 kararı — 2026-12-25

M0 CLOSED; M1 paralel devam eder. Kullanıcı/manager M2-WP01'i M1 kapanışından
bağımsız yetkilendirdi. **M2-WP01 PARTIAL**: kontrollü HTML5 rVFC/Canvas,
üçer gerçek browser ölçümü/lifecycle ve gerçek CORS hata testi PASS; izinli gerçek
online kaynak ve bağımsız kabul açık. [Rapor](reports/M2-WP01.md).
M2-WP02/03 PLANNED ve başlamadı; M2 milestone/release kapatılmadı.
Paralel M1 belgeleri merge sırasında korunmalıdır; aşağıdaki tarihli “M2 başlamaz”
kayıtları güncel yetki değildir. M1 klasörü/PR57 bu pakette değiştirilmedi.

## Tarihsel plan ve karar kayıtları

## Current controlled M1-WP03 subset - 2026-12-26

PR57 technical subset ACCEPTED/MERGED at maind59c57c; mainCI51928934831 5/5 SUCCESS.
WP02 whole PARTIAL. WP03 only synthetic canonical/dedup/connected split implemented
for draft review; whole PARTIAL and training_ready=false. Issue5/M1 OPEN; real gates
pending. Earlier WP03 NOT STARTED/PR57 draft entries below are historical.
[Draft PR59](https://github.com/Nisa-q/safe-vision/pull/59), implementation6b1ede4 /
CI51967193716 5/5 SUCCESS, actual3.13.18 smoke matches local. Final documentation
head checked separately in PR. [Current delivery](reports/M1-WP03.md). M2 independent.


Baseline 3 Aralık 2026; güncel durum 11 Aralık 2026. Haziran 2027 teslim varsayımı, resmi tarih doğrulanacak. Milestone detayları [work packages](milestones/README.md). M0-WP01 COMPLETE/ACCEPTED; M0-WP02 COMPLETE/ACCEPTED/MERGED; M0 CLOSED (PR42/main CI48737207029), M0-WP03 COMPLETE implementation/evidence (actual Colab Torch CPU/CUDA PASS), ACCEPTED/MERGED. M1-WP01 teknik ACCEPTED/MERGED, bütünsel PARTIAL; M1-WP02 yalnız offline/sentetik hazırlık yetkili ve PARTIAL; diğer paketler PLANNED; yalnız gerçek kanıtla ilerlet. M1 ve M2 paralel araştırma; ağır eğitim M2 uygunluk kararı sonrası. Güvenlik, CI ve docs her milestone boyunca. Takvim kesin vaat değil, tek geliştirici + Colab kaynakları + akademik teslim esnekliği.

| ID | Milestone | Hedef dönem | Bağımlılık | Çıkış / release hedefi |
|---|---|---|---|---|
| M0 | Project Foundation | 3–12 Ara | — | Repo/temel CI/ortam/docs; planlı foundation snapshot |
| M1 | Data Engineering | Ara–Oca başı | M0 | Hak denetimi, veri ve sınıf kararı, Drive/Colab staging |
| M2 | Video Feasibility | Ara–Oca başı | M0 | Kontrollü ve gerçek platform capture testi, güvenli kısıtlar; v0.1.0 |
| M3 | Baseline Pipeline | Oca | M1/M2 | Hazır modelle güvenli uçtan uca nötr nesne, v0.2.0 |
| M4 | Object Detection Training | Oca–Şub | M1/M2/M3 | Colab fine-tune, doğrulanmış aday ve export, v0.3.0 |
| M5 | Segmentation & Tracking | Şub | M3/M4 | Maske/takip deneyleri |
| M6 | Inpainting | Şub–Mar | M3/M5 | En az iki yöntem, video tutarlılık, v0.4.0 |
| M7 | Scene Intelligence | Şub–Mar | M1/M2/M3 | Temporal tespit, güvenli atlama deneyleri, v0.5.0 hedefi M8 ile |
| M8 | Adaptive Policy | Mar–Nis | M6/M7 | PASS/REMOVE/SKIP/BLOCK + fail-closed |
| M9 | Browser Integration | Mar–Nis | M2/M8 | Gerçek platform prototip, v0.6.0 |
| M10 | Optimization | Nis–May | M9 | Profiling ve hız/kalite Pareto, v0.9.0 adayı |
| M11 | Security & Reliability | Nis–May | M9/M10 | Kritik test/denetim, release candidate |
| M12 | Academic Evaluation | May–Haz | M10/M11 | Dondurulmuş bağımsız deney, tez ölçümleri |
| M13 | Graduation Release | Haz | M12 | Temiz kurulum ve tez/demo, v1.0.0 akademik teslim hedefi |

Release numarası hedef; her milestone otomatik release değildir. v1.0.0 akademik prototip sürümü, üretim güvenlik garantisi değil. M2 gerçek capture başarısızsa M3 kontrollü araştırma için ilerleyebilir ama online iddia BLOCKED; yöntem ve danışman kapsamı yeniden değerlendir. M1 uygun dataset bulamazsa nötr baseline devam, kategori seçimi açık. M7 maliyet/erişim nedeniyle yetişmezse sahne engelleme ve sınırlılık raporu; kullanıcı/danışman kapsam onayı. Mayıs–Haziran deney/tez için korunur; P2/P3 ertelenir. Önce en küçük bir nesne + bir sahne kategorisi, sonra kanıtla genişlet.

```mermaid
flowchart LR
 M0 --> M1 & M2
 M1 --> M3
 M2 --> M3
 M3 --> M4 --> M5 --> M6
 M1 --> M7
 M3 --> M7
 M6 --> M8
 M7 --> M8
 M8 --> M9 --> M10 --> M11 --> M12 --> M13
```

## İlk çalışma döngüsü

İlk prompt M0-WP01/02 kapsamını birlikte yetkilendirdi. [Uygulama raporu](reports/M0-WP01-WP02.md) ve [GitHub issue eşlemesi](ISSUE-MAP.md) gerçek ilerlemeyi gösterir. Ajan raporu → proje yöneticisi review → açık eksikler için düzeltme paketi veya sonraki WP promptu. 1–3 gün gibi süre garantisi yok; görevler anlamlı teslim odaklı. Kullanıcı her adımın komutunu tek tek yürütmek zorunda kalmamalı; ajan mümkün olan tüm yetkili işlemleri tamamlar ve yalnız blocker/insan onayı gerektiren noktaları açık bırakır. Issue/PR sayısı proje ihtiyacına göre. Milestone kapanış raporu şablonu ayrı; roadmap gerçek durum ve tarih ile güncellenir.

## Güncel paket durumu — 2026-12-11

| Paket | Durum | Kanıt |
|---|---|---|
| M0-WP01 | COMPLETE / ACCEPTED | Proje yöneticisi fd801c0 incelemesi; #1 closed, PR #35 merged |
| M0-WP02 | COMPLETE / ACCEPTED / MERGED | P1 runtime privacy remediation: [rapor](reports/M0-WP02-REVIEW-REMEDIATION.md); #2 closed, PR #35 merged |
| M0-WP03 | COMPLETE / ACCEPTED / MERGED | CLI/notebook/matrix; actual Colab Torch CPU/CUDA PASS (2026-12-11); [rapor](reports/M0-WP03.md) |

M0-WP03 ayrıca Python/ML uyumluluk matrisi, Colab/runtime ortam kararı ve sanitize source notebook tracking/ignore sınırını doğrulayacak. Bu takip gereksinimlerini kaydetmek M0-WP03 implementasyonunu başlatmaz.

2026-12-03 yeni karar: 9421c49 foundation/remediation ACCEPTED. README/envanter tamamlanıp PR #35 merge ve main CI doğrulanınca M0-WP03 ayrı branch/PR ile yetkilendirildi. M0 resmen kapanmadı.

Foundation PR #35 merge0c0ea545 ve main CI47112235518 doğrulandı. M0-WP03 ayrı feature branch’te yetkiyle uygulandı; M0 formal kapanış final review bekler. [Closure adayı](reports/M0-CLOSURE-CANDIDATE.md), [öncelikli kuyruk](research/VERIFICATION-QUEUE.md). M1/M2 implementasyonu yok.

M0 formal kapanış [kanıtı](reports/M0-CLOSURE.md); yalnız M1-WP01 başlatıldı (#4).

## M1-WP01 — güncel kapsam

PARTIAL: [registry/audit](datasets/M1-WP01-AUDIT.md) ve taksonomi taslağı var;
rights/ethics/age/category insan kararları PENDING. M0 CLOSED; M1-WP02/M2 henüz
başlatılmadı. M1 için actual dataset staging/freeze/rights exit gate’leri sağlanmadı.

M1-WP01 review: [PR49](https://github.com/Nisa-q/safe-vision/pull/49), #4 OPEN;
rights/ethics/age decisions pending, merge yok.


M1-WP01 review remediation remains in PR49; no merge/full acceptance. Manager-proposed
7–12/cigarette/physical-violence or fear alternative await user/advisor/rights/ethics
review. Final category gate remains M1-WP04 after permitted audit; WP02/M2 not started.

Limited final review: pending-date supersession and squash-safe digest-pinned v1 seed
implemented/tested in same PR49; [evidence](reports/M1-WP01-FINAL-REVIEW-REMEDIATION.md).
M1/M4/M7 research alternatives recorded in model strategy/verification queue only;
no architecture selection or experiment execution. Package remains PARTIAL, manager
acceptance and real rights/ethics/age/category decisions pending.

## Güncel kullanıcı/manager kararı

M1-WP01 teknik kapsamı (dfd1d935, CI51766106068) bağımsız manager tarafından ACCEPTED.
Bütünsel WP01 PARTIAL; issue4 ve M1 milestone açık kalacak. Kullanıcı araştırma yönü
7–12 yaş, sigara (CigDet birincil aday), fiziksel şiddet/kavga (UBI-Fights/VID aday)
olarak ONAYLI. Danışman, nihai dataset/taxonomy ve sağlayıcı/etik izinler PENDING.
PR49 squash merge yalnız güncel head CI PASS sonrası; gerçek main CI PASS olursa
issue5/M1-WP02 ayrı branch'te yalnız offline/sentetik güvenli ingestion hazırlığı
başlayabilir. Gerçek veri/Drive kanıtı olmadan WP02 de PARTIAL; WP03/M2/model başlamaz.


## M1-WP02 kontrollü başlangıç

Targeted review: Python3.13-compatible offline scripts and existing-stage metadata-before-read
fixes implemented; actual3.13.18 CI smoke PASS. Pinned CPU notebook executed by user: actual Colab PASS, seven source hashes verified. Drive/real ingestion NOT RUN, rights/ethics PENDING, WP02 PARTIAL, PR57 DRAFT/unmerged. [Evidence](reports/M1-WP02-REVIEW-REMEDIATION.md).
M2 parallel workspace is separately managed; no M2 implementation is part of this task.

PR49 squash main9af1cf3 ve gerçek main CI51767424798 beş iş SUCCESS sonrası issue5
altında codex/m1-wp02-safe-ingestion açıldı. WP02 offline preflight/hash/safe ZIP/
staging/manifest/Git guard/sentetik smoke uygulanmış; gerçek hak/Drive/ingestion
kanıtları eksik, PARTIAL. [Teslim](reports/M1-WP02.md), [manuel plan](datasets/M1-WP02-INGESTION-PLAN.md).
Issue4/M1 milestone OPEN, WP01 PARTIAL. User research directions approved, advisor/
final taxonomy/rights/ethics pending. WP03/M2/model/training not started.


## M1-WP02 Colab evidence accepted / WP03 plan only

Synthetic/CPU-Colab technical preparation COMPLETE: [actual JSON](reports/evidence/M1-WP02-COLAB-SYNTHETIC.json), Python3.13.18, clean pinned source45d8bb5,7/7 hashes match GitHub. Whole WP02 remains PARTIAL; real rights/ethics PENDING, Drive and real ingestion NOT RUN; no merge. [Evidence acceptance](reports/M1-WP02-COLAB-EVIDENCE-ACCEPTANCE.md). [Next synthetic canonical/dedup/grouped split/annotation plan](datasets/M1-WP03-SYNTHETIC-TECHNICAL-PLAN.md) is PROPOSED/NOT STARTED, not authorization to implement WP03. M2 is managed independently.
