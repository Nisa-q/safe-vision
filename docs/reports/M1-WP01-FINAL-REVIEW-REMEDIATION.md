# Work package report — M1-WP01 limited final review remediation

- Status: **PARTIAL** — teknik düzeltmeler uygulanmış ve regression testleri geçmiş;
  gerçek hak/etik/yaş/kategori kararları ve bağımsız manager kabulü PENDING.
- Scope / requirements: aynı M1-WP01, REQ-01/02/15. Önceki teslim head
  `9de874eecd04a2b592f2fb15bdc02340f43216b2`; remote PR49 başlangıçta aynı head,
  base `c5482ff3eda340e0de26f33ec0c4c9e44a5e8e8d`, OPEN/unmerged doğrulandı.
- Branch / commit / PR / CI: `feat/m1-dataset-registry`, [PR49](https://github.com/Nisa-q/safe-vision/pull/49),
  issue4 açık. Bu rapor kendi commit hash'ini içermez; exact latest-head ve fresh CI
  PR açıklaması/checks ve son teslimde doğrulanır. Eski CI yeni değişikliğe kanıt değildir.

## 1. Tarih sözleşmesi kontrolü

Bulgu doğrulandı: pending condition için null tarih kabul ediliyordu, supersession
ise prior date non-null gerektiriyordu. Geçerli bekleyen koşul insan kararıyla
kapatılamıyordu. İlk pending tarihsiz olabilir: henüz kaydedilmiş karar tarihi yoktur.
Her superseding entry tam ISO tarihli ve checked_at'ten ileri olmayacak; önceki
tarih biliniyorsa daha erken olmayacak. Önceki null tarih için yapay alt sınır
üretilmez. Satisfied/revoked için reviewer/date/readable evidence şartları, scope,
amaç ve etik kapıları aynen korunur. Aktif pending/revoked condition kullanım açmaz.

`scripts/dataset_rights.py` yalnız kronoloji karşılaştırmasını bu sözleşmeye uyarlar.
Eski entry güncellenmez; immutable prefix ve operation kapsamı korunur. Yeni testler
tarihsiz pending→satisfied ile geçerli sentetik pilotu, pending→revoked ile kapalı
gate'i ve base-linked transition'ı doğrular. Eksik/future date, reviewer/evidence,
bilinmeyen source, known-date gerilemesi, operation değişimi ve etik onaysız pilot
reddedilir. Gerçek adaylarda onay üretmek yerine tamamen fictitious fixture kullanılır.

## 2. Squash-safe bootstrap kontrolü

Bulgu doğrulandı: önceki fallback Git'te feature commit9fab149 arıyordu; squash ve
branch deletion sonrası clean clone bu commit'i taşımayabilir. Kalıcı çözüm tek
metadata dosyasıdır: [review edilmiş v1 seed](../../datasets/registry/history/reviewed-v1.json).
Orijinal review edilmiş JSON byte'ları korunmuştur. Canonical SHA256 değişmedi:
`cc049f61fb372018fa7da2bc55b75e1ddcb057146c7f6fee927689f7242cbcf0`.

`scripts/check_dataset_registry.py` önce tam trusted event SHA'sının Git'te olduğunu
doğrular. Base registry varsa Git'teki o snapshot kullanılır. Sadece base registry
yoksa checkout'taki frozen seed okunur ve pinned digest kontrol edilir. Eski feature
commit artık dependency değildir. PR base ve ilk main push event.before aynı fallback'i
kullanabilir; daha sonraki main base'inde v2 snapshot doğrudan karşılaştırılır.
Eksik trusted commit/seed, malformed veya değiştirilmiş seed başarısızdır. Current
registry'ye fallback veya history check atlama yoktur. Workflow, permissions, Action
pinleri ve required ci-gate değiştirilmedi; fetch-depth0 korunur.

Gerçek regresyon: tamamen geçici yerel Git repo'da registry'siz main → feature →
squash commit → feature branch deletion → `clone --no-local --single-branch`.
Clone'da hem sentetik feature commit'in hem9fab149'un bulunmadığı ve feature ref'in
olmadığı assert edilir. Gerçek CLI ilk main-before ve v2 HEAD ile PASS verir;
seed bozulunca/silinince exit1, PASS yok ve raw traceback yok. PR-base comparison
ayrıca squash öncesi test edilir. Ağ veya gerçek proje merge/silme işlemi yapılmaz.

Tek frozen v1 kopyası gerekli metadata duplication maliyetidir; kalıcı tag/branch,
özel fetch, servis veya ağır audit framework eklenmedi. Digest/code değişiklikleri
review gerektirir; signed/tamper-proof audit veya hukuki doğruluk iddiası yoktur.
Manual dispatch snapshot-only ve unmerged intermediate history sınırları değişmedi.

## 3. Gelecek araştırma planı kontrolü

[Model strategy](../06-MODEL-STRATEGY.md) ve [verification queue](../research/VERIFICATION-QUEUE.md)
üç alternatifi **PROPOSED / uygulanmadı** olarak tutar:

- M1 annotation planı/M4 deney: offline SAM bbox→mask + insan QC, runtime SAM
  gerektirmeyen instance segmentation alternatifi. Pseudo-mask bağımsız ground truth
  değildir; annotation türetme hakkı ve insan maskeli kontrol subset'i gerekir.
- M4 object baseline/M7 karşılaştırma: ayrı object segmentation + temporal event
  detection versus shared-backbone multi-task learning; task interference ölçülmeden
  ortak backbone kararı verilmez.
- M1 label coverage audit/M4–M7 deney: incremental versus joint fine-tuning;
  eski negatifler yeni sınıf için etiketsiz olabilir, re-annotation ihtiyacı ve
  catastrophic forgetting aynı frozen grouped holdout'ta değerlendirilecek.

Mask IoU/Dice, small-object recall/AP, temporal coverage; latency P50/P95, FPS, CPU,
peak RAM ve eğitim maliyeti planlandı. Aynı koşul/donanım/split/bütçe, eski/yeni sınıf
ayrımı, offline annotation/QC ile runtime maliyetinin ayrılması ve N/A gerekçeleri
zorunlu. Hiçbir deney/indirme/eğitim başlatılmadı ve ölçüm sayısı üretilmedi.

## 4. Commands and test results

Komutlar repo root'ta, extension komutları `apps/extension` altında çalıştırıldı.
Mevcut Python3.14 ortamı, lockfile ve mevcut Node/npm araçları kullanıldı.

| Komut | Exit | Gerçek sonuç |
|---|---|---|
| `.venv/Scripts/python.exe -m pytest -q` (değişiklik öncesi) | 0 | 98 PASS |
| `.tools/python/bin/uv.exe sync --locked --group dev` | 0 | 28 resolved, 27 checked; lock değişmedi |
| `.venv/Scripts/ruff.exe check .` | 0 | All checks passed |
| `.venv/Scripts/ruff.exe format --check .` | 0 | Final run104 files already formatted |
| `.venv/Scripts/python.exe -m pyright` | 0 | 0 errors/warnings |
| `.venv/Scripts/python.exe -m pytest tests/test_dataset_registry.py -q` | 0 | 58 PASS |
| `.venv/Scripts/python.exe -m pytest -q` | 0 | 112 PASS; 14 yeni regression case, eski kapsam korundu |
| `.venv/Scripts/python.exe scripts/smoke_health.py` | 0 | Real loopback health + process cleanup PASS |
| `.venv/Scripts/python.exe scripts/check_dataset_registry.py --base-ref c5482ff3eda340e0de26f33ec0c4c9e44a5e8e8d` | 0 | Base-relative PASS; snapshot history/reviewed-v1.json;17 candidates |
| `.venv/Scripts/python.exe scripts/check_dataset_registry.py` | 0 |17 candidates;0 complete scores; no training-ready data |
| `.venv/Scripts/python.exe scripts/check_dataset_registry.py --base-ref 9de874eecd04a2b592f2fb15bdc02340f43216b2` | 0 | V2 trusted snapshot comparison PASS |
| `.venv/Scripts/python.exe scripts/check_docs.py` | 0 |83 local Markdown,0 errors; private local methodology dahil, clean CI'da yok |
| `.venv/Scripts/python.exe scripts/check_notebooks.py` | 0 |1 approved notebook,0 errors |
| `git diff --check` | 0 | Whitespace errors yok |
| `npm ci` | 0 | 159 installed,160 audited,0 vulnerabilities |
| `npm run lint`, `npm run format:check`, `npm run typecheck` | 0 each | PASS |
| `npm test` | 0 | 2 tests PASS |
| `npm run build`, `npm run verify:build` | 0 each | MV3 manifest/version/permission/assets PASS |

İlk focused run:57 PASS/1 FAIL; sandbox standart Git MSYS child başlatmayı engelledi.
İkinci tanı run exit1 aynı ortam hatasını gösterdi. Yetkili sandbox escalation ile
standart yerel clone testi58 PASS; Windows güvenlik politikası/ayarları değiştirilmedi.
Pyright exe wrapper da Application Control tarafından engellendi; aynı kurulu paketin
normal `python -m pyright` entry point'i başarılı, engelli binary/policy değiştirilmedi.
İlk shell remote okuması PATH'te gh olmaması ve sandbox DNS nedeniyle başarısızdı;
GitHub connector PR başlangıç head/base/state bilgisini doğrudan doğruladı.

Son belge/notebook/current+history/privacy kontrolleri PASS. Private file byte hash'i,
protected tracked dosyaların Git-normalized içerikleri ve seed'in orijinal byte/digest'i
doğrulandı; credential/private path taraması temiz. İlk koruma script'i CRLF çalışma
kopyasını LF Git blob'u ile doğrudan karşılaştırınca exit1 verdi; içerik değişimi
olmadığı `git diff --quiet HEAD -- <protected paths>` ile doğrulandı. Gerçek remote
`git ls-remote` ayrıca elevated standart erişimle başlangıç head/base'i doğruladı.
Fresh remote CI exact commit'e göre son teslimde kaydedilir. AI/capture E2E, GPU/model benchmark NOT RUN: bu pakette yetki veya
implementasyon yok; gerçek main push CI NOT RUN: merge/push-main yapılmadı, sentetik
ilk-main-push koşulu test edildi.

## 5. Changed files / documentation / decisions

- Hak validator'ı: nullable pending için tutarlı tarih geçişi.
- Registry validator'ı + frozen seed: squash-safe bootstrap; aynı canonical digest.
- Registry testleri: insan/etik negatifleri ve clean clone/squash/deleted branch CLI.
- Registry README, ADR-008 ve CI/test strategy: normatif tarih/seed sözleşmesi ve sınırları.
- Model strategy/verification queue: yalnız gelecekte yetkilendirilecek deney planı.
- CURRENT-STATE, ROADMAP, README test sayısı, CHANGELOG, risk/limitations ve docs index:
  gerçek teknik durum, açık kapılar ve bu rapora erişim. Eski raporlar değiştirilmedi.

Yeni dependency/lockfile/runtime/sürüm/extension manifest değişikliği yok. ADR-008
sınırlı güncellendi; yeni mimari veya model onayı yok. M0 historical reports/closure,
Colab evidence/notebook ve private methodology korunur.

## 6. Acceptance criteria / gates

| Kriter | Durum / kanıt |
|---|---|
| Pending tarih akışı, geçmiş korunumu, insan/etik kapıları | PASS; pozitif/negatif fixture + immutable transition |
| Feature object olmadan durable seed ve first-main-before | PASS; actual CLI clean clone regression |
| Eksik/bozuk baseline fail-closed | PASS; negative CLI ve trusted ref testleri |
| Araştırma alternatifleri yalnız M1/M4/M7 planı | PASS; model strategy/queue; uygulanmadı |
| Backend/extension kapsamı korunmuş | PASS;112 Python +2 extension |
|17 gerçek adayda izin/karar/yaş/kategori durumu | PENDING/restricted aynen korunur; hiçbir approval yok |
| Provider inquiry gönderimi | NOT RUN; taslaklar NOT SENT olarak korunur |
| Gerçek hak/etik/user/advisor kararları, manager acceptance | PENDING; teknik PASS bunların yerine geçmez |

## 7. Security, privacy, licensing / artifacts / limitations

Gerçek `candidates.json`, karar özeti ve sağlayıcı taslakları değiştirilmedi.17 aday,
37 kaynak gözlemi,0 actual grants; schema2 ve hiçbir training-ready veri yok.
Seed schema1 yalnız tarihsel metadata; eski deklarasyonları onaya dönüştürmez.
Hiçbir media/archive/annotation payload/model/weight retrieval, Drive, mesaj, satın
alma, eğitim, tag/release yok. Public CI secret/private media/Drive/GPU gerektirmez.
Kaynak lisansı/kurum hakları açık; provider URL permission değildir.

Local ignored `.tools/` altındaki özel hash/verification çıktıları Git'e alınmaz;
kullanıcı methodology untracked ve unpublished kalır. Git geçmişi insan imzalarını
veya kaynak haklarının doğruluğunu doğrulayamaz. Deney planları performans/koruma
garantisi değildir. Main hâlâ c5482ff closure-preparation belgelerinde; gerçek M0
CLOSED reconciliation bu açık PR'dadır. PR49 merge/issue4 closure yapılmaz.

## Kullanıcının yapması gereken işlemler

Bu teknik düzeltmeler için terminal, Drive veya indirme işlemi gerekmiyor.
[Karar özetindeki](../datasets/M1-WP01-DECISION-BRIEF.md) geçici7–12 yaş, sigara nesnesi,
fiziksel şiddet/korku alternatifi önerilerini danışmanla değerlendirin. Sağlayıcı/kurum
hakları ve etik onay ayrı dış kapılardır. [Taslaklar](../datasets/PROVIDER-INQUIRY-DRAFTS.md)
gönderilmedi; gönderim/imza izni burada talep edilmiyor veya varsayılmıyor.
Manager bağımsız review/kabulü sonrası yeni prompt gerekir; M1-WP02/M2 başlatılmadı.
- Recommended next package (başlatılmadı): aynı PR49 için bağımsız final review.
