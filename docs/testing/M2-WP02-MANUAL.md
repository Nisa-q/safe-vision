# M2-WP02 — Chrome kontrollü test rehberi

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
