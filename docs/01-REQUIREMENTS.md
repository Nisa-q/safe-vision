# 01 — Gereksinimler ve izlenebilirlik

## Güncel M2-WP03 izlenebilirliği — 2026-12-27

Issue10 /0.0.4 → [WP03 raporu](reports/M2-WP03.md),
[ADR013](adr/ADR-013-LOCAL-BINARY-FRAME-TRANSPORT.md).
REQ-16: Python/TS version1 ortak binary golden + session/gen/replay/stale tests.
REQ-08/11: clock ayrımı, gerçek loopback HTTP/WS gecikme/FPS/CPU/RAM/drop
karşılaştırması; sessiz fixture audio/A-V kanıtı değildir.
REQ-09/17: auth/Host/exact Origin/TTL/boyut/worker/queue sınırları, error→neutral
pause/mute, özel runtime bootstrap; dış medya aktarımı/persistence yok.
REQ-07: ürün hedefi browser extension, file upload değil; kontrollü fixture
tamamlanmış genel çevrimiçi platform gereksinimi sayılmaz. Gerçek platform/audio/
child-safe kapıları OPEN. WP02 targeted technical ACCEPTED/MERGED (PR61/main9ff725a),
genel WP02 PARTIAL. Aşağıdaki eski draft/no-transport metinleri tarihsel snapshot.

Durum: önerilen tasarım baseline'ı. Kaynak `T` = TÜBİTAK yöntem metni bölüm numarası, `U` = kullanıcının sonraki kararı, `E` = mühendislik önerisi. P0/P1 araştırma hedefleri; P2/P3 opsiyoneldir. Kabul kanıtı yoksa gereksinim tamamlanmadı.

| ID | Gereksinim / kaynak | Öncelik | Doğrulama / milestone |
|---|---|---|---|
| REQ-01 | Yaş ve bağlama bağlı görsel içerik politikası; sigara/çıplaklık araştırma adayları, önceden kesin sınıf yok (T2.2,U) | P0 | Taksonomi, etik ve audit, M1 |
| REQ-02 | Açık/izinli kaynak; lisans, etik, farklı koşullar, gerekirse etiket, leakage önleme (T2.2) | P0 | Registry, split raporu, M1 |
| REQ-03 | Sınıflandırma, nesne tespiti, bölütleme ve konum çıktıları (T2.3) | P0 | Baseline ve ölçümler M3–5, M7 |
| REQ-04 | Ön eğitimli ağırlık + uygun fine-tuning, kaynak kısıtı (T2.3,U) | P0 | Tekrarlanabilir Colab run M4 |
| REQ-05 | Doğal görüntü tamamlama, en az iki yaklaşım karşılaştırması; bulanıklaştırma sadece baseline (T2.4,E) | P0 | Kontrollü ve gerçek örnek M6 |
| REQ-06 | Video tamamlama ve zamansal tutarlılık (T2.4) | P1 | Karşılaştırmalı deney M5–6 |
| REQ-07 | Kullanıcı dosya yüklemeden gerçek çevrim içi tarayıcı videosunda çalışabilen prototip (T2.5) | P0 | M2 feasibility, M9 e2e, M12 gerçek test |
| REQ-08 | Ses-görüntü eşzamanı, tampon, çözünürlük ve sıklık denemeleri (T2.5) | P1 | M2/M9/M10 timing |
| REQ-09 | Güvenilir kaldırılamayan içerik gösterilmez; hata/belirsizlikte BLOCK (T2.8,U,E) | P0 | Güvenlik testleri M3/M8/M11 |
| REQ-10 | Sınırları doğrulanmış zararlı sahne atlama; geleceğe erişim yoksa engelle (U) | P1 | Temporal IoU, sınır hatası, M7–9 |
| REQ-11 | CPU ve gerektiğinde GPU karşılaştırması, FPS, gecikme, bellek ve kalite (T2.6–7) | P0 | M2/M10/M12 |
| REQ-12 | Precision, recall, F1, IoU; FP/FN; PSNR/SSIM yalnız referansla; zamansal kalite (T2.3–4) | P0 | M4–7/M12 |
| REQ-13 | Eğitimde görülmemiş örnek, gerçek platform; ortalama, std, medyan ve uygun istatistik (T2.7) | P0 | M12 bağımsız deney |
| REQ-14 | Public repo, CI/CD, testler, docs ve sürümleme (U) | P0 | M0 ve tüm PR'lar |
| REQ-15 | Colab GPU eğitim, özel izinli Drive, checkpoint/resume, model provenance (U,E) | P0 | M1/M4/M7 |
| REQ-16 | Modülerlik, değiştirilebilir model adapter'ları ve sürümlü protokol (U,E) | P0 | Contract/architecture test M2–M8 |
| REQ-17 | Local-first, least privilege, hassas içerik/secret paylaşmama (T2.2,E) | P0 | M0/M2/M11 |
| REQ-18 | Kurulabilir release, bağımlılık/weight uyumu, rollback (E) | P0 | M13 |
| REQ-19 | OCR/logo ve bahis reklamı analizi (E) | P2 | Ayrı onaylı milestone sonrası |
| REQ-20 | Ses tanıma/küfür sansürleme (E) | P3 | Şimdilik kapsam dışı |

