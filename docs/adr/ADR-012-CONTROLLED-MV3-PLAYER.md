# ADR-012 — Kontrollü MV3 HTML5 görüntü çıkışı

## Targeted amendment — 0.0.3

Manager e69a913 teknik subset'i ACCEPTED değerlendirdi, genel WP02 PARTIAL.
Yeni hedefli yetkiyle capture `playing` olayında idempotent schedule retry yapar;
play sırasında ended/seeking gate'iyle reddedilen deneme daha sonra yeniden denenir.
Bu ordering gap mock ile red/green gösterildi; eski native93-kare timeout'un nedeni
olarak kabul edilmez. Watchdog2000ms/250ms kontrolü ve reset semantiği değişmedi.
Capture sayaçları ve16-event bounded visibility/focus/media trace; hata öncesi
frozen state ile cleanup sonrası pause/mute/neutral state ayrılır. URL/piksel yok.
Snapshot10000 karakter altı unit kontrol edilir. Transport/API izin/dependency yok.
[Review](../reports/M2-WP02-TARGETED-REVIEW.md) yeni native120s ve sayısal sonuçların
kaynağıdır. Audio/A-V ve izinli gerçek platform gate'leri açık kalır.
Native foreground VOD152.4s/live-like144.8s ve sayısal lifecycle PASS; deliberate
tab-hide sonrası pending rVFC callback starvation/FRAME_TIMEOUT ve nötr failure
görüldü. Bu desteklenen modu foreground own-fixture ile sınırlar; background
istisnası eklenmez ve eski93-kare nedeni kesinleştirilmez.

Date: 2026-12-27. Status: implemented research decision; independent manager
acceptance pending. Issue9, M2-WP02, REQ-07/08/09/11/16/17.

## Context

Hedef video yükleme uygulaması değil, desteklenebilir çevrimiçi video akışlarında
çalışacak tarayıcı eklentisidir. WP01 kabul edilmiş HTML5 modülü korunur. Bu paket
yalnız kendi origin-clean loopback fixture'ında yüklü MV3 fizibilitesini inceler;
YouTube/diğer platformlarda çalışma veya güvenli çocuk oynatımı kanıtlamaz.

## Decision

MV3 0.0.2 popup kullanıcı tıklamasıyla `activeTab` ve `scripting` kullanarak yalnız
`http://127.0.0.1:8767/controlled-fixture.html` veya aynı `localhost` adresinin
üst frame'ine bundled `controlled-entry.js` dosyasını ISOLATED world'de ekler.
Path/query/hash/port kontrolü başka sayfaları reddeder. Geniş host izni, kalıcı
content script, background veya remote code yoktur. `activeTab` teknik olarak
mevcut sekmeye geçici yetki verir; dar fixture sınırı ayrıca uygulama kodundadır.
On-page kontroller yalnız bu açıkça başlatılmış araştırma oturumunda oluşur.
Kendi extension popup sender'ı dışındaki runtime mesajları kabul edilmez.

`VideoCapture` yalnız seçilmiş HTMLVideoElement'i okur. Ayrı Canvas'a senkron
monochrome inversion uygulanır; output tekrar input olmaz. DOM konumu/object-fit
contain/DPR hesapları metadata'dır; ekran görüntüsü veya tüm sekme crop'u değildir.
Kaynak native piksel çözünürlüğü viewport'tan bağımsız korunur. Source CSS
brightness(0), opaque cover, controls/PiP/remote-playback kısıtları kontrollü
sayfada ham görüntüyü gizleme deneyidir, düşmanca sayfaya karşı güvenlik sınırı
değildir. Seek çıkışı hemen nötrler. Kontrollü shell fullscreen yapılır; source
fullscreen/PiP unsupported hata yoludur. Stop bilinçli korumasız çıkıştır:
pause/mute, callback/observer/timer cleanup ve native kontrollerin geri verilmesi.

