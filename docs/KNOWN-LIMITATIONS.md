# Known limitations

## M2-WP03 research transport

Only owned-loopback fixture Origin is accepted. HTTP/WS/OpenCV roundtrip is not
YouTube/real live-platform/AI/child-safe proof. No broad extension host permission.
Private900s bootstrap and300s sessions require explicit setup/restart, not product
pairing. Native OpenCV timeout cannot terminate a running C operation; one worker
slot stays occupied until completion, with no queued jobs or raw fallback.
Wire cap640×360; higher resolution fails closed, no hidden downscale claim.
Logical pending/inflight bounds do not imply a fixed total process RSS limit.
Process benchmark excludes browser capture/display/audio. Historical93-frame
timeout cause UNKNOWN; hidden capture unsupported, watchdog2000ms unchanged.
Live timestamps have distinct origins; audio routing and A/V sync NOT RUN.
[WP03 report](reports/M2-WP03.md), [ADR013](adr/ADR-013-LOCAL-BINARY-FRAME-TRANSPORT.md).

0.0.3 targeted review özgün93-kare FRAME_TIMEOUT nedenini geriye dönük kanıtlamaz;
eski JSON'da visibility/callback/event sırası yoktur. Playing-gated ordering mock
reproducer bağımsız bir lifecycle bulgusudur.16-event trace/sayaçlar yeni koşular
içindir; hardware-controlled baseline, audio/A-V, hostile concealment ve gerçek
platform gate'leri açık kalır. [Hedefli rapor](reports/M2-WP02-TARGETED-REVIEW.md).
Manager teknik e69a913 subset ACCEPTED, genel WP02 PARTIAL; eski pending kayıtları
bu kabulden önceki snapshot'tır. M2 açık; WP03/model/transport yok.
Yeni native foreground152.4s VOD/144.8s live-like ve sayısal lifecycle kontrolleri
PASS; hidden negatif kontrolde callback pending kalıp2421.9ms sonra BLOCKED olur.
Background playback desteği yoktur; 2000ms watchdog değişmedi. Live metadata.mediaTime
ve HTML currentTime farkı gözlendi; clock eşlemesi/A-V sync doğrulanmadı.

## M2-WP02 güncel sınır — 2026-12-27

