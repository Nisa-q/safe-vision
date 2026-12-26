# Work package report — M2-WP01

- Status: **PARTIAL**, manager kararıyla genel WP01 açık. Hedefli düzeltme ve
  native Chrome kontrollü/CORS/izinli online testleri PASS; bu teslimin bağımsız
  manager kabulü PENDING. M2-WP02/03 başlamadı.
- Scope / requirements: PR58 head `6e3a9fb7ddedd235cd2a029d3e1c9092d057db2a`
  üzerinden review completion; issue8, REQ-07/08/09/11/16/17. Manager önceki
  CI51928836232,112+20 test ve üç source SHA256'yı bağımsız doğruladı.
- Branch / commit / PR / CI: `codex/m2-wp01-video-capture`,
  [draft PR58](https://github.com/Nisa-q/safe-vision/pull/58). Main
  `d59c57c3493a1fa72a60b8a307733fc7868f7bce` (merged PR57) bu branch'e
  `d74ec854618013487e52d79ad59b9fb112c48d26` normal merge commit'iyle alındı.
  Son source/head/CI teslimde PR açıklaması ve ajan finalinde doğrulanır.
- Implemented outputs: CORS probe ayrı test edilebilir lifecycle'a taşındı.
  Beklenmeyen ilk kare hemen FAIL; sonradan timeout/denial bu sonucu değiştirmez.
  Decoded veri var ama beklenen red yoksa timeout FAIL; decoded kare yoksa NOT RUN.
  Tek izinli sabit Wikimedia URL'si için anonymous CORS, sessiz HTML5 oynatma,
  bounded35 callback/30 metrik örneği ve PASS/FAIL/BLOCKED sonucu eklendi.
- Changed files (önemli olanlar ve gerekçeleri): `capture-cors-check.ts` sonuç ve
  cleanup; `capture-online-check.ts` tek kaynaklı fizibilite; `capture-spike.ts` ve
  araştırma HTML'i iki probe'u açık düğmeyle çalıştırır. `capture-probes.test.ts`
  13 yeni mock regresyonu. Çekirdek `capture.ts` ve kontrollü ölçüm modülü değişmedi.
- Commands and test results: aşağıdaki tablo. Mock/unit kanıtı native browser
  sonucundan ayrıdır. Yeni dependency veya manifest izni eklenmedi.
- Acceptance criteria: aşağıdaki matris; genel WP01 COMPLETE sayılmaz.
- Data/model/benchmark versions and artifact paths: dataset/model N/A;
  [native aggregate kanıt](evidence/M2-WP01-NATIVE-REVIEW-2026-12-26.json),
  [review source/bundle hash'leri](evidence/M2-WP01-REVIEW-SOURCE-HASHES.json).
  Önceki in-app ölçüm ve eski source hash artifact'leri tarihsel olarak korundu.
- Documentation updates: CURRENT-STATE/ROADMAP/README/CHANGELOG/M02,
  test/security/limitations/risk kayıtları, ADR-010 ve Türkçe manuel rehber.
- Decisions and deviations / ADR: [ADR-010](../adr/ADR-010-HTML5-CAPTURE-SPIKE.md)
  hedefli review eki. Tek CC0 dosya ve normal HTML5/CORS; proxy, bypass, tabCapture,
  backend frame transport, model veya WP02 yok.
- Security, privacy, licensing checks: dosyanın kendi description sayfasında Own
  work/CC0 doğrulandı; site text lisansı ile medya lisansı ayrıldı. Kullanıcı bu
  nötr kaynağın kontrollü testini açıkça yetkilendirdi. Uygulama video/kare dosyası
  veya upload üretmez; yalnız mevcut self-generated CORS fixture yerelde ignored.
  Browser normal cache/network mekanizması değiştirilmedi. Response cookie/IP gibi
  alanlar artifact'e alınmadı. M1 rights/ethics/Colab/data statüleri korunur.
- Blockers, known limitations, unresolved risks: loaded-MV3 build smoke NOT RUN;
  başka worktree'ye bağlı olabilecek extension değiştirilmedi. Native Chrome için
  kullanıcı yalnız simge durumundaki pencereyi açtı; ölçümler ajan tarafından UI'da
  çalıştırılıp okundu. Tek kaynak/tek kısa online koşu; YouTube/diğer platformlar,
  DRM/iframe/A/V sync/korumalı oynatım destek iddiası yok. Raw görüntü çocuk koruması
  değildir. Genel WP01 ve M2 milestone açık, manager review bekler.
- Recommended next package (başlatılmadı): önce bu targeted review manager kabulü;
  M2-WP02 ancak ayrı prompt ile.

## Kaynak ve normal erişim doğrulaması

[Bumblebee on flowers](https://commons.wikimedia.org/wiki/File:Bumblebee_on_flowers.webm)
dosyasının description kaydı: Роман Рябенко, Own work, CC0-1.0. Bu kayıt hukuki
sahipliğin bağımsız garantisi değil; dosyaya ait açık lisans beyanıdır. Kullanıcının
bu test için açık yetkisiyle birlikte kullanıldı; M1 dataset/training grant'i değildir.
[CC0](https://creativecommons.org/publicdomain/zero/1.0/) ve
[Wikimedia reuse koşulları](https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use)
okundu; atıf/lisans bağlantısı araştırma sayfasında verilir, endorsement iddiası yok.

Dosya URL'sine yalnız HEAD: HTTP200, video/webm,2805838 byte,
Accept-Ranges=bytes, Access-Control-Allow-Origin=`*`; request Origin loopback.
Medya curl ile indirilmedi. Browser `crossOrigin='anonymous'` ve normal `<video>`
GET ile orijinal URL'yi açtı; alternatif mirror/proxy/flag veya access bypass yok.
Kaynak lisansı açık olsa da browser CORS ayrı teknik gate olarak gerçekten test edildi.

## Gerçek native Chrome sonuçları — 2026-12-26

Chrome159, Windows; aynı host, güç/GPU/arka plan yükü kontrol edilmedi. Kontrollü
fixture yeni MediaRecorder Blob'u olduğundan eski in-app ölçümle speedup kıyası yok.

| Native test | Gerçek sonuç |
|---|---|
| Kontrollü320×180, üçer rVFC/rAF koşusu | PASS; tüm boyut/RGBA/artan timestamp/renk kontrolleri; rVFC18.371–18.373 callback/sn, draw/read ortalama0.637–0.652ms |
| Pause/resume/seek/stop/removal/source change | PASS; beklenen SOURCE_REMOVED/SOURCE_CHANGED |
| Gerçek local cross-origin Canvas reddi | PASS; CANVAS_BLOCKED,0 delivered frame, decodedFrameReady=true |
| İzinli online orijinal1920×1080 video | PASS;35 callback,5 warm-up sonrası30 örnek; mediaTime0.007–0.990s |

Online kısa ölçüm: örnekler arası898.700ms,32.269 callback/sn; ortalama Canvas
draw/read30.057ms, P9549.400ms. Bu sub-second gözlem steady-state real-time veya
tüm encoded karelerin yakalandığı kanıtı değildir. Consumer/decode/UI/transport
bu işlem süresine dahil değildir. rAF yaklaşık60 callback/sn aynı decoded
pikselleri yeniden okuyabilir; unique-video FPS olarak yorumlanmaz.

## Kontroller ve kabul

| Kontrol | Durum / kanıt |
|---|---|
| `npm test` | PASS, exit0,33 test: önceki20+13 probe regression |
| `npm run lint`, `format:check`, `typecheck`, `build`, `verify:build` | PASS, her biri exit0; son source/build hash'leri native koşularla aynı |
| `.venv/Scripts/python.exe -m pytest` | PASS, exit0,176 test; main'in64 ek backend regresyonu dahil |
| Ruff check/format | PASS, exit0; son kontrolde121 dosya formatı uygun |
| `python scripts/smoke_health.py` | PASS, exit0; gerçek süreç/cleanup |
| `python scripts/check_dataset_registry.py --base-ref d59c57c3493a1fa72a60b8a307733fc7868f7bce` | PASS, exit0; main-relative history |
| Docs/notebook/index guard | PASS, exit0;93 Markdown/0 hata,2 notebook/0 hata,0 prohibited indexed paths |
| Beklenmeyen CORS frame → FAIL; no-decoded timeout → NOT RUN | PASS, mock regression; sonuçlar sonradan overwrite edilemez |
| Native kontrollü/CORS/online gate /07/08/11/17 | PASS, yukarıdaki gerçek UI kanıtı |
| Safe protected playback /09, diğer platformlar | NOT RUN / kapsam dışı |
| Loaded-MV3 smoke | NOT RUN; kullanıcı adımları rehberde, başka yükleme değiştirilmez |
| Manager kabulü / PR merge / issue closure | PENDING / NOT RUN / NOT RUN |

İlk yeni unit koşusunda32 PASS/1 FAIL: jsdom muted setter'ın zero-delay
volumechange görevi cleanup timer sayımına dahil olmuştu. Sadece bu DOM event'i
flush edilince33 PASS;8/16s watchdog temizliği hâlâ assert edilir. İlk registry
history komutunda `origin/main` adı full SHA bekleyen validator tarafından reddedildi;
aynı komut gerçek d59c57c full SHA ile PASS. Test/guard gevşetilmedi. Yerel standart
Pyright'ın önceki Windows policy engeli korunur; son standard CI ayrıca doğrulanır.

## Main uzlaştırma ve kullanıcı testi

PR57 merged/head48486e9/main d59c57c doğrulandı. Çakışmalar yalnız CHANGELOG,
README, ROADMAP, CURRENT-STATE, limitations ve ADR index'indeydi. İki paketin
bölümleri birleştirildi; main'den gelen M1 source/tests/notebook/registry/CI
dosyaları origin/main ile birebir korundu. M1 worktree ve WP03 geliştirmesine
dokunulmadı; WP03'ün main'deki teknik planını import etmek yeni implementasyon değildir.
Yeni main merge/Colab kabulü güncel üst kayıtta supersede edilir, eski raporlar korunur.
Main d59c57c için gerçek [push CI51928934831](https://github.com/Nisa-q/safe-vision/actions/runs/51928934831)
SUCCESS ayrıca doğrulandı. İsteğe bağlı yerel metodoloji bu worktree'de yoktur;
AGENTS standalone uygulandı, dosya indirilmedi/oluşturulmadı.

Ajan yalnız derlenmiş izinli test dosyalarını sunan127.0.0.1:8767 sunucusunu gizli
başlattı;30 dakika sonra kendiliğinden kapanır. Kullanıcı terminal çalıştırmadan
`http://127.0.0.1:8767/capture-spike.html` adresini açabilir. Sunucu upload endpoint'i
ve dizin listelemesi sunmaz. [Basit Türkçe adımlar](../testing/M2-WP01-MANUAL.md).
Exact latest-head CI PR58 açıklamasında ve son teslim raporunda doğrulanır;
önceki head'in CI başarısı yeni head için kullanılmaz. PR58 draft kalır.

Kota kesintisi sonrası Git/head/diff ve mevcut kanıtlar tekrar kontrol edildi;
native testler yeniden üretilmiş gibi sunulmadı. Source/bundle hash'leri yeniden
hesaplanıp aynı kaldığı doğrulandı,33 extension testi ve son statik/build/guard
kontrolleri tekrar PASS verdi.176 backend PASS, yukarıda kayıtlı değişmemiş
main-relative kaynaklar üzerindeki gerçek koşudur; son CI aynı suite'i tekrar çalıştırır.
