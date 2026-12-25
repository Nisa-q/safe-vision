# Work package report — M1-WP01 review remediation

- Date: 2026-12-11.
- Status: **PARTIAL** — remediation implementation/decision preparation ready; actual rights/ethics/age/category approvals PENDING. No full acceptance or merge.
- Scope / requirements: same M1-WP01, REQ-01/02/15; reviewed head9fab1490ed07b454965afcbc07cca2f25ae32f5e, basec5482ff3eda340e0de26f33ec0c4c9e44a5e8e8d, previous CI48740475992.
- Branch / PR: `feat/m1-dataset-registry`, [PR49](https://github.com/Nisa-q/safe-vision/pull/49), refs issue4; remains OPEN/unmerged. Exact new head/fresh CI in PR checks and final delivery message.

## Review bulguları, kök neden ve düzeltme

| Bulgu | Kök neden | Uygulanan düzeltme / kanıt |
|---|---|---|
| P1 scope-specific rights | V1 tüm altı izni blanket olarak şart koşuyordu; opsiyonel raw redistribution research pilot ile karışıyordu | Schema2,8 scope/11 operation. Required unknown/prohibited/unsatisfied condition fail; optional raw redistribution prohibited iken limited pilot geçebilir. Synthetic positive/negative tests |
| P1 approval lifecycle tests | Committed-data test her reviewer=None varsayımını kalıcı kural yapmıştı | Scope/ethical-operation/status consistency ve WP01 lifecycle invariant; future legitimate fictitious grant passes; missing reviewer/evidence/purpose/condition, revoked/restricted ve readiness promotion fail |
| P2 history/CI | --previous yalnız ID/version/status bakıyor; normal CI current-only | Trusted PR-base/main-before SHA data comparison, reviewed bootstrap for initial absent registry, source associations+immutable entries, append-only decision/condition/revision prefixes, explicit base-linked revision notes; temporary Git tests |
| Evidence/access | Failed provider-page fetch ile payload availability anlamı karışabiliyordu | provider_page ve payload ayrıldı; UBI manager read/agent failed ayrı observations; hiçbir payload verified değil |
| Decision/attribution | Teknik weights kullanıcı tasarlamış gibi okunabiliyordu; pilot seçimleri final karar değildi | Geçici manager scoring proposal olarak düzeltildi;7–12/cigarette/physical violence/fear alternative PENDING brief |
| M0 docs visibility | GitHub actual CLOSED ile main’deki preparation docs aynı şey değil | CURRENT-STATE açıkça mainc5482ff preparation, actual closure reconciliation OPEN PR49’da der; M0 historical artifacts unchanged |

## Scope-specific sözleşme ve örnek

[Registry v2 contract](../../datasets/registry/README.md),
[ADR008](../adr/ADR-008-DATASET-METADATA-GATES.md).

- retrieval_inspection → retrieval+inspection.
- private_cloud_pilot → önceki iki işlem +cloud_storage/cloud_processing.
- academic_training_evaluation → private-cloud pilot +training/evaluation.
- metrics_publication ve media_publication farklı kapsam.
- derived_model_use ve derived_model_distribution farklı kapsam; dağıtım use izni de ister.
- raw_media_redistribution bağımsız, pilot kapsam dışı kalabilir.

Fictitious positive fixture: academic_research private_cloud_pilot; dört required
operation permitted, raw redistribution prohibited, kalanlar unknown; scoped ethical
review ve insan decision reviewer/date/evidence/limitations/conditions_reviewed mevcut.
Validator PASS fakat training/media/model/raw distribution yetkisi yok ve lifecycle
not_downloaded/not_run/canonical=false/frozen=false/training_ready=false kalır.
Bu gerçek dataset grant değildir. **17 adayın tamamında actual decisions=[]**.

Gerekli permission conditional ise applicable condition_checks kayıtları ve hepsinin
human reviewer/date/readable evidence ile satisfied olması şart. License özetini okumak
fulfilled sayılmaz. Unknown/prohibited required permission ilgili operation’ı engeller.
Scope dışındaki iznin olumlu olması otomatik grant de değildir. Purpose academic_research
ile sınırlı; commercial/different-purpose karar reddedilir. Ethical approval scope’u tüm
required operations’ı kapsamalıdır. Revoked/restricted karar eski grant’i supersede eder;
aktif grant union’ına katılmaz. Unresolved overlap açık supersession gerektirir.

legacy_permissions altı eski muğlak declaration’ı korur, izin vermez. İnceleme/cloud
processing ve publication/model split hakları uydurulmadı. Çalışma paketi ayrıca gerçek
retrieval/inspection/cloud/training için execution yetkisi vermez; burada yalnız metadata.

## Dosyalar ve mühendislik kararı

| Dosya | Sorumluluk |
|---|---|
| `scripts/dataset_rights.py` | Scope→required operations, human/ethical conditions, active/superseded/revoked karar kapıları |
| `scripts/registry_validation.py` | Küçük ortak field/type/date/safe diagnostic primitives; framework/dependency yok |
| `scripts/check_dataset_registry.py` | Schema2, metadata/access, base-relative sources/decisions/revisions, Git data-only CLI |
| `datasets/registry/candidates.json` |17 candidate,37 source observations (27 retained+10 follow-up), legacy declarations,0 actual grant |
| `tests/test_dataset_registry.py` |44 focused tests; independent fictitious Shapes metadata, temporary local Git, no media/network |
| `.github/workflows/ci.yml` | Aynı docs job, fetch-depth0/credentials disabled, event base SHA env→quoted argv; mevcut gate korunur |
| `docs/datasets/M1-WP01-DECISION-BRIEF.md` | Kısa Türkçe manager proposals/PENDING owner ayrımı |
| `docs/datasets/PROVIDER-INQUIRY-DRAFTS.md` | Beş unsent provider draft; kimlik/kurum iddiası veya mesaj/form submission yok |
| `docs/datasets/M1-WP01-RIGHTS-FOLLOWUP.md` | Yeni primary evidence, erişim/gap/izin ayrımı |

Sadece değişken ve test edilen hak sınırı ayrı modüle çıkarıldı; common validators
ayrıldı, monolith/runtime’a servis/DB/DI eklenmedi. Blanket gate aşırı kısıtlı; free-text
onay ise yeterince kontrollü değildi. Seçilen küçük scope table+explicit human records
kapsamı daraltır. Yeni dependency, license adoption, runtime/lock/manifest değişikliği yok.

## History: gerçekte ne korunuyor?

PR event base SHA trusted env’den gelir;40-hex doğrulanır. Git cat-file/ls-tree/show
argv ile veri okur; base kodu çalıştırılmaz, network yok. Eksik commit fail olur.
Current mainc5482ff registry içermediğinden yalnız bu bootstrap durumda incelenen
9fab1490ed07b454965afcbc07cca2f25ae32f5e ve canonical JSON SHA256
cc049f61fb372018fa7da2bc55b75e1ddcb057146c7f6fee927689f7242cbcf0 kullanılır.
Bilinmeyen v1 snapshot reddedilir; real grants içermeyen eski seed migration’ı açıktır.

Existing IDs/version/source associations, immutable source entries; v2 decision,
condition ve revision prefix’leri korunur. Yeni observation supersedes ile appended;
assessment changes exact prior canonical digest+reviewer/date/reason/evidence note ister.
Geçmiş current ethics/permission değerleri Git base’te saklı; tüm snapshot JSON’ları
repo içinde tekrar kopyalanmadı. Manual workflow dispatch current SHA snapshot check’tir.

Sınır: trusted base/seed karşılaştırması, her unmerged intermediate PR head’in otomatik
snapshot denetimi değil. İnsan identity/legal authenticity, omitted facts, registry/workflow
kodunun değiştirilmesi ve rewritten repository hâlâ review gerektirir. Tam/tamper-proof
provenance ledger iddiası yok. No framework added; future deliberate contract extensions
WP02/03’te own rights/audit tests ister. PR49/M1 acceptance verilmedi.

## Odaklı primary-source araştırması

[Follow-up](../datasets/M1-WP01-RIGHTS-FOLLOWUP.md) source link/date/method ayrıntısı.
CigDet/Beer/UBI/VID/LIRIS dışına yeni candidate araştırması genişletilmedi.

- CigDet: [v1](https://data.mendeley.com/datasets/6hyrr8typ7/1) ve ilişkili same-author [Smoker source](https://data.mendeley.com/datasets/j45dj8bgfc/1)/[2022 paper](https://www.mdpi.com/1424-8220/22/3/892). Classification negatives, CigDet bbox coverage/consent/parent-asset eşleşmesini kanıtlamaz.
- Beer: [README](https://raw.githubusercontent.com/devfoo-one/BeerBB-1K/master/README.md) all-positive fotoğraflar/JSON/SA declaration; per-image authorship/consent, negatives/session groups ve model rights açık.
- UBI: [official page](https://socia-lab.di.ubi.pt/EventDetection/) manager tarafından okunmuş; agent direct fetch başarısız. Manager metadata doğru şekilde korundu; payload hiç denenmedi, license/consent unknown.
- VID: [paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC11951989/) consent/ethics/face-blur ve originals/pose derivatives; repository JS/robot-check nedeniyle terms unverified, bypass yok. Pose derivative removal mask ground truth değildir.
- LIRIS: [collection](https://liris-accede.ec-lyon.fr/database.php) ve [EULA](https://liris-accede.ec-lyon.fr/files/EULA.pdf) collection/annotation versus individual-film koşulları ayrıldı. Unsigned institutional access/academic/publication conditions PENDING. Cloud/model rights ayrıca sorulmalı; imza/gönderim yok.

Tüm yeniden doğrulamalar2026-12-11. Source observation sayısı37,37 bağımsız primary
publication iddiası değil. No payload/media/annotation/sample/archive/weight retrieval
or viewing. Conditions, inquiry drafts ve source citations gerçek izin yerine geçmez.

## Kararlar ve kalan blockers

[Karar özeti](../datasets/M1-WP01-DECISION-BRIEF.md):7–12 araştırma aralığı, cigarette
object pilot, physical-violence scene ve fear localization alternative **manager proposals**.
No child participants/psychological efficacy claims önerilir; sensitive/age-ambiguous
intimate veri yok. Final category M1-WP04’te permitted audit sonrası. Hepsi insan
kararı/uygun izin bekler; bu paket final age/category veya scope execution onayı vermez.

User research direction yetkilendirebilir; hak sahibi media/annotation/cloud/model
koşullarını, kurum/advisor ethical/institutional authority’yi ayrı değerlendirir.
İzin koşulları unknown/PENDING ise karşılık gelen operation durur. Scoring weights
provisional manager proposal applied under work-package authorization, kullanıcı
kişisel tasarımı iddiası değil. Technical scores/null total modeli hak yerine geçmez.

## Komutlar ve testler

| Kontrol | Gerçek sonuç |
|---|---|
| `uv sync --locked --group dev` | Exit0; existing lock, no new dependency |
| `ruff check .`, `ruff format --check .`, `pyright` | Each exit0;0 type errors |
| `python -m pytest tests/test_dataset_registry.py -q` | Exit0,44 focused passed |
| `python -m pytest -q` | Exit0,98 passed |
| `python scripts/smoke_health.py` | Exit0, actual loopback health/cleanup PASS |
| `python scripts/check_dataset_registry.py --base-ref c5482ff3eda340e0de26f33ec0c4c9e44a5e8e8d` | Exit0; reviewed bootstrap selected; scoped/current/history validation PASS;0 actual grants |
| `python scripts/check_docs.py` | Exit0,82 local Markdown incl preserved untracked methodology |
| `python scripts/check_notebooks.py` | Exit0,1 source notebook |
| Extension `npm ci`, lint/format:check/typecheck/test/build/verify:build | Each exit0;2 tests pass, manifest/permissions/assets verified; npm audit0 vulnerabilities |
| diff/privacy/hash review | Exit0,0 credential/private-path/Drive-ID pattern findings; user hash/M0 reports/Colab/locks unchanged;0 actual grants |

İlk strict-type set-union uyarıları açık type ile düzeltildi. Bir history testinde
silme case’i önce status-transition gate’e takıldı; fixture allowed transition ile
asıl deletion gate’i çalıştıracak şekilde düzeltildi, test gevşetilmedi. Son lint/type/
focused/full kontroller başarılı. Existing CI yeni exact head’te ayrıca doğrulanır;
run/head/job kanıtı PR49 ve son teslim mesajında. Branch rules/gate zayıflatılmadı.

## Kabul, dokümanlar ve korunan sınırlar

| Kriter | Sonuç |
|---|---|
| P1 scope-specific required/optional gates | PASS implementation/tests |
| P1 durable legitimate approval/revocation fixtures, no WP01 readiness | PASS |
| P2 actual trusted-base history enforcement / limitations | PASS bounded implementation/tests; fresh CI at delivery |
| Focused research/inquiry drafts/decision brief | PASS metadata/preparation; none sent/approved |
| Human age/category/rights/ethics decisions | **PENDING**; package PARTIAL |
| Payload access/sample/technical audit/actual operation | NOT RUN; scope dışı |
| Merge/full acceptance/issue4 closure | NOT RUN/not authorized |

Registry README/ADR008, audit/data strategy/test/CI/current-state/risks/limits/index ve
CHANGELOG güncellendi. İlk M1 raporu tarihsel banner ile korundu; M0 historical reports,
Colab evidence/source notebook, runtime3.14, locks ve private universal methodology
unchanged. Source-code license/institution rights ve optional manual Chrome NOT RUN
aynen açık. Actual M0 closure doğrulandı; main preparation dokümanı reconciliation’ı
OPEN PR49’da, henüz main’e merge edilmedi. Data/model/benchmark artifacts N/A;
registry metadata schema2 only. User-approved remote-only future ingestion direction
korundu; kişisel PC’ye büyük arşiv indirme, Drive auth/mount/purchase/training yok.

## Kullanıcının Yapması Gereken Manuel İşlemler

Şu an terminal/Colab/Drive işlemi, indirme, satın alma, EULA imzası veya form gönderimi
gerekmiyor. Karar özetini advisor ile değerlendirin; scope seçimi, üçüncü taraf hak
izni ve kurum etik/onay yetkisini birbirinden ayırın. Inquiry taslakları **gönderilmedi**;
geçerli yetki/kurum/amaç kontrolü ve ayrıca açık gönderim talimatı olmadan gönderilmez.
Unknown kararlar PENDING kalabilir; otomatik kabul yok.

Recommended next package (başlatılmadı): aynı WP01 remediation independent review +
user/advisor decision preparation. M1-WP02/M2, model training, data transfer/Drive,
PR49 merge/issue4 closure, tag/release başlatılmadı.

## Fresh implementation CI kanıtı

Remediation commit `0d6fa0ba5039075665f52b42e23ba0cd8454434e`,
[CI48747609602](https://github.com/Nisa-q/safe-vision/actions/runs/48747609602)
beş iş SUCCESS: backend Ubuntu/Windows, extension, docs, ci-gate. Yeni Compare registry
with trusted base adımı SUCCESS; gerçek log `Base-relative history PASS; snapshot
9fab1490ed07b454965afcbc07cca2f25ae32f5e` gösterdi. Clean CI link checker81 Markdown,
local82 farkı korunmuş untracked methodology dosyasıdır; CI onu almaz.
Bu implementation commit’i24 dosya değiştirdi; yeni final belge-only head ayrıca
PR49 checks/son raporda doğrulanır, eski success güncel head varsayılmaz.
