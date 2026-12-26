# M2-WP01 — Chrome ve çevrimiçi kaynak manuel test rehberi

Bu araştırma ham videoyu gösterir. Çocuk koruma ürünü veya filtrelenmiş oynatım
değildir. M1 dosyaları/PR57 ve diğer worktree'ler bu işlemlere dahil değildir.

## Kontrollü yerel fixture

1. Beklenen klasör ve branch'i kontrol edin:
   `C:/Users/q/Desktop/safe-vision-backend`, `codex/m2-wp01-video-capture`.
2. `apps/extension` içinde `npm ci`, `npm run build`, `npm run verify:build`
   çalıştırın. İlk kurulum dışında yeni bağımlılık yoktur.
3. Repo kökünde şu geçici salt-okunur statik sunucuyu çalıştırın:
   `.venv/Scripts/python.exe -m http.server 8767 --bind 127.0.0.1 --directory apps/extension/dist`.
   Yalnız bu build klasörünü sunun; repo kökünü veya kişisel klasörü sunmayın.
   Test bittiğinde Ctrl+C ile kapatın. Güvenlik duvarını/Windows ilkesini değiştirmeyin.
4. Chrome'da `http://127.0.0.1:8767/capture-spike.html` adresini açın. Extension
   yüklemek bu sayfa testi için gerekmez. Sekmeyi görünür tutun.
5. **Create silent synthetic fixture** seçin; “Fixture ready” yazısını bekleyin.
   Yaklaşık dört saniyelik, 320×180, sessiz geometrik video bellekte üretilir.
   Kullanıcı video dosyası seçmez veya yüklemez.
6. **Run controlled checks** seçin. Altı playback koşusu ve lifecycle kontrolü
   sırasında kontroller kilitlenir; acil durdurmak için sekmeyi kapatın/yenileyin.
   Sonuç `status: PASS` olmalı. Bu PASS yalnız kontrollü testler içindir.
7. Sonuç kutusundaki JSON'u seçip yalnız metrikleri rapora aktarın. Üçer koşu,
   beş callback warm-up, aynı `fixtureSha256`, boyut/pixelBytes, timestamp,
   pause/resume/seek/stop/kaldırma/kaynak değişimi sonuçlarını inceleyin.
   Animation-frame FPS unique decoded kare FPS'i değildir. Codec/zamanlama
   sistemden sisteme değişir; 20 çizim tick/sn ölçülmüş decoder FPS'i değildir.
8. İsterseniz fixture'ı yeniden üretip **Start rVFC capture** ve video **Play**
   ile tekli gözlem yapın. Pause'da sayaç değişmemeli; resume'da artmalı;
   seek generation artırmalı; **Stop capture** sonrasında sayaç durmalıdır.

## Gerçek CORS/tainted-canvas testi — yalnız üretilmiş fixture

1. Yukarıdaki yerel videoda sağ tıklayıp videoyu farklı kaydet seçeneğiyle yalnız
   kendi üretilmiş sessiz videoyu `apps/extension/dist/cors-fixture.webm` olarak
   kaydedin. Bu gerekli test fixture yazımıdır; kullanıcı videosu/kare kaydı değildir.
   Dosya `.gitignore` kapsamındadır; commit etmeyin. Build klasörü yeniden
   üretildiğinde dosyayı yeniden kaydetmek gerekir. Fixture başka amaçla kullanılmaz.
2. **Test local CORS fixture** seçin. Sayfa 127.0.0.1 üzerinde, aynı dosya
   `localhost:8767` üzerinden yüklenir; hostname farkı ayrı origin'dir. Statik
   sunucu CORS izni vermez, video `crossorigin` attribute'u olmadan normal oynatılır.
3. Beklenen JSON: `status: PASS`, `error: CANVAS_BLOCKED`, `deliveredFrames: 0`.
   Sunucu/fixture bulunamazsa NOT RUN'dır; CORS başarısı değildir. Hata sonrası
   otomatik izin yükseltme, yeniden deneme veya alternatif capture yoktur.
