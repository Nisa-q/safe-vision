# M2-WP02 — Chrome kontrollü test rehberi

## Targeted review —0.0.3

Manager e69a913 teknik subset ACCEPTED, genel WP02 PARTIAL. Yeni tanılama için
0.0.3 reload ve popup Start gereklidir; agent mümkün olan sayfa adımlarını yürütür.
Yalnız popup/izin-yenileme otomasyonca yapılamazsa kullanıcıya bırakılır.

1. Aynı backend/dist extension0.0.3 yüklemesini yenileyin. Fixture hazırlandıktan
   sonra popup Start, popup dışına click; Escape tool'u durdurabilir. JSON'da
   buildTag `wp02-targeted-review-v1` olmalı. Başka worktree extension'ını değiştirmeyin.
2. VOD Restart → Chrome foreground120s → Pause. `intervalMs >=120000`, görünürlük/
   focus değişimleri, seeked/playing sayıları, callback pending ve maxFrameGap
   birlikte kaydedilir. Kısa snapshot veya mock timer120s sonucu sayılmaz.
3. Pause halinde Seek0.5s → JSON: diagnostics.sourceTimeSeconds ve callback.generation
   karşılaştırılır; outputState neutral olmalı. Resume ile yeni generation kareleri
   gelmeli. Resize sonrası Resume/Pause ile CSS boyutu değişirken native320×180 sabit
   kalmalı. Zoom'u bir kademe değiştirip aynı kademe geri alın; DPR önce/sonra/restore
   JSON'u alın. Yeni zoom değeri test sonunda kalıcı bırakılmaz.
4. Aktif VOD → Create live-like → **Restart öncesi** BLOCKED JSON/screenshot
   gözlemi: pause/mute, blackened/cover, outputState neutral; otomatik raw fallback
   olmamalı. Sonra Restart →120s foreground live-like → Pause ve aynı kontroller.
5. FRAME_TIMEOUT olursa failureState pre-cleanup durumdur; root paused/muted ve
   outputState cleanup sonrasıdır. pending=true starvation ile pending=false chain
   durumunu ayırmaya yardımcı olur; tek başına tarihsel93-kare nedenini kanıtlamaz.
   diagnostics.actualFrameAgeMs ve watchdogAgeMs ayrı clock'lardır; event reset'i
   yeni kare teslimi değildir.16-event trace bounded, sayısal counters instance
   ömrü/session ayrımı hedefli raporda açıklanır. URL/piksel paylaşılmaz.

Native yapılamayan adımlar NOT RUN/BLOCKED bırakılır. Eski geçerli494/195 karelik
kanıt yeniden koşulmak zorunda değildir; aşağıdaki ilk teslim prosedürü tarihseldir.
Ses fixture'ı sessizdir; audio routing/A-V drift veya gerçek platform testi değildir.

Bu araştırma demo'su AI filtreleme veya çocuklar için güvenli oynatma sağlamaz.
Nihai hedef normal çevrimiçi videoda eklentidir; bu sayfa yalnız kendi sentetik
geometrik videosuyla mekanizmayı test eder. Dosya yüklemeyin, üçüncü taraf medya
veya kişisel tarayıcı görüntüsü paylaşmayın.

Teslimde ajan UI otomasyonu Escape sonrası BLOCKED kaldı. Kullanıcı-assisted
foreground Restart/Pause494 kare JSON'u PASS; ilk93 kare koşusunda timeout FAIL
korunur. Live-like195 kare/pause, removal BLOCKED, reload cleanup ve gri output
fullscreen kullanıcı-assisted smoke PASS. Önceki373 kare gözlemi son build'in
kabulü değildir. Aşağıdaki adımlar
kalan doğrulama/tekrar içindir; henüz uygulanmamış adımlar PASS varsayılmaz.

## Kullanıcı Chrome adımları

1. `chrome://extensions` açın. Yalnız
   `C:/Users/q/Desktop/safe-vision-backend/apps/extension/dist` konumundaki
   SafeVision'ı yenileyin; sürüm0.0.2 olmalı. Başka worktree extension'ına dokunmayın.
   Yeni izin varsa yalnız açık kontrollü test kapsamını okuyarak değerlendirin.
