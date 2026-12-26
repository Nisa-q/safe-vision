# ADR-011 — HTML5 capture araştırma sınırı

Integration note2026-12-26: M2 kaydı önceki010 numarasından011'e taşındı; main'in
M1 canonical ADR-010'u aynen korunur. M2-WP01 COMPLETE/ACCEPTED; önceki PENDING
ifadeleri karar tarihindeki kayıtlardır. Kullanıcı/manager loaded-MV3 smoke PASS
kanıtı [kabul raporunda](../reports/M2-WP01-ACCEPTANCE-INTEGRATION.md); ajan rerun yok.

Date: 2026-12-26. Status: IMPLEMENTED SPIKE; bağımsız manager kabulü PENDING.
Requirements: REQ-07/08/09/11/16/17. Issue: [#8](https://github.com/Nisa-q/safe-vision/issues/8).

M2-WP01, M0 kapanışından sonra M1 ile paralel yürütülür. M1 kapanışı ön koşul
değildir; yeni kullanıcı/manager kararı eski “M2 başlamaz” plan kayıtlarını supersede
eder. ADR-009 numarası paralel M1 çalışmasına ayrılmıştır; o dosya değiştirilmez.

İlk yöntem rVFC callback'i içinde `drawImage` + `getImageData` ile yerel RGBA
okumadır. Medya timestamp'i `metadata.mediaTime` (saniye), işlem zamanı ayrı
`performance.now()` (ms), boyut `videoWidth/videoHeight` olarak tutulur. Timestamp
compositor zaman çizgisini izler; Canvas ile atomik frame/PTS eşleşmesi veya örnek
atlamama garantisi değildir. Anamorfik medyada metadata boyutları farklı olabilir;
bu spike yalnız kare piksel oranı 1 olan 320×180 fixture'ı doğrular.

`requestAnimationFrame` + `currentTime` yalnız açıkça etiketlenmiş karşılaştırma ve
eski API fallback'idir. Tekrarlanan currentTime elenir; farklı currentTime değerleri
farklı decoded kareler değildir. Bu yolun callback FPS'i unique-video FPS sayılmaz.
Animation-frame yöntemi daha doğru/hızlı video örnekleme olarak seçilmemiştir.

Tek seçilmiş light-DOM video, tek bekleyen callback, senkron consumer, maksimum
3840×2160 piksel; asenkron kuyruk/encode/transport yok. Consumer kareyi yalnız kendi
çağrısı boyunca kullanmalı; saklama/aktarma bu spike'ın parçası değildir. Pause/end
callback'i iptal eder; seek generation artırır; iptal edilen callback ayrıca epoch
ile reddedilir. Kaynak değişimi, DOM kaldırılması, media/encrypted veya canvas
hatası capture'ı durdurur. Stop listener/observer/canvas backing buffer'ını bırakır.
Mutasyon gözlemcisi DOM kaldırılmasını yakalar; iframe/shadow-root keşfi yapılmaz.

Manifest V3/TypeScript, popup ve sıfır izin manifest'i korunur. Araştırma sayfası
ayrı bundle'dır; content script veya sitelere otomatik injection yoktur. Aynı modül
izinli bir sayfada sahip tarafından import edilebilir. CORS taint `CANVAS_BLOCKED`
ile piksel çıkarmadan durur; EME anahtarı/encrypted olayı desteklenmez. DRM, CORS,
tarayıcı veya Windows güvenlik politikası gevşetilmez. tabCapture alternatifinin
uygulaması M2-WP02'ye aittir ve başlamamıştır.

Fixture: insan/ses/müzik içermeyen deterministik geometrik çizim dizisi, bellekte
VP8/WebM ile kodlanır. MediaRecorder'ın zamanlama ve byte çıktısı deterministik
değildir; aynı Blob üçer tekrarda yeniden oynatılır ve SHA-256 kaydedilir. Yalnız
CORS testi için bu üretilmiş fixture yerel, ignored test dosyası olarak kaydedilir;
yakalanan kareler diske yazılmaz. Ham görüntü görünür, analiz yok: korumalı oynatım
ve çocuk güvenliği iddiası yasaktır.

Alternatifler: polling callback'i decoder/compositor zamanını vermez; doğrudan
tabCapture izin/yaşam döngüsü kapsamını büyütür; backend transport bu paket dışıdır.
[Rapor](../reports/M2-WP01.md), [manuel test](../testing/M2-WP01-MANUAL.md).

Teknik referanslar (2026-12-26 okundu):
[rVFC](https://developer.mozilla.org/en-US/docs/Web/API/HTMLVideoElement/requestVideoFrameCallback),
[tainted canvas](https://developer.mozilla.org/en-US/docs/Web/HTML/How_to/CORS_enabled_image).
API belgeleri uygulamanın platform desteği kanıtı değildir.

## Targeted review eki — 2026-12-26

Önceki controlled head6e3a9fb kanıtını manager bağımsız doğruladı. Genel WP01
PARTIAL kalır; yeni teslimin kabulü PENDING. CORS probe `runCorsCheck` sınırına
alındı: beklenmeyen ilk frame FAIL olarak kapanır; sonraki timeout veya red
overwrite edemez. Decoded kaynak var ama beklenen red yoksa timeout FAIL;
decoded veri hiç yoksa NOT RUN. Diğer capture hataları PASS sayılmaz.
Listener/watchdog/capture temizliği ve cancellation probe testleriyle doğrulanır.

Kullanıcı yalnız [Bumblebee on flowers](https://commons.wikimedia.org/wiki/File:Bumblebee_on_flowers.webm)
dosyasını yetkilendirdi. Own-work/CC0 beyanı, kullanım koşulları ve HTTP200/CORS
grant'i kontrol edildi. Yeni düğme yalnız bu sabit HTTPS dosya URL'sini
`crossOrigin='anonymous'` ile yükler; URL input'u, proxy, alternate source veya
izin yükseltme yok. Native Chrome'da35 kare1920×1080 RGBA okundu. Medya/kare
uygulama tarafından kaydedilmez/gönderilmez; yalnız aggregate metrik tutulur,
browser normal cache'i kapatılmaz. Ses daima muted olarak başlatılır.

Tek kaynaklı kısa online fizibilite sonucu, YouTube/DRM/platform adaptörü,
genel video stream transport'u, M1 grant'i veya güvenli oynatım değildir.
MV3 manifest hâlâ sıfır izinli; ayrı araştırma sayfası ve TypeScript sınırı korunur.
Main PR57 uzlaştırması yalnız M2 branch'inde normal merge ile yapıldı; M1 kaynak,
gerçek Colab kanıtı ve rights durumları main ile aynı kaldı.
[Güncel rapor](../reports/M2-WP01-TARGETED-REVIEW.md).
