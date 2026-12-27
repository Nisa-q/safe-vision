# 11 — Güvenlik, gizlilik ve tehdit modeli

WP03 explicit research mode yalnız127.0.0.1 motoruna RAM frame roundtrip ekler.
Exact Host/fixture Origin, random kısa ömürlü header/subprotocol token, session/gen,
message/worker/queue/deadline sınırları ve no-store; body/frame/URL/secret log yok.
Private bootstrap public build/Git/statik fixture server'da yok; runtime local
dosyadır. Windows chmod aynı kullanıcıya karşı secret vault/ACL garantisi değildir.
Origin auth yerine geçmez; local malware/hostile fixture güven sınırı açık.
İzinler activeTab/scripting; no wildcard CORS/LAN/DRM bypass. Normal servis
health-only kalır. [ADR013](adr/ADR-013-LOCAL-BINARY-FRAME-TRANSPORT.md),
[testler ve açık gate'ler](reports/M2-WP03.md). Aşağıdaki no-network ifadeleri
WP02'nin tarihsel yerel transform sürümüdür. Dış ağ ve frame persistence eklenmedi.

M2-WP02 /0.0.3 yalnız açık popup eylemiyle activeTab+scripting kullanır. Geniş host,
otomatik content script, tabCapture/offscreen, captured-input storage/upload veya ağ
çağrısı yok. Kendi VOD fixture'ı yalnız RAM'de MediaRecorder ile üretilir.
Bundled isolated script yalnız belirlenmiş loopback fixture path'inde çalışır;
runtime mesajları kendi popup sender'ıyla sınırlıdır. Tek HTMLVideoElement input,
ayrı Canvas output, mute ve nötr hata çıkışı vardır; `protectionAvailable` her zaman
false. Kontrollü DOM cover/brightness deneyi hostile-page/ilk-kare/PiP gizleme
garantisi değildir. Stop ham videoyu yalnız paused/muted olarak geri verir ve açıkça
korumasız çıkıştır. CORS/DRM reddi bypass edilmez; tabCapture fallback yoktur.
Kendi fixture Blob/track/timer'ları RAM'de; pagehide cleanup, frame logging yok.
[ADR012](adr/ADR-012-CONTROLLED-MV3-PLAYER.md), [sınırlar](reports/M2-WP02.md).
Targeted tanılama yalnız kendi fixture'ında16 sabit event/state/clock kaydı ve
callback sayaçlarıdır. URL, frame bytes, exception veya diğer site aktivitesi yok.
Hata öncesi metadata frozen olur; root outputState neutral, pause/mute ve blackening
korunur. Görünürlük bilgisi güvenlik garantisi veya otomatik root-cause etiketi değildir.
Aşağıdaki sıfır izinli manifest ifadeleri önceki WP01 sürümünü anlatır.

Targeted M2 review, yalnız kullanıcının açıkça yetkilendirdiği CC0 Bumblebee
Wikimedia dosyasını sabit URL ile açık düğmeden normal HTML5 anonymous CORS
oynatır. Uygulama frame upload/storage/telemetry eklemez; referrer göndermez,
ses kapalıdır. Wikimedia'nın normal ağ/cache davranışı browser'a aittir. CORS
denial probe'da bir kare çıkması FAIL'dir; timeout bu sonucu NOT RUN'a çeviremez.
Kaynak lisansı/izin beyanı ve sanitize native ölçüm [review'da](reports/M2-WP01-TARGETED-REVIEW.md).
Bu tek kaynak M1 veri/training izni veya genel platform desteği değildir.

M2-WP01 araştırma modülü siteye otomatik eklenmez, manifest izni istemez ve piksel
transport/storage/logging içermez. Yalnız açık araştırma sayfası yerel fixture
üretir; gerçek CORS kontrolü açık düğmeyle diğer loopback hostname'den GET yapar.
Kendi üretilmiş sessiz fixture CORS testi için yerelde ignored dosya olarak
kaydedildi; yakalanan kareler kaydedilmez, Git'e medya girmez. Canvas taint/EME
capture'ı kapatır; kontrol bypass edilmez. Raw görünüm açıkça protection değildir.
İzinli gerçek online kaynak/korumalı output hâlâ açık gate'lerdir.
[ADR-011](adr/ADR-011-HTML5-CAPTURE-SPIKE.md), [rapor](reports/M2-WP01.md).

Research prototype not a guaranteed parental-control product. Fail-closed is a software invariant when analysis is unavailable; it cannot prevent ML false negatives on apparently valid results. No tests on actual children without separate ethical authorization. No data collection of viewers by default. Local-first inference. User activation and clear state indicators. Security and ethics precede functionality.

## Assets / trust boundaries

- Browser page/untrusted website and content script vs extension service worker/offscreen/player; webpage cannot request privileged capture or arbitrary backend commands.
- Loopback HTTP/WS service vs arbitrary local/web clients; local is not automatically trusted. bind 127.0.0.1 (IPv6 only if explicitly managed), check expected extension origin, session token random/short-lived, handshake and session scoping; no wildcard CORS. Origin not sole authentication (non-browser can spoof). Avoid token in URL/log; bootstrap local pairing mechanism design at M2, token not embedded in public JS. Handle DNS rebinding/Host validation, no LAN bind by default. Limit sessions, message size/rate, decode dimensions, queue bytes, timeout. No arbitrary file paths, command execution or URL fetching from requests.
- Private Drive/Colab vs public GitHub/CI: least access, no secrets, no raw media in Git or artifacts, approved data only. Training not linked to runtime network. Restricted data processing rights verified for cloud.
- Model/checkpoint upstream supply chain: official sources, pin exact hash/version, license review, avoid untrusted pickle/remote code; archive extraction safe. SBOM/dependency scan, action pinning.

| Threat | Mitigation / test |
|---|---|
| Untreated original frame/audio | independent controlled player, mute, cover before source decode visible; test initial/seek/fullscreen; if cannot guarantee, mark unsupported |
| False-negative model | validation recall, temporal miss/exposure metric, uncertainty and policy; no promise |
| Inpaint residual/new harmful pixels | mask validation, output detector/quality heuristic, block if unreliable |
| Stale result after seek | generation ID, cancellation, exact timestamp checks, double gate |
| Queue exhaustion/slow CPU | backpressure, bounded worker/timeout, fail closed |
| Hostile video payload | size limits, allowed encodings, decoder checks, no zip slip |
| Unauthorized local API | loopback + origin/host/token, scope, negative tests |
| MV3 permissions misuse | minimal host permissions, user action, revoke capture, no remote code |
| Sensitive dataset leakage | rights/ethics gate, private access, no public examples or notebook outputs |
| Secret in public commit | precommit/scanning, rotate/revoke, history remediation only with owner |
| Supply-chain compromise | SHA pins, lockfile, review releases, no privileged fork code |
| Invalid model update | signature/attestation where used, hash and compatibility, rollback/block |

## Data handling policy

No child sexual abuse data whatsoever. No collection of age-ambiguous intimate images. For adult-only sensitive data, verified lawful consent/source and institutional guidance, license/training/cloud/distribution permissions required; do not use until approved. Prefer safe synthetic fixtures and non-sensitive datasets. Public report only aggregate or permissible anonymized metadata; not graphic sample links. Do not use children as evaluation participants, or infer psychological benefit, without ethics approval. YouTube/source platform terms and copyright respected; no DRM bypass or unauthorized download. Temporary runtime frames held in memory only, drop after use; no recording by default. Logs stage metrics and anonymous session ID; no raw frames/audio/URLs/history/tokens. Retention settings documented and limited; dataset retention based on source conditions. Never upload unauthorized content to third-party telemetry.

## Incident response and privacy UX

User can stop protection explicitly; show unprotected state, not implicit raw fallback. Capture indicator/consent, local processing explanation and limitations. On crash/timeout block/mute, recover only verified readiness/coverage. Security issue private channel, stop distribution if critical, rotate leaked credentials, evaluate exposure and patch; release/rollback after validation. M11 threat review includes malicious page/fork/decoder/weights and browser fault injection. See root SECURITY and test strategy.

## M0 runtime exception logging correction

Sanitized HTTP error handler tek başına process log gizliliğini sağlamaz:
Starlette error middleware exception’ı yeniden yükseltir, Uvicorn kendi error
logger’ıyla traceback yazabilir. Kilitli sürümlerde bu sızıntı gerçek süreçle
doğrulandı ve default runtime log sink’inde exception record mesajı/args/traceback
alanları sabit runtime_exception / INTERNAL_ERROR olayına dönüştürüldü. Severity
ve lifecycle logları korunur; exception akışı, cancellation veya system-level
exception handling değiştirilmez. Ayrıntı ve kanıt [remediation raporunda](reports/M0-WP02-REVIEW-REMEDIATION.md).

Desteklenen güvenli başlatıcı `uv run --locked safevision` veya `python -m safevision`.
Doğrudan `uvicorn safevision.api:app`, özel logging config/handler veya ileride
hassas veri içeren düz log mesajları bu regresyonun kapsamı değildir. Medya veya
secret loglamak yasaktır; bu filtre genel amaçlı secret redactor değildir.

## Source notebook ve preflight gizliliği

Yalnız ml/notebooks/00_environment_check.ipynb explicit allowlist ile track edilir; outputs/count/attachments/extra metadata ve media/credential/private path/Drive ID desenleri validator tarafından reddedilir. Hata mesajları eşleşen değeri yazdırmaz. Desen taraması encoded/obfuscated sırları veya her semantik hassas içeriği garantiyle bulamaz; public diff manual review gerekir. Çalıştırılmış notebook çıktıları Git’e alınmaz. Preflight NVIDIA XML’den yalnız product/VRAM/driver/CUDA alanlarını çıkarır; UUID/serial/process/user/path/envdump raporlamaz. Rapor küçük JSON’dur; lokal çıktı preflight-reports veya ignored tools altında tutulur.