## Fonksiyonel akış ve hata davranışı

Video keşfi → izin / oturum başlatma → ham görüntüyü korumalı sunumdan ayırma → frame/clip analizi → konum/maske veya temporal risk → politika → müdahale → doğrulama → gösterim. Kullanıcının pause/seek/video değişikliği/fullscreen ve bağlantı kopması durumları ayrı ele alınır. Ham kare/ses işlem tamamlanmadan veya geçersiz oturumdan çıkış olmamalı. Analiz edilmemiş kare PASS olamaz. Model yanlış negatifleri nedeniyle gerçek dünya güvenliği garanti edilmez. Önceden analiz edilen güvenli bölge için seek; gelecekteki kareler yoksa güvenli engelleme ve analiz; kör sabit süre ileri sarma yasak.

## Nonfunctional kabul yaklaşımı

Başlangıç aday hedefleri, ölçüm yapılmadan gate değil: precision ≥0.85, recall ≥0.90, F1 ≥0.85 (sınıf bazlı rapor), CPU ilk 5 FPS, optimize 10–15 FPS, 24–30 FPS ideal; bunlar donanım/çözünürlük ve veri bağımlı. 30 FPS akış için 33.3 ms/kare throughput bütçesi. Buffer kapasitesi ortalama throughput açığını kalıcı kapatmaz. M2/M3 baseline sonrası validation verisiyle eşikler belirlenir ve M12 testinden önce dondurulur. Safety invariant testlerinde bilinen kontrol dışı ham kare/yanlış generation çıkışı sıfır hedefi; bu istatistiksel olarak sıfır risk anlamına gelmez. Kriter değişikliği ADR, tarih, gerekçe ve etkilediği REQ ile kayıt edilir.

## Kabul ve kapsam değişikliği

Gereksinim → issue/WP → PR → test/deney → rapor bağlantısı. P0 engeli varsa sahte başarı değil BLOCKED, fizibilite sonucu ve danışmanla yeniden kapsam. Model veya veri seçimi TÜBİTAK örneklerinden farklı olabilir; başlangıç adaylarının neden elendiği belgelenir. Hedef yaş aralığı ve ebeveyn tercihi politikası M1'de netleşmeden hassas kategori onaylanmaz.

## M0-WP03 izlenebilirlik

REQ-14: foundation PR #35 merged/main CI ve notebook validation CI. REQ-15: preflight CLI/source notebook, actual Colab Torch CPU/CUDA PASS (2026-12-11); actual model eğitimi/provenance tamamlanmadı. REQ-16: tek Python dağıtımı ve optional training sınırı korunur. REQ-17: allowlisted rapor, notebook output/metadata/secret guard ve runtime-only dependency izolasyonu. [Kanıt](reports/M0-WP03.md); gereksinimlerin ileri milestone kabulü bundan çıkarılmaz.

## M1-WP01 izlenebilirlik