4. Network panelinde yalnız yerel GET istekleri, Console'da hassas URL/medya logu
   olmamasını kontrol edin. HAR, ekran görüntüsü veya kişisel tarayıcı geçmişini
   public repo'ya koymayın. Yakalanan piksel verisi kaydedilmez/aktarılmaz.

## Extension regresyon smoke

1. Chrome `chrome://extensions` sayfasında mevcut SafeVision eklentiniz bu
   worktree'nin `apps/extension/dist` klasörünü kullanıyorsa yalnız onu yenileyin.
   Başka worktree'ye bağlı yüklemeyi değiştirmeyin. Yüklü değilse Developer mode
   ve Load unpacked adımları kullanıcı tarafından yapılabilir.
2. Popup'ta “Protection is unavailable” ve “AI filtering is not implemented.
   Videos are not filtered.” görünmeli. Yeni izin/host erişimi istenmemeli.
   Bu manuel MV3 yükleme testi raporda ayrıca işaretlenir; DOM/build testi yerine geçmez.

## İzinli gerçek çevrimiçi kaynak — henüz NOT RUN

1. Önce manager/kullanıcı kaynak ve kullanım iznini belirlesin: içerik sahibinin
   açık analiz/capture izni, platform koşulları, etik kapsam. Public URL izin
   değildir. Hassas/yaşı belirsiz içerik, çocuk görüntüsü veya DRM kullanmayın.
   Bu teslimde harici bir video kaynağı yetkilendirilmedi veya indirilmedi.
2. Tercihen sahibinin kontrolündeki HTTPS sayfaya mevcut HTML5 videoyu ve derlenmiş
   `capture.js` modülünü aynı origin'de ekleyin. Yeni backend/transport kurmayın.
   Minimal sahip-kontrollü test script'i:

   ```js
   import { VideoCapture, findVideos } from './capture.js';
   const video = findVideos()[0]; // Birden çoksa bilinçli seçim yapın.
   let count = 0;
   const capture = new VideoCapture(video, (frame) => {
     count++;
     // Yalnız toplu metrik; frame.pixels/URL kaydetmeyin veya göndermeyin.
     document.querySelector('#metrics').textContent = JSON.stringify({
       count, width: frame.width, height: frame.height,
       mediaTimeSeconds: frame.mediaTimeSeconds,
       timestampSource: frame.timestampSource,
       generation: frame.generation, processingMs: frame.processingMs,
     });
   }, (code) => { document.querySelector('#metrics').textContent = code; });
   document.querySelector('#start').onclick = () => capture.start();
   document.querySelector('#stop').onclick = () => capture.stop();
   window.addEventListener('pagehide', () => capture.stop());
   ```

3. Sayfa `#start/#stop` düğmeleri ve `#metrics` metin alanı içermeli. Videoyu
   kullanıcı oynatır; autoplay zorlanmaz. Kaynak iframe/shadow DOM içindeyse bu
   keşif desteklenmez; erişim kontrollerini aşmayın. Cross-origin video için
   içerik sunucusunun zaten izin verdiği normal CORS yolu kullanılabilir; capture
   hatasında proxy, browser flag veya güvenlik eklentisiyle bypass yapmayın.
4. Kaynak erişimi, izin referansı (gizli URL/token olmadan), browser sürümü,
   tarih/commit, boyut/codec/timestamp, pause/resume/seek/video değişimi, FPS ve
   işlem sürelerini kaydedin. Orijinal görüntüyü “protected” diye etiketlemeyin.
5. DRM/EME veya tainted-canvas sonucu unsupported/blocked olarak kaydedin;
   black frame'i başarılı analiz saymayın. tabCapture, WebSocket veya model
   eklemeyin. Sonuç manager'a gider; issue/milestone otomatik kapanmaz.