Frame/canvas/source/cover hatasında nötr output, pause/mute, BLOCKED ve her zaman
`protectionAvailable:false`. Kare gelmezse iki saniyelik watchdog BLOCKED yapar;
minimize/background throttling de bu duruma neden olabilir. Otomatik raw fallback
yoktur. Restart açık kullanıcı eylemidir. Sayfa gizlenmesi/navigation sırasında
kesintisiz koruma veya engellenemeyen ilk-kare sızıntısı garantisi verilmez.

## Alternatives and official API review

| Yöntem | Alan / ses / lifecycle | Bu paket kararı |
|---|---|---|
| HTML5 rVFC + Canvas | Tek video native pikselleri, origin-clean gerekir; ses ayrı | Kendi fixture'ında yeterli, mevcut modül yeniden kullanılır |
| chrome.tabCapture | Tüm görünür sekme; video crop, DPR ve viewport takibi gerekir; ayrı output tekrar yakalanabilir; ses yakalama normal sekme sesini keser | Gerekmediği için uygulanmadı, izin eklenmedi |
| offscreen document | MV3 DOM/media işi için ayrı statik document, explicit reason/close ve runtime messaging; audio reason idle lifecycle | HTML5 kontrollü çözüm için gerekmedi, uygulanmadı |

Resmî kaynaklar: [activeTab](https://developer.chrome.com/docs/extensions/develop/concepts/activeTab),
[scripting](https://developer.chrome.com/docs/extensions/reference/api/scripting),
[tabCapture](https://developer.chrome.com/docs/extensions/reference/api/tabCapture),
[offscreen](https://developer.chrome.com/docs/extensions/reference/api/offscreen).
tabCapture gelecekte gerekirse ayrıca karar/veri alanı/izin ve ses testleri gerekir.
CORS/EME/DRM reddinden sonra alternatif capture ile erişim aşma yapılmaz.

## Timing, audio and consequences

Kendi dört saniyelik VOD fixture'ı RAM'de üretilir, loop/seek destekler. Kendi
canvas stream'i live-like fixture'dır, ağ canlı yayını değildir ve geleceğe seek
yapılamaz. VOD gelecekte buffering/pause ile gecikme bütçesi sağlayabilir; live
için sınırlı kuyruk/frame drop/A-V kararı gerekir. Bu pakette transport/queue yok.
Tek senkron frame işlenir; maliyet ilk300 örnekle sınırlıdır. FPS ilk/son teslim
aralığıdır, pause/background dahilse sürdürülebilir foreground benchmark değildir.
Capture-to-canvas CPU süresi glass-to-glass veya display/ses senkron gecikmesi değildir.
WP01 ölçümleri farklı akıştadır; bu paket onlara karşı hızlanma iddia etmez.

Ses politikası yalnız mute'dur. Sessiz fixture, `muted:true` ve unmute hata yolu
incelenir; AudioContext routing, duyulabilir kaynak ve A/V drift NOT RUN. Ürün
tasarım kararı açık kalır. RAM dışında frame/video kaydı, upload, telemetry veya
fetch eklenmez; generated VOD Blob/track/timer sayfadan ayrılınca bırakılır.

## Evidence

[WP02 raporu](../reports/M2-WP02.md),
[manuel test rehberi](../testing/M2-WP02-MANUAL.md). Mock testler native loaded-MV3
kanıtı değildir. Ajan UI otomasyonu kullanıcı Escape sonrası blocked; kullanıcı
son build'den93 kare FRAME_TIMEOUT ve foreground Restart/Pause494 kare/33.4s
RUNNING JSON'larını sağladı. İlki kesintisiz capture FAIL, ikincisi kısa kontrollü
koşu PASS; neden/uzun oturum güvenilirliği açık. Native otomasyon rerun'ı değildir.
Ayrıca kullanıcı195 kare live-like/9.934s, removal/BLOCKED, reload cleanup ve gri
Canvas fullscreen smoke kanıtını sağladı. Native seek/resize/DPR-change sayısal
gate'leri ve gerçek audio/hostile-page/platform desteği açık kalır.
WP01/ADR011 ve M1/ADR010 geçmişi değiştirilmez. M2 milestone açık;
WP03 başlamadı. Dış platform ve güvenilir concealment açık risklerdir.
