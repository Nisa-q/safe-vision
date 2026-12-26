# Dokümantasyon indeksi

3 Aralık 2026 tasarım baseline'ı. Numaralı ana belgeler tekil referans noktalarıdır. Önceki konuşmada önerilen konu bazlı klasör alternatifiyle çakışmaması için ana belgeleri numaralı, kanıt ve şablonları alt klasörlerde tutuyoruz. Gereksiz çift kopya ve boş iskelet yok.

| Belge | Tek sorumluluk |
|---|---|
| [00 Project Overview](00-PROJECT-OVERVIEW.md) | Amaç, kapsam ve karar sınıfları |
| [01 Requirements](01-REQUIREMENTS.md) | REQ kimliği ve kabul izi |
| [02 Architecture](02-ARCHITECTURE.md) | Bileşenler, bağımlılıklar, repo hedefi |
| [03 Module Contracts](03-MODULE-CONTRACTS.md) | Veri sözleşmesi, protokol, state machine |
| [04 Development Guide](04-DEVELOPMENT-GUIDE.md) | Ortam ve geliştirme işleyişi |
| [05 Data Strategy](05-DATA-STRATEGY.md) | Drive, veri pipeline, registry |
| [06 Model Strategy](06-MODEL-STRATEGY.md) | Model adayları, kabul ve seçim |
| [07 Training Pipeline](07-TRAINING-PIPELINE.md) | Colab, fine-tune, checkpoint, config |
| [08 Roadmap](08-ROADMAP.md) | Milestone sırası, bağımlılık, tarih |
| [09 Test Strategy](09-TEST-STRATEGY.md) | Test katmanları ve DoD |
| [10 CI/CD](10-CI-CD.md) | Workflows, ruleset, güvenlik |
| [11 Security Privacy](11-SECURITY-PRIVACY.md) | Tehdit, veri güvenliği, fail-closed |
| [12 Benchmark Protocol](12-BENCHMARK-PROTOCOL.md) | Ölçüm metodolojisi |
| [13 Release Process](13-RELEASE-PROCESS.md) | Paket, uyumluluk, geri dönüş |
| [14 Research Methodology](14-RESEARCH-METHODOLOGY.md) | TÜBİTAK izlenebilirliği, deney tasarımı |
| [Current State](CURRENT-STATE.md) | Gerçek ilerleme, sıradaki paket |
| [Risk Register](RISK-REGISTER.md) | Açık riskler ve azaltma |
| [Known Limitations](KNOWN-LIMITATIONS.md) | Kanıtlanmamış/sınırlı yetenekler |
| [ADR](adr/README.md) | Tarihli kararlar, alternatifler, supersede |
| [Research](research/README.md) | Literatür, taksonomi, kaynakça |
| [Datasets](datasets/README.md) | Adaylar ve audit/card şablonu |
| [Models](models/README.md) | Aday/approval kanıtları ve card |
| [Milestones](milestones/README.md) | Uygulanabilir iş paketleri ve kapanış |
| [Experiments](experiments/README.md) | Deney matrisi ve sonuç şablonu |
| [Benchmarks](benchmarks/README.md) | Ölçüm raporu ve kanıt |

## Living documentation

Bir bilgi tek yerde normatif tutulur: gereksinim burada, görev roadmap'te, gerçek durum CURRENT-STATE'te, gerekçe ADR'de, sonuç deney raporunda. Link ile referans ver. Önemli PR'da etkilenen belgeler aynı PR'da güncellenir; basit typo düzeltmesi için bütün belgeleri değiştirme. Milestone kapanışında ROADMAP + CURRENT-STATE + gerekiyorsa CHANGELOG + kapanış raporu + ilgili kanıt; plan değişirse risk/ADR. Tarih ISO 8601. Statüler `PLANNED`, `IN_PROGRESS`, `PARTIAL`, `BLOCKED`, `COMPLETE`; kararlar `ACCEPTED`, `PROPOSED`, `SUPERSEDED` (kabul edilmiş plan, uygulanmış kod demek değildir). Kamuya açık dokümanlarda hassas veri, kişisel bilgiler ve yayımlanmamış başvuru metni yok.

[Başlangıç uygulama raporu](reports/M0-WP01-WP02.md) — M0-WP01/02 gerçek kanıtı. [GitHub iş paketi eşlemesi](ISSUE-MAP.md).

[Foundation review remediation](reports/M0-WP02-REVIEW-REMEDIATION.md) — ilk uygulama raporundan sonraki düzeltme ve kabul durumu.

[Environment compatibility evidence](ENVIRONMENT-COMPATIBILITY.md), [M0-WP03 raporu](reports/M0-WP03.md), [M0 closure adayı](reports/M0-CLOSURE-CANDIDATE.md), [araştırma kuyruğu ve M1/M2 girişleri](research/VERIFICATION-QUEUE.md).

## M1-WP01 outputs

[Registry contract](../datasets/registry/README.md), [audit/rights/shortlist](datasets/M1-WP01-AUDIT.md),
[report](reports/M1-WP01.md), [governance map](DEVELOPMENT-GOVERNANCE.md),
[formal M0 closure](reports/M0-CLOSURE.md), [ADR008](adr/ADR-008-DATASET-METADATA-GATES.md).


M1-WP01 review: [decision brief](datasets/M1-WP01-DECISION-BRIEF.md),
[focused rights follow-up](datasets/M1-WP01-RIGHTS-FOLLOWUP.md),
[unsent inquiries](datasets/PROVIDER-INQUIRY-DRAFTS.md),
[remediation evidence](reports/M1-WP01-REVIEW-REMEDIATION.md).

[Limited final review remediation](reports/M1-WP01-FINAL-REVIEW-REMEDIATION.md)
records pending-date and squash-safe bootstrap regressions; prior reports remain historical.

[WP02 offline ingestion delivery](reports/M1-WP02.md),
[controlled plan / user manual steps](datasets/M1-WP02-INGESTION-PLAN.md),
[ADR009 / DVC deferred](adr/ADR-009-OFFLINE-INGESTION.md).

[WP02 targeted remediation](reports/M1-WP02-REVIEW-REMEDIATION.md),
[CPU-only Colab smoke user steps](datasets/M1-WP02-COLAB-SMOKE.md).


[WP02 real CPU-Colab evidence acceptance](reports/M1-WP02-COLAB-EVIDENCE-ACCEPTANCE.md), [safe JSON](reports/evidence/M1-WP02-COLAB-SYNTHETIC.json), [WP03 synthetic technical plan — NOT STARTED](datasets/M1-WP03-SYNTHETIC-TECHNICAL-PLAN.md).

[WP03 delivery](reports/M1-WP03.md), [ADR010](adr/ADR-010-SYNTHETIC-CANONICAL-DATA.md),
[user directions/rights](datasets/M1-WP03-RIGHTS-AND-RESEARCH-DECISIONS.md),
[private Drive plan](datasets/PRIVATE-DRIVE-ORGANIZATION-PLAN.md).

[CigDet pilot](reports/M1-CIGDET-INSPECTION-PILOT.md), [Colab user steps](datasets/CIGDET-COLAB-INSPECTION.md), [manager policy proposal](datasets/CIGDET-INSPECTION-POLICY-PROPOSAL.md).
