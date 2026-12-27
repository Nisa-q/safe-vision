# M2-WP03 — Türkçe Chrome doğrulama rehberi

Bu araştırma yalnız kendi sessiz şekil fixture'ını kullanır. AI/çocuk koruması yok.
Ham video korumalı ürün değildir. Video yükleme veya gerçek site akışı istemez.

## Hazır ortamda kullanıcı adımları

1. Ajanın loopback sunucuları hazırladığını bildirmesini bekleyin. Chrome fixture
   penceresini görünür açın. Diğer worktree'nin eklentisini değiştirmeyin.
2. `chrome://extensions` → yalnız backend `apps/extension/dist` SafeVision'ı
   yenileyin. Sürüm0.0.4 olmalı; yeni host/kalıcı izin yok.
3. `http://127.0.0.1:8767/controlled-fixture.html` açın; Create VOD fixture'a
   basın, VOD ready metnini bekleyin.
4. SafeVision popup → Start engine HTTP → popup dışına tıklayıp kapatın.
   Start controlled demo eski yerel transform'dur; backend testi yerine geçmez.
5. Chrome'u önde tutun; otomasyon sürerken fiziksel Escape kullanmayın.
   Sonraki sayfa kontrollerini ajan yapabilir. Yerel ağ izin sorusu çıkarsa
   güvenlik ayarını değiştirmeyin; aynen bildirin. Bypass gerekirse test BLOCKED'dır.

## Otomasyon erişilemiyorsa ayrı manuel seri

1. JSON'da transform=opencv-gray-invert-v1, transport.method=http ve completed>0
   doğrulayın. 30s önde bekleyip Pause'a basın; yalnız araştırma JSON'unu kaydedin.
2. Restart engine websocket →30s önde→Pause. Socket roundtrip completed>0 olmalı.
3. Resume→Seek VOD to0.5s→Pause: generation artmalı, eski sonuç gösterilmemeli.
4. Create live-like fixture sonrası Restart öncesi SOURCE_CHANGED/BLOCKED ve nötr
   çıkış beklenir. Restart engine websocket→30s önde→Pause; timing live olmalı.
5. Ajan yalnız kendi test backend sürecini durdurduğunda ENGINE_UNAVAILABLE veya
   watchdog BLOCKED beklenir: pause/mute/sourceBlackened/coverConnected true,
   outputState neutral. Ham renkli görüntü otomatik görünmemeli.
6. Backend yeniden hazırken açık Restart engine HTTP ile yeni session testi;
   Remove input→BLOCKED, sayfa reload→No loaded-extension capture yet.
7. Raw video, frame, kişisel ekran görüntüsü veya bootstrap dosyasını paylaşmayın.
   Test sonu açık Stop/reload korumasız araştırma modundan çıkıştır.

## Operatör için tekrar üretme (kullanıcıya zorunlu terminal işi değildir)

`npm run build` ve `npm run verify:build` extension dizininde, private bootstrap
oluşmadan çalışır. Build dist'i yeniden üretir. Sonra repo kökünde:

```powershell
.venv/Scripts/python.exe -m safevision --research-bootstrap apps/extension/dist/engine-bootstrap.json
```

Sunucu127.0.0.1:8765; session300s/bootstrap900s. Süre dolarsa süreç durdurulur,
aynı komut expired bootstrap'ı yeniler ve extension tekrar reload edilir.
Token console'a/Git'e kopyalanmaz. Statik8767 fixture sunucusu yalnız build
asset allowlist'ini sunmalı, engine-bootstrap.json'a404 dönmeli; genel dist
directory server kullanılmamalı. Sunucular TTL/iş bitişinde kapatılır.

Süreç benchmark'ı (Chrome testi değildir):

```powershell
.venv/Scripts/python.exe scripts/transport_benchmark.py --seconds 10 --repeats 3 --output docs/reports/evidence/M2-WP03-TRANSPORT-CPU.json
```

Own RGBA RAM payload, gerçek HTTP/WS/Python/OpenCV; yalnız aggregate sonuç yazar.
CPU/RAM başkasının Chrome süreciyle karıştırılmaz. Gerçek native sonuçlar
[WP03 raporunda](../reports/M2-WP03.md) ayrı belirtilir; koşulmayan adım NOT RUN.
