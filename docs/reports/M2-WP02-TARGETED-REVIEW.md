# Work package report — M2-WP02 targeted manager review

- Status: **PARTIAL**. Manager e69a913/CI52015691955 teknik geliştirme alt kapsamını
  ACCEPTED doğruladı; genel WP02, güvenilirlik ve gerçek platform gate'leri açıktır.
- Scope / requirements: Issue9, REQ-07/08/09/11/16/17;93-kare FRAME_TIMEOUT
  incelemesi, sınırlı tanılama,120s native foreground ve sayısal lifecycle kontrolleri.
  Hedef YouTube/desteklenebilir online video eklentisidir; fixture yalnız test aracıdır.
- Branch / commit / PR / CI: `codex/m2-wp02-controlled-capture`,
  implementation `56b5859b68d97b867d4dfb9cae592c1994f7de97`,
  [mevcut draft PR61](https://github.com/Nisa-q/safe-vision/pull/61).
  Son teslim head/exact CI PR açıklamasında ve ajan raporunda ayrıca doğrulanır.
- Implemented outputs:0.0.3 / buildTag `wp02-targeted-review-v1`; idempotent
  `playing` callback retry; capture pending/received/stale/delivered sayaçları,
  son16 sabit lifecycle olayı, visibility/focus/media-state ve hata öncesi frozen
  snapshot. Callback/observer cleanup ve nötr hata çıkışı korunur.
- Changed files: capture.ts, controlled-player.ts, iki ilgili test dosyası ve
  extension sürüm/manifest/lock; ilgili rapor/ADR/manual/current/roadmap/test/risk.
  Yeni dependency/izin yok; M1 ve diğer worktree dosyaları değiştirilmez.
- Commands and test results: `npm run lint`, `npm run typecheck`, `npm test`,
  `npm run build`, `npm run verify:build` exit0;61 test PASS/4.30s.
  `pytest -q` exit0;247 PASS/10.34s. Format/docs/CI son teslimde doğrulanır.
  `npm run format:check`, Ruff check/format, docs102 Markdown/0 hata,2 notebook,
  registry history full baseline e69a913ff7bbf30976747c95ce0b289bec04d4a5,
  indexed payload guard ve gerçek health/process cleanup PASS/exit0. İlk registry
  çağrısında kısa SHA doğrulama tarafından reddedildi; full SHA ile tekrar PASS.
  Kontrollü red-phase aşağıda ayrı kaydedilir, gerçek başarısız koşu gizlenmez.
- Acceptance criteria: unit regression PASS; native sonuçlar aşağıda ayrı tutulur.
  Native VOD/live-like >=120s, seek/generation, resize, DPR/zoom restore ve source
  change-before-Restart PASS; hidden capture continuity FAIL/unsupported, güvenli
  kontrollü BLOCKED çıkışı PASS. Genel platform/audio gate'leri NOT RUN.
  Eski93-kare koşusu FAIL olarak korunur; manager teknik kabulü yeni review kabulü
  veya tüm paketin kapanışı sayılmaz.
- Data/model/benchmark versions and artifact paths:0.0.3, aynı kendi sessiz320×180
  VOD/canvas-stream fixture; monochrome-invert-v1. Source/build SHA256 ve native
  aggregate evidence; video/frame/kişisel screenshot yayımlanmaz. Model/veri yok.
  [Sanitize native kanıt + source/build SHA256](evidence/M2-WP02-TARGETED-REVIEW-2026-12-27.json).
- Documentation updates: bu hedefli rapor, CURRENT/ROADMAP/M02, test/limitation/risk,
  [ADR012](../adr/ADR-012-CONTROLLED-MV3-PLAYER.md),
  [manuel rehber](../testing/M2-WP02-MANUAL.md). Önceki geçerli snapshot'lar korunur.
- Decisions and deviations / ADR: watchdog2000ms ve250ms denetimi değişmedi;
  hidden/background istisnası veya raw fallback eklenmedi. Accepted capture modülü
  bu hedefli yetkiyle küçük lifecycle retry/metadata değişikliği aldı.
- Security, privacy, licensing checks: yalnız sabit event adları, sayaç, sayısal
  clock/state;16 olay bounded trace, hata anı tek frozen trace. URL, medya bytes,
  exception metni, geçmiş site aktivitesi yok. Piksel kuyruk/kayıt/upload yok.
- Blockers, known limitations, unresolved risks: özgün93-kare olayında event trace
  bulunmadığı için kök neden **UNKNOWN**. Duyulabilir audio routing/A-V sync, ilk-kare/
  hostile-page/PiP güvenliği ve izinli gerçek platform e2e gate'leri açık kalır.
- Recommended next package (başlatılmadı): manager hedefli sonuç değerlendirmesi;
  WP03/transport/model veya yeni iş paketi başlamadı. PR merge/issue close yok.

## Investigation and falsifiable hypotheses

1. Eski93-kare JSON yalnız son BLOCKED/FRAME_TIMEOUT ve paused/muted state içerir;
   bu state block cleanup sonrasıdır. Eski görünürlük/callback/event sırası yoktur.
   Minimize/occlusion, pending callback starvation, loop/seek veya pause/resume
   kaynaklı olduğunu geriye dönük kanıtlamak mümkün değildir.
2. Eski kod `play` event'inde scheduling koşullarını deniyor, fakat `playing`
   event'inde tekrar denemiyordu. `play` sırasında ended/seeking yüzünden scheduling
   reddedilip sonraki playing geldiğinde pending callback oluşmaması mock ile
   yeniden üretildi. Tek playing listener kaldırılarak çalıştırılan
   `npm test -- tests/capture.test.ts -t 'retries on playing'` exit1: pending=false,
   expected=true. Listener geri konduktan sonra61 test PASS. Bu bir lifecycle
   ordering regression'ıdır; özgün native timeout'un kök nedenini kanıtlamaz.
3. 40 loop/seek iterasyonu80 kare,40 eski callback reddi ve tek pending callback
   ile PASS. Pause/resume/seek epoch/generation davranışı korunur. Ek watchdog
   testleri hidden durumda da2250ms içinde BLOCKED, pause istisnası, nötr output,
   frozen pre-cleanup state ve10000 karakter altı bounded snapshot'ı doğrular.
4. Watchdog'un playing/seeked sırasında mevcut clock reset davranışı değiştirilmedi.
   Tanılama `actualFrameAgeMs` ile `watchdogAgeMs` değerlerini ayrı gösterir; böylece
   event reset'i gerçek kare teslimiyle karıştırılmaz. Callback sayaçları controller
   instance ömrüne, output frames/eventCounts restart sonrası oturuma aittir.
5. `visibilityState` ve `document.hasFocus()` browser tarafından bildirilen durumdur;
   tek başına fiziksel ekran/occlusion kanıtı değildir. rVFC callback teslimi ve event
   durumları birlikte incelenir; hiçbir sinyal tek başına kök neden etiketi üretmez.

API semantiği kaynakları: [MDN rVFC](https://developer.mozilla.org/en-US/docs/Web/API/HTMLVideoElement/requestVideoFrameCallback),
[MDN playing](https://developer.mozilla.org/en-US/docs/Web/API/HTMLMediaElement/playing_event),
[MDN visibilityState](https://developer.mozilla.org/en-US/docs/Web/API/Document/visibilityState).

## Native review matrix

Native Google Chrome159.0.8154.113 / Windows, user-loaded0.0.3; ajan gerçek native
AX JSON'u okudu ve kontrollü hata screenshot'larını yalnız yerelde gördü.
Kullanıcı zorunlu extension reload/popup Start yaptı; fixture hazırlığı, Restart,
pause/seek/resize/zoom/source change/negatif kontrol/cleanup ajan tarafından yürütüldü.
Popup click'i araçta `element ... not available` döndürdüğünden yalnız bu zorunlu
gesture kullanıcıya bırakıldı. Önceki494/195 kare kanıtları korunur,120s diye yeniden
etiketlenmez. Son iki uzun koşuda başlangıç ve bitiş focus/visible, kaydedilmiş
blur/visibility-change yoktur; bunlar browser operasyonel durum sinyalleridir.

| Kontrol | Gerçek sonuç |
|---|---|
| Foreground VOD | PASS:2659 kare/152413.300ms,17.4394 callback FPS, mean1.0200/p951.7000ms (ilk300 CPU örneği), native320×180.38 loop/seeked,39 playing; maxFrameGap118.600ms |
| Foreground live-like | PASS:2806 kare/144846.700ms,19.3653FPS, mean0.8073/p951.3000ms (ilk300); native320×180.1 playing,0 seek; maxFrameGap107.400ms |
| Pause/seek/resume | PASS: paused VOD currentTime2.0602 →0.5; callback.generation47 →48; output neutral ve frames2659 sabit. Resume/resize snapshot2750 kare/generation49 (arada loop dahil) |
| Resize | PASS: native320×180 sabit, CSS599.1898×337.0443 →479.99997×269.99998; physical791×446 |
| Zoom/DPR | PASS: Chrome UI100% →110% →100%; DPR1.645833373 →1.810416698 →1.645833373, native320×180 sabit; test physical870×490; eski değer geri getirildi |
| Source change, Restart öncesi | PASS: Create live-like sonrası SOURCE_CHANGED/BLOCKED, frames3129, root paused/muted/blackened/cover=true, outputState neutral, protection=false. Frozen failure readyState0; gerçek nötr Research output unavailable görüntüsü görüldü |
| Hidden negative control | Capture continuity FAIL/unsupported; kontrollü BLOCKED PASS. Live yeniden oynatılıp extension sekmesine geçildi. hidden event175266.200ms, block177655.400ms; failureState readyState4, paused=false, pendingCallback=true ve actual/watchdog age2421.900ms. Root paused/muted/neutral=true; nötr ekran görüldü |
| Cleanup | PASS: fixture reload sonrası No loaded-extension capture yet; stream/track/session pagehide cleanup. Yeni gesture olmadan capture başlamadı |
| Audio / gerçek platform / hostile safety | NOT RUN: sessiz fixture gerçek audio routing/A-V drift, YouTube/network-live veya ilk-kare/PiP/hostile DOM garantisi değildir |

Callback sayaçları ölçülen Restart öncesini de içeren instance ömrüdür: VOD teslim
sayacı3117−458=2659, live6393−3587=2806; session frames ile eşleşir. FPS aritmetiği
ayrıca doğrulandı. Pause/seek sonrası mixed snapshot'taki27.166s ve negatif kontroldeki
25.900s maxFrameGap bilinçli pause aralıklarını içerir; sürekli koşu starvation'ı
diye sunulmaz. Uzun kesintisiz koşuların max gap değerleri yukarıda ayrıdır.

Gizli-sekme kontrollü deneyinde pending callback varken >2s yeni kare teslim
edilmediği gözlendi. Bu yeni deney için visibility-associated starvation kanıtıdır;
Chrome'un iç decoder nedeni veya eski93-kare olayının nedeni kesinleştirilmedi.
Watchdog limit2000ms kaldı; gerçek callback/timer teslim jitter'ı nedeniyle ölçülen
tespit2421.9ms oldu, kesin hard-real-time deadline iddiası yoktur. Hidden istisnası
veya timeout artırımı uygulanmadı. Yeni `playing` retry'nin tarihsel olayı düzelttiği
iddia edilmez; ayrı red/green regresyonla kapsanan lifecycle iyileştirmesidir.

Live snapshot frame mediaTime159.496528s ile HTML currentTime144.905801s farklı
gözlendi. Clock-origin/eşdeğerlik doğrulanmadı; A/V drift veya wire timestamp
eşlemesi kanıtı değildir. REQ-08/gerçek live timing gate'i açık tutulur.
Tanılamalı ölçüm eski kısa koşulara karşı hızlanma veya kontrollü hardware baseline
iddiası taşımaz. Capture→Canvas CPU istatistiği ilk300 örnektir; display/audio/network
gecikmesi değildir. Makine yükü/GPU/bellek karşılaştırması yapılmadı.

## Remaining decision

Manager teknik baseline kabulü korunur; yeni hedefli sonuçlar review bekler.
Yalnız foreground own-fixture supported research mode gösterildi. İzinli gerçek
platform fizibilitesi M2 kalan planında OPEN; sonraki pakete geçilmedi. Eski93-kare
FAIL kaydı, timestamp/visibility sınırlamaları ve audio gate'leri kapatılmadı.