REQ-01/02/15 → issue4 → JSON registry/stdlib validator + synthetic tests;
[primary-source audit](datasets/M1-WP01-AUDIT.md), proposal taxonomy ve rights/ethical
review matrix. Human approval, actual access/sample counts/sizes/freeze/training-ready
NOT RUN/PENDING. Veri lifecycle’ın ileri kabulü bu metadata tesliminden çıkarılmaz.

## M2-WP01 ilk teslim izlenebilirliği — 2026-12-26 (tarihsel)

REQ-07/08/11/16/17 → issue8 → rVFC/Canvas seçilmiş light-DOM video modülü,
18 mock capture regresyonu ve ayrı gerçek Chromium üçer koşu/lifecycle/CORS kanıtı.
320×180, timestamp kaynağı ve medya clock farkı ölçüldü; A/V drift ölçülmedi.
REQ-07 gerçek izinli online kaynak NOT RUN; kontrollü localhost bunun yerine geçmez.
REQ-09 korumalı oynatım/analiz uygulanmadı, ham görünüm açıkça unprotected.
Transport/sürümlü wire protocol ve ileri milestone kabulü tamamlanmadı.
[Rapor](reports/M2-WP01.md), [ADR-011](adr/ADR-011-HTML5-CAPTURE-SPIKE.md).

## Güncel M2 izlenebilirliği — 2026-12-27

WP01 COMPLETE/ACCEPTED/MERGED; tek açıkça yetkili CC0 Wikimedia kaynağında native
online capture PASS ve kullanıcı/manager popup kabulü vardır. Yukarıdaki online
NOT RUN ilk teslim snapshot'ıdır. [Kabul kaydı](reports/M2-WP01-ACCEPTANCE-INTEGRATION.md).
Bu tek kaynak REQ-07'nin bütün platform/e2e kabulünü tamamlamaz.

WP02 issue9 / [draft PR61](https://github.com/Nisa-q/safe-vision/pull/61) PARTIAL;
[rapor](reports/M2-WP02.md), [ADR012](adr/ADR-012-CONTROLLED-MV3-PLAYER.md):

| REQ | Bu pakette gerçek katkı / açık sınır |
|---|---|
| 07 | Kullanıcı gesture'ıyla yüklü MV3, kendi web fixture'ında capture; video upload yok. YouTube/diğer platformlar NOT RUN |
| 08 | Native320×180 VOD/live-like, ayrı clock/geometry/DPR metadata, mute/pause; gerçek A/V drift/routing ve buffering açık |
| 09 | Source removal/timeout için BLOCKED, pause/mute/neutral ve protection=false; child-safe/hostile-page/ilk-kare garantisi yok |
| 11 | Kullanıcı-assisted VOD494 kare/14.7608FPS, live-like195 kare/19.5285FPS ve capture→Canvas CPU süreleri; ilk93 kare timeout FAIL korunur. GPU/bellek/uzun kontrollü baseline karşılaştırması yok |
| 16 | Kabul edilmiş VideoCapture değişmeden yeniden kullanılır, output ayrı; transport/wire protocol/model adapter entegrasyonu başlamadı |
| 17 | Yalnız activeTab/scripting, exact loopback allowlist, own-fixture aggregate JSON; captured-input upload/storage veya geniş host izni yok |

Bu katkılar tam REQ/milestone kapanışı değildir. Bağımsız manager kabulü ve kalan
native gate'ler açık; M2 OPEN, WP03 başlamadı. M1 durumları değiştirilmez.

Targeted manager review: e69a913 teknik subset ACCEPTED, genel WP02 PARTIAL.
0.0.3 [hedefli rapor](reports/M2-WP02-TARGETED-REVIEW.md) REQ-07/08/11 için
foreground VOD152.4s/live-like144.8s, seek/resize/DPR; REQ-09 için source-change ve
hidden failure'da nötr pause/mute; REQ-16/17 için aynı modül/izin ve bounded tanılama
kanıtı ekler. Gerçek platform/audio/clock eşlemesi ve genel safety gate'leri kapanmaz.
