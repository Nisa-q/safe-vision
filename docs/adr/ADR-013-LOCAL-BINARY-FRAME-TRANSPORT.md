# ADR-013 — Sınırlı yerel binary frame transport

Date: 2026-12-27. Status: implemented research candidate; manager acceptance pending.
Issue10 / M2-WP03 / REQ-07/08/09/11/16/17.

## Context and decision

Ürün hedefi YouTube ve desteklenebilir çevrimiçi akışlarda çalışan eklentidir.
Bu paket kendi origin-clean sessiz fixture'ında gerçek Python/OpenCV roundtrip
kurar. AI, video yükleme ürünü veya genel platform desteği eklemez.

HTTP POST binary araştırma varsayılanıdır; WebSocket binary aynı sözleşmeyle
karşılaştırılan opt-in alternatiftir. HTTP tek istek/yanıt, abort, CORS ve hata
sınırlarını basit tutar. WS kalıcı bağlantı ve daha az HTTP framing maliyeti sağlar;
disconnect, buffer ve generation reset yaşam döngüsünü ayrıca gerektirir.
Ölçülen farkların kaynağı ve sınırları [WP03 raporundadır](../reports/M2-WP03.md).
Birinci koşul güvenlik ve sınırlı bellek; tek kısa benchmark genel kazanan kanıtı
değildir. Future model performansına bu dummy işlem sonuçları taşınmaz.

## Contract and clocks

`schemas/frame-v1.json` Python/TS ortak golden byte fixture'ıdır, medya değildir.
72-byte big-endian header ve ardından tam `width*height*4` RGBA8 payload:

| Offset | Alan / tür |
|---|---|
| 0 | SVF1 / 4 bytes |
| 4/5/6/7 | version1 / request1-result2 / RGBA1 / VOD1-stream2, u8 |
| 8 | random session / 16 bytes |
| 24/28 | generation / frame ID, u32 (1..2^31-1) |
| 32/34 | width / height, u16; max640×360 |
| 36/44/52/60 | mediaMs / sourceMs / captureMs / processingMs, float64 |
| 68 | payload byte length, u32 |

Tam boyut, finite pozitif timestamp, sürüm/kind/clock ve tüm reply eşleşmeleri
doğrulanır. Timestamp sıfır olabilir. Request processingMs=0; result OpenCV süresi.
mediaMs rVFC mediaTime; sourceMs HTML currentTime gözlemi; captureMs browser
performance.now clock'udur. Python bunları değiştirmeden geri yollar; kendi
perf_counter süresi yalnız processingMs hesabında kullanılır. Python/browser
monotonic clock kökenleri ortak sayılmaz. Live mediaTime ve currentTime farkı
önceki native testte görüldü; eşitlenmez, forward seek yapılmaz.

Handshake version1/caps/protection_available=false, session-token üretir.
Reset ACK yeni generation'ı onaylar; eski generation ve frame replay reddedilir.
Aynı generation reset last-frame sınırını sıfırlamaz. Seek/pause/source change/
stop/restart client epoch'unu değiştirir; geç dönen eski sonuç sunulmaz.
1000ms client RPC/presentation deadline; capture watchdog2000ms değişmedi.

## Bounds, lifecycle and errors

Client tek inflight + latest pending1 tutar; yeni pending eskisini düşürür.
Son512 timing örneği saklanır. Bu mantıksal slot sayısı toplam heap byte iddiası
değildir: encoded/request/response kopyaları da sınırlı boyutlu tamponlardır.
Backend bir OpenCV thread/worker, sıfır bekleyen işlem kuyruğu; doluysa429/BUSY.
Timeout/cancel çalışan native işi öldüremez; worker bitene kadar slot tutulur.
İş bitişinde session/gen tekrar doğrulanır. HTTP body/işleme1s, body921672 byte,
control1024 byte; en çok2 HTTP request-response ömrü ve2 WS bağlantı; araştırma
Uvicorn concurrency8/backlog8. SansIO transport okuma flow-control uygular;
`ws_max_queue=1` değerini bu adapter için kesin bir framework heap sınırı diye
sunmayız. RSS ölçümü ve kötü istemci sınırları ayrı risklerdir.

Backend unavailable/disconnect/mismatch/deadline → BLOCKED, pause/mute, source
blackening/cover ve nötr Canvas; otomatik raw fallback yok. Dolu slot yeni frame
düşürür; watchdog uzun süre çıktı gelmezse aynı şekilde kapatır. Restart açık
kullanıcı/test eylemidir. Explicit Stop/reload korumalı moddan çıkar; ürün koruması
değildir. Hostile page güvenlik sınırı ve ilk-frame güvenliği çözülmedi.

## Security and dependencies

Yalnız açık `--research-bootstrap` ile endpoint'ler açılır; normal CLI health-only.
Bind127.0.0.1, exact Host/Origin (`http://127.0.0.1:8767`), CORS allowlist,
credentials yok. Bootstrap900s/session300s; random token request header veya WS
subprotocol'ünde, URL/log/public JS içinde değil. Bootstrap ignored runtime dosyası
extension dist'e yerelde yazılır; web-accessible resource değildir, statik fixture
sunucusu bunu sunmaz. Windows chmod POSIX ACL eşdeğeri sayılmaz; aynı kullanıcı/
yerel malware bu prototipin güven sınırıdır. Kalıcı pairing/OS secret storage yok.
Token/medya loglanmaz; HTTP no-store; otomatik frame dosyası/telemetry/dış ağ yok.
Origin tek başına auth değildir. LAN/general origin veya host izinleri eklenmedi.
DRM/CORS bypass yok. Normal fixture CORS'u kullanılır; bu origin ileride gerçek
platform pairing tasarımının yerini tutmaz.

NumPy/OpenCV-headless runtime için gerekçeli CPU bağımlılıkları; websockets gerçek
WS taşıma; psutil yalnız dev süreç ölçümü. Lockfile hash'leri korunur.
[Lisans kaydı](../../THIRD_PARTY_NOTICES.md). Model/weight/training dependency yok.

## Deferred verification

İzinli gerçek platform gate'i M2'de OPEN: hak/erişim/CORS/EME/izin, gerçek DOM ve
capture/output güvenliği ayrı doğrulanmalıdır. WP01 CC0 tek dosya bu e2e gate'i
tamamlamaz. Audio routing, audible output ve A/V sync NOT RUN.
Plan: ayrıca izinli sentetik eşzamanlı flash/beep kaynağı, output/audio ortak saat
eşlemesi, başlanış offset'i, 120s+ drift p50/p95, seek/disconnect sonrası resync ve
fail-closed ses politikası ölçülecek. Şu an kaynak mute; sessiz fixture ses kanıtı
değildir. Bu plan yeni paket yetkisi veya implementasyonu değildir. M2 açık;
v0.1.0 release, WP04, model/transport dışı genişleme başlatılmadı.
