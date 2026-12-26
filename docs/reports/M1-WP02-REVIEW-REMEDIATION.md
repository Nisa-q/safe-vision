# Work package report — M1-WP02 targeted remediation

- Status: **PARTIAL**. Teknik review düzeltmeleri ve CPU notebook hazırlığı uygulanmış;
  bağımsız manager kabulü, gerçek hak/etik/Drive/Colab kanıtı PENDING/NOT RUN.
- Scope / requirements: aynı issue5 / Draft PR57, REQ-02/14/15/17. Başlangıç
  head6c5af8e5eadcfb692dc7e37b27730bcea5ca6b0a remote ile doğrulandı; main base9af1cf3.
- Branch / commit / PR / CI: `codex/m1-wp02-safe-ingestion`, [PR57](https://github.com/Nisa-q/safe-vision/pull/57),
  OPEN/DRAFT/unmerged. Core source45d8bb5fc122656cf5d8a6362baba501c469fa96;
  [core CI51772060501](https://github.com/Nisa-q/safe-vision/actions/runs/51772060501)5/5 SUCCESS.
  Notebook/docs final head ve exact-head fresh CI PR açıklaması/son teslimde doğrulanır.

## Manager bulguları ve düzeltmeler

| Bulgu | Neden | Düzeltme / kanıt |
|---|---|---|
| Python3.13 syntax FAIL | Runtime Ruff target3.14, offline iki script'in tuple exception parantezlerini kaldırıyordu | Yedi paylaşılan offline script/import için per-file py313; root requires-python/.python-version/backend runtime3.14 aynen. Grammar regression + gerçek3.13 interpreter CI |
| Manifest type check'ten önce okunuyor | read_bytes, tüm tree metadata denetiminden önce; is_file/rglob özel dosyayı liste dışı bırakabiliyordu | No-follow/lstat bütün tree inventory ve expected file list kontrolü ÖNCE; manifest/hash reads SONRA. Her özel type/link/junction reddedilir |
| Colab hazırlığı eksik | Tekil CLI local3.14 başarısı Colab/3.13 kanıtı değildi | CPU-only source notebook, pinned core SHA, shared stdlib smoke/report helper, explicit notebook allowlist ve manuel rehber |

`_verify_existing` manifest/root/payload extra FIFO dahil hiçbir dosyayı okumadan
tüm türleri kontrol eder. Manifest symlink/junction için read trap; POSIX CI'da3
konumda gerçek `mkfifo`, Windows'ta typed FIFO metadata fixture vardır. Windows
FIFO/gerçek junction creation kanıtı olarak sunulmaz. Geçerli tekrar, manifest/dosya
bozulması, foreign-file/no overwrite ve temp cleanup testleri korunmuştur.
Private single-writer sınırı sürer: hostile concurrent mutation/crash-proof sandbox iddiası yok.

## Gerçek Python3.13 kanıtı ve ortam ayrımı

Yerel `uv python find3.13 --no-python-downloads` interpreter bulamadı: **local3.13
NOT RUN**. İlk sandbox araması uv cache yazma hatası verdi; repo içi cache ile
standart read-only arama tekrarlandı, interpreter yok. Windows politikası değişmedi,
alternatif interpreter'ı çalıştırmak için güvenlik aşılmadı.

Mevcut required docs job'ının sonunda pinned setup-python Action3.13 seçer:

```text
python scripts/ingestion_smoke_check.py --environment ci --require-python-313 --json ingestion-runs/ci-smoke.json
python scripts/check_data_git.py
```

Core CI gerçek logu: `Successfully set up CPython (3.13.18)`;
`Offline ingestion smoke PASS | Python 3.13.18`; payload guard0. Script yedi dosyayı
gerçek interpreter ile compile eder,313 grammar kontrolünü de yapar ve aynı sentetik
staging'i iki kere çalıştırır. Bu AST-only veya fake interpreter kanıtı değildir.
Backend Ubuntu/Windows3.14 ve extension işleri de SUCCESS; required ci-gate korunur.
Hiçbir yeni job/dependency/secret/GPU/Drive eklenmedi. Actual Colab run ise **NOT RUN**;
CI3.13 başarısı Colab veya Drive erişim kanıtı değildir.

## Implemented outputs / changed files

- `scripts/ingestion.py`: metadata-first existing-stage inventory, tüm special/link
  types fail-closed; Python3.13 tuple exceptions. `check_data_git.py` aynı syntax düzeltmesi.
- `pyproject.toml`: yalnız offline dosyalar için formatter hedefi; runtime14 ve dependency/lock değişmez.
- `scripts/ingestion_smoke_check.py`: M0 yaklaşımıyla shared logic + allowlisted JSON.
  Actual Python, Git commit/dirty state, source file hashes, fixed checks/artifact
  hashes/count; no raw paths/filenames/exception, real_data/Drive/training_ready=false.
- `ml/notebooks/01_synthetic_ingestion_smoke.ipynb`: thin CPU bootstrap, full source
  SHA fetch/check, safe report display/download. No Drive mount/package/model/data/GPU.
  M0 notebook değişmedi; source outputs/count/metadata gizlilik checker'ı iki dosyayla sınırlı.
- Testler: grammar/report/privacy/failure/type-before-read/FIFO/notebook regressions;
  eski testler korunur. CI docs job'a gerçek3.13 adımları eklendi; pins/permissions aynı.
- ADR009, CURRENT-STATE/ROADMAP, test/CI strategy, risks/limitations, CHANGELOG/index
  ve [kullanıcı rehberi](../datasets/M1-WP02-COLAB-SMOKE.md) güncel. Eski raporlar tarihsel.

## Commands and test results

Yerel mevcut3.14.2 ortamı, repo root; extension kendi klasöründe. Core aşamasında
Ruff check/format, Pyright0 errors, pytest **175 PASS/exit0**, real health smoke,
docs86/0 errors, notebook1/0 errors, registry/history ve index guard PASS.
Focused ingestion/readiness63 PASS; yeni notebook testleri19 PASS. Notebook eklendikten
sonraki tüm final kontroller aynı teslimde kaydedilir; core CI notebook head yerine geçmez.

| Final gerçek komut | Exit | Sonuç |
|---|---|---|
| `uv sync --locked --group dev` |0|28 resolved; root package refreshed, dependency/lock değişmedi |
| `ruff check .`, `ruff format --check .` |0 each|PASS |
| `python -m pyright` |0|0 errors/warnings |
| `python -m pytest -q` |0|**176 PASS**, skip yok; önceki161 kapsamı korunur |
| `python scripts/smoke_health.py` |0|Real loopback/process cleanup PASS |
| `python scripts/check_docs.py` |0|88 local Markdown/0 errors (private local methodology dahil) |
| `python scripts/check_notebooks.py` |0|2 explicitly approved source notebooks/0 errors |
| `python scripts/check_dataset_registry.py --base-ref 9af1cf371b9d404e3dd08e93588e8d09deb5066e` |0|Trusted history PASS;17 aday |
| `python scripts/check_data_git.py` |0|0 prohibited indexed paths |
| `python scripts/ingestion_smoke_check.py --environment local --json .tools/wp02-remediation-local.json` |0|Actual local3.14.2 source/syntax/synthetic repeat PASS |
| Aynı script `--require-python-313` (local3.14) |2 expected|3.13 kanıtı üretmeyi reddetti |
| CI aynı script `--environment ci --require-python-313 --json ingestion-runs/ci-smoke.json` |0|Actual CPython3.13.18 PASS; AST-only değil |
| `npm ci`, extension lint/format/type/test/build/verify |0 each|2 tests PASS, audit0 vulnerabilities |

Nihai belge düzenlemesinden sonra docs/privacy kontrolleri ve exact latest-head CI
tekrar doğrulanır; bu raporun kendi hash'ini içine gömmek yerine PR checks/son teslim kullanılır.

İlk static analysis bilinmeyen dict/mkfifo typing buldu; explicit typed dictionary
ve platform-capability lookup ile düzeltildi. Notebook import sırası Ruff E402 verdi,
import bootstrap başına taşındı; suppression/test gizleme yok. Local3.14 strict
`--require-python-313` komutu beklenen exit2 verdi, sahte3.13 raporu üretmedi.

## Acceptance criteria

| Kriter | Durum / kanıt |
|---|---|
| Runtime3.14 korunarak offline3.13 sözdizimi | PASS; per-file targets, full import graph, actual3.13.18 CI |
| Local gerçek3.13 syntax/smoke | NOT RUN; interpreter yok; CI gerçek interpreter kanıtı ayrı |
| Manifest ve tüm existing tree types, okumadan önce reddet | PASS; read traps + POSIX native FIFO/Windows metadata testleri |
| CPU-only pinned source notebook ve güvenli JSON | PASS hazırlık/validator; actual Colab NOT RUN |
|17 gerçek aday/izin/sağlayıcı taslakları korunmuş | PENDING/restricted;0 grants; değişiklik yok |
| Final exact latest-head CI | PR checks/son teslimde gerçek run/head ile doğrulanır |
| Hak/etik/danışman/gerçek Drive/ingestion ve bağımsız kabul | PENDING/NOT RUN; WP02 PARTIAL |

## Data/model/benchmark versions and artifact paths

Gerçek registry schema2,17 metadata aday/37 source observations ve0 actual grants
değişmedi. Source core SHA45d8bb5, synthetic report schema1. Local allowlisted JSON
`.tools/wp02-remediation-local.json`, Python3.14.2 ve gerçek source dirty/revision
alanlarıyla; actual3.13 CI logu yukarıdaki run'da. Notebook source outputs boş,
execution_count null. Yeni generated report/manifest/private fixture Git'e alınmaz.
No model/data/weights/benchmark; kalite veya performans sayısı üretilmedi.

## Decisions and deviations / security / limitations

[ADR009](../adr/ADR-009-OFFLINE-INGESTION.md) güncellendi; yeni mimari/bağımlılık yok.
Pinned SOURCE_COMMIT, notebook'un kendi docs head'inden önce test edilmiş core commit'tir;
future squash/revision availability sorunu olursa fetch başarısız ve fail-closed, floating
main fallback yok. Daha sonra repin ancak test edilmiş yeni source revision ile yapılır.

Gerçek usage approval oluşturulmadı; decision brief, önceki license araştırması ve
provider drafts korunur, mesaj/başvuru yok. Drive/model/dataset indirme veya ingestion,
WP03/training yok. M2 ayrı worktree/chat kapsamıdır, dosyalarına müdahale edilmedi.
Private methodology byte hash'i korunur/yayımlanmaz; M0 notebook/evidence ve önceki
raporlar değişmez. Git diff/privacy/remote eşleşme kontrolleri final teslimde kaydedilir.

## Kullanıcının yapacağı manuel işlemler

[Ayrı Colab rehberi](../datasets/M1-WP02-COLAB-SMOKE.md): CPU/None accelerator, doğru
notebook ve full source SHA, Run all, allowlisted JSON'da source/dirty/checks/exit0
kontrolü, yalnız JSON download. Gerçek Colab sonucu kullanıcı çalıştırıp kanıtı
iletmedikçe NOT RUN. Drive bağlamayın; gerçek veri veya provider mesajı gerekmez.
PR57 merge edilmedi; bağımsız manager review beklenir.
- Recommended next package (başlatılmadı): hedefli remediation'ın bağımsız review'ü
  ve kullanıcı CPU Colab synthetic kanıtı; gerçek ingestion/WP03/Drive yetkisi yok.
