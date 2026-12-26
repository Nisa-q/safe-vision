# Work package report — M1-WP02 Colab evidence acceptance

- Status: **PARTIAL** — sentetik/CPU-Colab teknik hazırlık alt kapsamı COMPLETE;
  tam WP02 gerçek hak/etik/Drive/ingestion ve bağımsız teslim kabulü bekliyor.
- Scope / requirements: issue5, REQ-02/14/15/17. Gerçek kullanıcı JSON'unu doğrulama,
  safe evidence arşivi, durum uzlaştırması ve yalnız WP03 sentetik teknik planı.
- Branch / commit / PR / CI: codex/m1-wp02-safe-ingestion; [Draft PR57](https://github.com/Nisa-q/safe-vision/pull/57)
  açık/unmerged. Başlangıç head4c536d577fb5d42af413d5b49306e2e416b68021 remote ile
  eşleşti; güncel kanıt commit'i ve exact latest-head CI son teslim/PR checks'te.

## Gerçek kanıt, provenance ve doğrulama

Kullanıcının yerel indirme klasöründeki synthetic-ingestion-report.json gerçekten
bulundu; yeniden üretilmedi veya CI/local raporuyla değiştirilmedi. Kullanıcı gerçek
CPU-only Colab koşusunu tamamladı, manager JSON ve kaynak hash'lerini bağımsız
incelediğini bildirdi. Bu teslimde ajan Colab'ı yeniden çalıştırmadı; dosya/schema ve
kaynak byte doğrulamasını yaptı. Dosya yoksa/uyuşmazsa ilerlememe kuralı korundu.

[Orijinal safe JSON](evidence/M1-WP02-COLAB-SYNTHETIC.json) mevcut
scripts.ingestion_smoke_check.validate_report ile PASS. Strict duplicate-key JSON
loader kullanıldı; report allowlist dışı alan, path, credential veya raw exception yok.
Orijinal1388 byte aynen kopyalandı; yeni run/ölçüm veya tarih alanı uydurulmadı.
Dosya SHA256:
`750b256130f6cec3cdf342dd5beb347b62515808086e90449bd0fe4f7ec12c38`.

| Gerçek rapor alanı | Doğrulanan değer |
|---|---|
| execution_environment | colab — kullanıcı koşusu, manager doğrulama beyanı |
| python |3.13.18 |
| repository.commit |45d8bb5fc122656cf5d8a6362baba501c469fa96 |
| repository.tracked_changes |false |
| checks.source / syntax / synthetic_repeat |PASS / PASS / PASS |
| source_files_sha256 |7/7 pinned source dosyası eşleşti |
| synthetic_artifact.file_count |2 — yalnız generated fixture |
| real_data_accessed / drive_accessed / training_ready |false / false / false |

Yedi dosya: ingestion.py, ingest_dataset.py, check_data_git.py,
check_dataset_registry.py, dataset_rights.py, registry_validation.py,
ingestion_smoke_check.py (hepsi scripts/ altında). Tam source SHA'daki GitHub
base64 dosya byte'ları yeniden SHA256 ile karşılaştırıldı; GitHub blob SHA'ları
local Git object ID'leriyle ve raw local git-show byte'larıyla da eşleşti. Windows
working-copy CRLF yerine Git blob byte'ları kullanıldı. İlk toplu connector veri
aktarımı Windows komut uzunluk sınırına takılıp hiç başlamadı; kısa read-only
GitHub CLI sorgularıyla tüm byte kontrolleri tamamlandı. Kanıt içeriği değiştirilmedi.

Synthetic archive SHA256 ve manifest SHA256 raporda korunur; bunlar aynı gerçek
Colab koşusunun çıktılarıdır. Byte hash'leri ortam/line-ending farkları olan local
çalışma kopyasıyla veya yeni üretilmiş fixture ile ikame edilmedi. Bu bir medya
kalitesi, model doğruluğu veya gerçek dataset audit sonucu değildir.

## Implemented outputs / changed files / documentation

- Safe report evidence JSON: orijinal doğrulanmış byte'lar, payload/thumbnail değil.
- CURRENT-STATE/ROADMAP/M01: sentetik ve actual CPU-Colab teknik alt kapsam COMPLETE;
  tam WP02 PARTIAL, PR57 DRAFT, gerçek hak/etik PENDING, Drive/real ingestion NOT RUN.
- Colab kullanıcı rehberi/ingestion planı/ortam uyumluluğu: artık actual koşu PASS;
  tekrar çalıştırma mevcut kabul için zorunlu değil. Local3.13 unavailable kaydı ayrı.
- Risk/limitations/ADR009: yalnız bu pinned stdlib CPU alt kapsamının evidence gate'i
  tamamlandı. Future quota/compatibility, model stack, human authorization ve filesystem
  concurrency riskleri kapanmadı. Yeni runtime/architecture/dependency kararı yok.
- [WP03 synthetic technical plan](../datasets/M1-WP03-SYNTHETIC-TECHNICAL-PLAN.md):
  canonical annotation contract, exact dedup/conflicts, grouped deterministic split ve
  negatif/completeness test hedefleri; PROPOSED/NOT STARTED. Kod veya fixture eklenmedi.
- README/index/CHANGELOG/test strategy gerçek durumla uyumlu. M0 ve önceki WP02
  raporları tarihsel olarak korundu; notebook kaynağı/çıktıları değiştirilmedi.

## Commands and test results

Gerçek JSON mevcut validate_report fonksiyonuyla PASS;7 GitHub source SHA256 ve
local raw blob karşılaştırması exit0. Input file1388 byte/original SHA256 kaydı yukarıda.
Aynı belge değişikliği için mevcut tüm backend/extension/static/docs/notebook/history
kontrolleri çalıştırılır; gerçek son sonuçlar bu teslimde/PR checks'te kaydedilir.
Yeni runtime kodu/dependency/test iskeleti eklenmedi; evidence verification ad hoc
kontrolü mevcut validator ve GitHub source byte'larını kullanır, gerçek dosya olmadan
başarı saymaz. Final CI yeni commit'e ait olmalı, eski run yeni head'in yerine geçmez.

Final yerel doğrulamalar (source code değişmedi, mevcut suite korundu):

| Gerçek komut / kontrol | Exit | Sonuç |
|---|---|---|
| `python -` — mevcut validate_report + exact source GitHub/local blob byte karşılaştırması |0|Gerçek1388 byte JSON;7/7 hash PASS |
| `uv sync --locked --group dev` |0|28 resolved/27 checked; lock/dependency değişmedi |
| `ruff check .`, `ruff format --check .` |0 each|PASS |
| `python -m pyright` |0|0 errors/warnings |
| `python -m pytest -q` |0|176 PASS, skip yok |
| `python scripts/smoke_health.py` |0|Gerçek loopback/process cleanup PASS |
| `python scripts/check_docs.py` |0|90 local Markdown/0 errors; private local methodology clean CI'da yok |
| `python scripts/check_notebooks.py` |0|2 approved source notebooks/0 errors |
| `python scripts/check_dataset_registry.py --base-ref 9af1cf371b9d404e3dd08e93588e8d09deb5066e` |0|Trusted history PASS;17 aday |
| `python scripts/check_data_git.py` |0|0 prohibited indexed paths |
| `npm ci` |0|159 installed/160 audited,0 vulnerabilities |
| Extension lint/format:check/typecheck/test/build/verify:build |0 each|2 tests PASS; manifest/version/permission/assets PASS |

Son doc/privacy/staged evidence byte kontrolleri ve exact latest-head CI PR/teslimde
ayrıca doğrulanır. Eski raporlar veya önceki CI yeni head'in başarısı sayılmaz.

## Acceptance criteria

| Kriter | Durum / kanıt |
|---|---|
| Gerçek input dosyası mevcut ve mevcut validator PASS |PASS; orijinal safe JSON |
| Source revision/cleanliness/Python/checks doğru |PASS; yukarıdaki gerçek alanlar |
| Yedi hash pinned GitHub source + local Git blob ile eş |PASS;7/7 |
| Safe evidence arşivlendi, orijinal baytlar korundu |PASS;1388 byte/SHA256 |
| Sentetik/CPU-Colab teknik hazırlık alt kapsamı |COMPLETE; user actual run + manager evidence doğrulaması |
| Gerçek veri hakları/etik/danışman |PENDING; hiçbir grant oluşturulmadı |
| Gerçek Drive/OAuth/upload/ingestion |NOT RUN; yetki/kanıt yok |
| WP03 synthetic plan |PASS plan; implementation NOT STARTED |
| Full WP02 / bağımsız bu teslim kabulü / merge |PARTIAL / PENDING / NOT RUN |

## Data/model/benchmark versions and artifact paths

Evidence report schema1, source core45d8bb5; real registry schema2,17 aday/37
source observation/0 grants değişmez. Evidence JSON dosyası yukarıda; gerçek dataset,
annotation payload, model/weight veya benchmark indirilmedi/üretilmedi. Runtime3.14.2
ve locks korunur; Colab gözlemi3.13.18 bu tek CPU koşusunun kanıtıdır, bütün ML stack
veya başka Python sürümü kabulü değildir.

## Security, privacy, licensing / blockers / user actions

Kişisel Downloads yolu, Drive ID, hostname/credential veya kullanıcı özel metodolojisi
public belgeye taşınmadı. Input dosyası değiştirilmedi; private methodology hash'i,
M0/önceki raporlar, registry/license araştırması ve NOT SENT provider taslakları korunur.
M2 backend çalışma alanına ve detached898d dosyalarına yazılmadı. Gerçek veri/model
indirme, Drive mount, sağlayıcı mesajı, eğitim veya ücretli işlem yapılmadı.

WP02 tümü PARTIAL; actual safe evidence teknik alt kapsamı bitirir, gerçek kaynak
haklarını sağlamaz. User/manager bu teslimi review eder; tekrar Colab koşusu gerekmiyor.
Gerçek hak/etik/Drive için ayrı karar ve yetkili prompt beklenir. PR57 merge edilmez.
- Recommended next package (başlatılmadı): WP03 synthetic plan review ve ayrı açık
  implementasyon promptu; gerçek canonical/dedup/split/annotation işi bugün başlamadı.