Yalnız kendi sessiz loopback VOD/live-like fixture'ında loaded-MV3 araştırması.
0.0.2 activeTab/scripting ister; önceki sıfır izin kaydı WP01 içindir. Raw gizleme
kontrollü sayfada brightness+opaque cover deneyidir; düşmanca DOM, ilk-kare sızıntısı,
DRM/PiP/iframe ve genel platform desteği garantisi yok. Minimize/background kare
akışını kesip FRAME_TIMEOUT/BLOCKED yapabilir. Restart açık eylem gerektirir.
Ses mute-only; duyulabilir audio routing ve A/V drift NOT RUN. VOD geleceğe seek
edebilir, live-like stream edemez; bu gerçek ağ canlı yayın testi değildir.
Capture-to-canvas süreleri ekran/ses uçtan uca gecikmesi veya AI throughput değildir.
WP02 PARTIAL; [kanıt ve kalan gate'ler](reports/M2-WP02.md). M2 açık, WP03 başlamadı.
Son entry/Restart revizyonunda ajan UI otomasyonu kullanıcı Escape sonrası BLOCKED.
Kullanıcı-assisted494 kare/33.4s foreground Restart/Pause PASS; ilk93 kare koşusu
FRAME_TIMEOUT/kesintisiz capture FAIL. Neden doğrulanmadı, diğer native gate'ler
NOT RUN. Kullanıcı195 kare live-like, removal BLOCKED, reload cleanup ve gri output
fullscreen smoke PASS sağladı; ilk-kare/hostile concealment sertifikası değildir.
Önceki373 kare/timeout gözlemi son benchmark değildir.
M1'in kabul/hak/veri durumları değişmedi; eski aşağıdaki WP01 durumları tarihseldir.

Güncel kabul: M2-WP01 COMPLETE/ACCEPTED ve kullanıcı/manager loaded-MV3 popup smoke
PASS; önceki NOT RUN kayıtları tarihseldir. Ajan yeni popup testi koşmadı.
M1-WP03 synthetic subset ACCEPTED/MERGED; full PARTIAL ve gerçek gate'ler açık.
M2 milestone/korumalı oynatım/diğer platformlar tamamlanmış değildir.
[Kabul kaydı](reports/M2-WP01-ACCEPTANCE-INTEGRATION.md).

## Targeted M2 review sonrası güncel sınır

Native Chrome kontrollü/CORS ve tek yetkili CC0 Wikimedia dosyasında1920×1080/35
kare capture PASS; [review](reports/M2-WP01-TARGETED-REVIEW.md). Diğer online
platformlar, DRM/iframe, A/V drift ve güvenli oynatım doğrulanmadı. Kısa online
örnek sürdürülebilir performans kanıtı değildir. Loaded-MV3 smoke NOT RUN; M1'in
mevcut Colab PASS/teknik kabul/PR57 merge ve açık hak/etik/veri gate'leri korunur.
Aşağıdaki online NOT RUN ve PR57 unmerged ifadeleri tarihsel snapshot'lardır.

## Güncel M2-WP01 sınırı — 2026-12-26

Kontrollü320×180 HTML5 capture/lifecycle ve gerçek CORS reddi ölçüldü;
[rapor](reports/M2-WP01.md). Üçüncü taraf online kaynak, MV3 yüklenmiş extension,
DRM, iframe/shadow-root, yüksek çözünürlük, ses/A/V drift ve güvenli oynatım
doğrulanmadı. rAF60 callback/sn unique kare oranı değildir. Model/filtreleme yok.
Windows Application Control yerel standart Pyright başlatıcısını engelledi;
ilke değiştirilmedi, CI typecheck kanıtı ayrı alınır. M1 paralel devam eder;
aşağıdaki eski durum ifadeleri tarihsel kayıtlardır, M1'i geriye götürmez.

## WP03 synthetic limits

Bounded own P3 square fixtures only; real training_ready=false. No real importer,
mask/event ground truth, perceptual dedup, dataset freeze or model performance.
Completeness is a declaration, not an omitted-box detector.70/15/15 seed42 is a
synthetic group experiment, not real stratification. Drive remains a plan.
[Delivery](reports/M1-WP03.md).


WP02 has actual CPython3.13.18 CI AND user CPU-only Colab evidence; seven pinned source hashes verified. Local3.13 remains unavailable/NOT RUN. Existing-stage special/link rejection
now precedes manifest reads; concurrent filesystem mutation remains outside scope.
User-executed pinned source notebook JSON is [archived and validated](reports/evidence/M1-WP02-COLAB-SYNTHETIC.json); synthetic/Colab technical subset COMPLETE. No Drive/real data
permission, no full WP02 acceptance or merge. [Report](reports/M1-WP02-REVIEW-REMEDIATION.md).

WP02 is PARTIAL: only offline preflight/safe ZIP/staging/index guard and generated
smoke implemented. Real media/Drive ingestion not executed (CPU-only Colab synthetic run PASS); no downloader,
decoder, annotation audit, dedup/split or training-ready promotion. ZIP only, conservative
portable names and small prototype limits; private single-writer scratch required.
Git guard is path/extension based, not full content DLP. [Detailed limits](adr/ADR-009-OFFLINE-INGESTION.md).
WP01 technical acceptance/PR49 merge and main CI PASS do not close its rights/ethics/
advisor gates; user research preferences approved, final dataset/taxonomy still pending.

3 Aralık 2026 — health-only runtime ve durum popup’ı var; AI model veya filtreleme yok.

- Browser access to third-party/DRM content, raw source concealment and future frame availability unverified. Not all sites supported; live skip impossible without future data.
- CPU performance, 30 FPS, latency and AV sync unmeasured; buffering cannot solve throughput deficit. Colab GPU limits variable, Drive IO and disk quota constraints.
- All dataset candidates pending file-level audit and rights. Sensitive categories may be deferred for ethics/consent. Clip labels may not provide precise intervals; boxes not masks. No approved training dataset or model.
- Model false negatives, FP and context ambiguity remain; inpainting may leave residual or produce artifacts, validator imperfect. Fail-closed applies unavailable/uncertain analysis, not proof of detection correctness. No guarantee of child protection/psychological benefit.
- Not audio semantic filtering in core scope; audio mute/seek and sync are playback safety. Age profile and category taxonomy not finalized.
- Public repository Nisa-q/safe-vision ve SafeVision adı doğrulandı; source license/model redistribution açık. Store/release yok. CI sonuçları [raporda](reports/M0-WP01-WP02.md); başarı varsayılmaz.
- Literature research not exhaustive; product claims not independently tested, some sources inaccessible. No first-in-world claim.
- Initial scope one object plus one scene candidate; additional categories conditional on evidence and resources. All targets provisional until baseline and validation.

Update after each discovery with scope, impact, workaround, issue/ADR and evidence; remove only when actually resolved and documented.

## Foundation review sonrası açık sınırlar

- M0-WP01 ACCEPTED; M0-WP02 ve remediation 9421c49 incelemesinde ACCEPTED; #2 doğrulanmış merge sonrası kapatılacak;
  PR #35 merge edilmedi, M0 açık. İlk rapor tarihsel kabul öncesi kayıttır.
- Runtime privacy yalnız production başlatıcısının default log config’i ve kilitli
  sürümlerle test edilir. Özel logger/config, doğrudan Uvicorn CLI ve gelecekte
  düz mesaj olarak yazılan hassas bilgiler için genel redaction garantisi yoktur.
- Python 3.14.2’nin gelecek ML bağımlılıklarıyla uyumu açık risktir; matris ve
  Colab/runtime ortam kararı M0-WP03’e atanmıştır, burada ML kurulmadı.
- `*.ipynb` şu anda global ignored; onaylı source notebook tracking ve output/
  credential/private path dışlama kontrolleri M0-WP03 gereksinimidir, uygulanmadı.
- Chrome envanterde görünmediğinden gerçek Chrome extension smoke NOT RUN;
  otomatik DOM/manifest/build kontrolleri manuel browser kanıtı değildir.

Bulguların ayrıntısı [remediation raporunda](reports/M0-WP02-REVIEW-REMEDIATION.md).

## M0-WP03 güncel sınırı

Önceki NOT STARTED/foundation merge pending kayıtları tarihseldir: PR #35 artık merged,
WP03 yetkiyle ayrı branch’te uygulandı. Global notebook ignore yalnız tek onaylı source
notebook için daraltıldı ve CI validator ile sınırlandı; bu her hassas içeriği garantiyle
bulmaz. ML matrix metadata/doküman seviyesidir, actual candidate install değildir.
2026-12-11 gerçek ücretsiz Colab T4 Torch CPU/CUDA smoke PASS; authentication blocker
çözüldü. Local Torch hâlâ yok; local GPU computation kanıtı değildir. Actual Colab
Python3.13, önerilen araştırma baseline3.12’den farklıdır; training_stack_approved=false.
Inspection-only profile değişken Colab preinstalled ortamını lock etmez.
M0 formal closure ve WP03 PR merge final review bekler. [Rapor](reports/M0-WP03.md).

## M1-WP01 sınırları — 2026-12-11

Registry17 aday metadata düzeyinde; hiçbir usable/unique/size/quality/file access
ölçülmedi, candidate approval yok. Scores annotation/practicality null, total null;
shortlist final sınıf/rank değil. Source code/dataset/annotation/weights/model hakları
ayrı. Danışman/user rights/ethics/yaş kararı PENDING, bu nedenle paket PARTIAL.
M0 artık [formally closed](reports/M0-CLOSURE.md); manual Chrome NOT RUN/non-blocking
ve source/institution rights açık. M1-WP02/Drive/ingest uygulanmadı.


## Review remediation limits

Scoped approval is future-record consistency, not user authorization to execute this
WP01. All actual grants remain empty, lifecycle unchanged. Provider-page reading is
not payload verification; VID terms remain unavailable to this tool, UBI read by
manager despite agent fetch failure. LIRIS unsigned collection EULA plus per-film
rights unresolved. History gate compares trusted base/seed, not every unmerged PR
intermediate commit; authentication of legal/human claims remains external review.
M0 external closure verified; main closure-preparation docs reconciled only in openPR49.

Final review supersedes the feature-object dependency: fallback is now a committed
digest-pinned v1 metadata seed. This survives squash/branch deletion; unavailable
trusted bases, missing or corrupt seeds still fail rather than waive history.
Null pending dates mean unknown decision date; later human decisions must be dated,
and known prior dates remain chronological. This does not authenticate human claims.
Offline SAM/instance segmentation, shared-backbone multi-task and incremental/joint
fine-tuning are only M1/M4/M7 research alternatives. No mask quality, forgetting,
latency/FPS/CPU/RAM or training-cost results exist yet; no model is approved.