2. [Kontrollü fixture](http://127.0.0.1:8767/controlled-fixture.html) açın.
   Bağlantı yoksa geçici sunucu bitmiştir; ajan tarafından yeniden hazırlanmalı.
   Güvenlik duvarını veya Chrome güvenliğini değiştirmeyin.
3. **Create VOD fixture** tıklayın, yaklaşık dört saniye sonra **VOD ready** bekleyin.
4. Araç çubuğundan SafeVision popup'ını açın, **Start controlled demo** tıklayın,
   popup dışına tıklayıp kapatın. Bu kullanıcı eylemiyle tek-video yakalama başlar.
   Sayfada ayrı gri ters-renkli görüntü ve araştırma kontrolleri görünmeli.
   `phase:RUNNING`, frames artışı, `protectionAvailable:false` ve `muted:true`
   beklenir. Hata varsa başarı yazmayın; hata kodunu kaydedin.
5. **Pause / resume research input** ile duraklatın; sayacı iki okumada kontrol edin.
   Tekrar başlatın, sayacın arttığını doğrulayın. **Seek VOD to 0.5s** generation
   değişimi ve yeni kareler üretmeli; eski çıktı seek sırasında nötrlenir.
6. **Resize video shell** ile CSS width/height değişimini, native320×180'in
   korunmasını kontrol edin. Chrome zoom'u değiştirirseniz önce eski zoom'u not
   edin, DPR/physical koordinatlarını karşılaştırın ve aynı zoom'a geri dönün.
7. **Fullscreen controlled output** yalnız kontrollü shell'i tam ekran yapmalı;
   gri output kalmalı. Escape ile çıkın. Native video/PiP desteği varsaymayın.
8. **Stop research capture**: STOPPED, EXPLICIT_EXIT_UNPROTECTED, paused/muted,
   coverConnected:false beklenir. Ham kaynak bundan sonra korumasızdır.
   **Restart research capture** açık eylemi yeni ölçüm oturumu başlatmalı.
9. Capture açıkken **Create live-like fixture** kaynak değişimiyle BLOCKED
   üretmeli. **Restart research capture** ile yeni hazır stream'i seçin;
   timing:live-no-forward-seek beklenir, seek düğmesi geleceğe atlamamalı.
10. **Remove input (fault test)**: BLOCKED, nötr çıkış, pause/mute beklenir.
    Sayfa yenilenince eski session/kontroller yok olmalı; yeniden VOD üretip
    popup üzerinden açıkça Start yapmadan capture başlamamalı.
11. Chrome'u minimize etmek/frame throttling watchdog'u tetikleyebilir. BLOCKED
    dürüst sonuçtur; otomatik raw playback fallback olmamalı. Test sonunda Stop
    veya sayfa yenileme ile oturumu bitirin.

JSON metnindeki yalnız ölçüm alanları raporlanabilir; medya, frame veya kişisel
ekran görüntüsü GitHub'a yüklenmez. Sessiz fixture gerçek audio routing veya A/V
drift kanıtı değildir. YouTube/live platformları bu prosedürle test edilmiş sayılmaz.

## Teslimde kalan kullanıcı doğrulaması

Son kod değişmedi; mevcut0.0.2 yüklemesini sırf belge commit'leri için yeniden
yüklemek gerekmez. Manager isterse kalan native ölçümler şu şekilde alınabilir:

1. VOD oturumunda Resume → Seek0.5s → kısa süre sonra Pause yapın. Önceki/sonraki
   JSON'da generation ve yeni frame/mediaTime değişimini karşılaştırın.
2. Resume → Resize → Pause ile native320×180 sabitken geometry.css boyutlarının
   değiştiğini kaydedin. Ayrı bir Chrome zoom/DPR koşusu yaparsanız önceki zoom'u
   not edip test sonunda geri alın. Mevcut tek-DPR JSON değişim testi sayılmaz.
3. Aktif VOD'da Create live-like tıklayın; **Restart öncesi** BLOCKED hata JSON'unu
   alın. Sonra Restart yapabilirsiniz. Mevcut live/removal JSON'ları bu geçiş
   anının yerine geçmez.

Gerçek audio routing/A-V drift, hostile-page/PiP/ilk-kare garantisi ve gerçek
YouTube/network-live testi bu fixture'dan doğrulanamaz; manager kararı/açık yetkili
kaynak ve uygun ayrı test tasarımı gerekir. Kendiliğinden sonraki paket başlatılmaz.

## Geliştirici hazırlığı ve komutlar

`apps/extension` içinde `npm run build` ve `npm run verify:build` gerekir. Fixture
HTML/JS yalnız loopback'e bağlı geçici, salt okunur static server ile sunulur;
bu sunucu backend/transport değildir, LAN veya wildcard bind yapılmaz. Ajan yerel
sunucuyu hazırladığında kullanıcı terminal komutu çalıştırmak zorunda değildir.
Unit test komutları `npm run lint`, `npm run format:check`, `npm run typecheck`,
`npm test`; bunlar native test sonucu yerine geçmez. Gerçek durumlar ve kalan
NOT RUN gate'leri [teslim raporunda](../reports/M2-WP02.md) tutulur.
