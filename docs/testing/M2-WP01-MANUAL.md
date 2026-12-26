# M2-WP01 — Chrome ve çevrimiçi kaynak manuel test rehberi

Bu araştırma ham videoyu gösterir. Çocuk koruma ürünü veya filtrelenmiş oynatım
değildir. M1 dosyaları/PR57 ve diğer worktree'ler bu işlemlere dahil değildir.

## Hazır sunucu ile kullanıcı adımları — terminal gerekmiyor

Targeted review'da Native Chrome kontrollü/lifecycle, CORS reddi ve izinli online
capture ajan tarafından çalıştırılıp doğrulandı; bunları yeniden çalıştırmanız
kabul için zorunlu değildir. Güncel sonuç: [review](../reports/M2-WP01-TARGETED-REVIEW.md).

1. Ajanın final yanıtında sunucunun hazır olduğunu ve kapanış saatini kontrol edin.
   Sunucu yalnız127.0.0.1:8767 üzerinde30 dakika çalışır, sonra kendiliğinden kapanır.
2. Native Chrome'da `http://127.0.0.1:8767/capture-spike.html` açın.
3. İsteğe bağlı kontrollü tekrar: **Create silent synthetic fixture** seçin,
   hazır olunca **Run controlled checks** seçin; sonuç PASS olmalı.
4. İsteğe bağlı CORS tekrarı: hazırlanmış yerel fixture ile **Test local CORS fixture**;
   PASS, CANVAS_BLOCKED, deliveredFrames=0 beklenir. Hiç decoded kare yoksa NOT RUN;
   beklenmeyen kare veya decoded veri sonrası red eksikse FAIL'dir.
5. İsteğe bağlı online tekrar: **Test authorized CC0 online video** seçin.
   Yalnız Wikimedia Bumblebee dosyası yüklenir; mute/anonymous CORS,1920×1080,
   35 callback ve30 metrik örneğiyle PASS/FAIL/BLOCKED raporlanır. Video veya
   kare kaydetmeyin, upload etmeyin. Önceki sonuç kutusu her işlemde yenilenir.
6. Sunucu kapanmışsa sayfada bağlantı hatası görülebilir; bu yeni capture sonucu
   değildir. Yeniden hazırlamayı ajandan isteyebilirsiniz; güvenlik ayarı değiştirmeyin.

Aşağıdaki komutlar yalnız daha sonra bağımsız tekrar kurulumuna ihtiyaç duyulursa
kullanılabilir; hazır sunucu varken çalıştırmanız gerekmez.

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
   Hiç decoded veri elde edilemezse NOT RUN'dır; CORS başarısı değildir.
   Beklenmeyen kare teslimi veya decoded veri sonrası red eksikliği FAIL olmalıdır. Hata sonrası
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

## İzinli gerçek çevrimiçi kaynak — tek dosyada PASS

1. Kullanıcı/manager yalnız [Bumblebee on flowers](https://commons.wikimedia.org/wiki/File:Bumblebee_on_flowers.webm)
   için test yetkisi verdi. Dosyaya ait Own-work/CC0-1.0 kaydı ve normal CORS
   desteği doğrulandı. Bu yetki başka kaynak/video/dataset/training'e genişlemez.
2. Mevcut sayfada **Test authorized CC0 online video** seçin. URL girişi veya
   dosya upload'u yoktur; sabit orijinal Wikimedia URL'si normal HTML5 oynatılır.
   Browser'ın normal ağı/cache'i kullanılır; yeni extension izni istenmez.
3. PASS:35 geçerli rVFC kare,1920×1080 RGBA, artan mediaTime, mute ve normal
   anonymous CORS. FAIL: bozuk metadata/eksik örnek; BLOCKED: normal erişim/CORS,
   EME, codec/oynatma veya zaman aşımı engeli. Kaynak erişimi engellenirse proxy,
   mirror, tarayıcı flag'i veya güvenlik ayarıyla aşmayın.
4. Yalnız metrik JSON'u paylaşın; video/kare/kişisel geçmiş/HAR kaydetmeyin.
   Bu tek kısa koşu YouTube veya tüm platformların desteğini kanıtlamaz.

## Kalan manuel MV3 yükleme smoke — basit adımlar

1. `chrome://extensions` açın. Başka worktree'ye bağlı mevcut SafeVision'ı
   kaldırmayın, yeniden hedeflemeyin veya yenilemeyin.
2. Bu worktree için ayrı yükleme gerekiyorsa Developer mode → **Load unpacked**
   ile `C:/Users/q/Desktop/safe-vision-backend/apps/extension/dist` klasörünü seçin.
   Yeni izin/host erişimi beklenmez. Ajan bu yükleme/ayar işlemini yapmadı.
3. Yalnız bu klasörden yüklenen extension'ın popup'ını açın. “Protection is
   unavailable” ve “AI filtering is not implemented. Videos are not filtered.”
   metinlerini doğrulayın. Sonucu manager'a bildirin; bu bir koruma/filtreleme testi değildir.
