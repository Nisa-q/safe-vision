# 05 — Veri mühendisliği ve Drive stratejisi

## Ön koşullar

Hiçbir dataset henüz indirilmiş, denetlenmiş veya onaylanmış değildir. [Aday kataloğu](datasets/CANDIDATE-CATALOG.md) araştırma kuyruğu; kullanıcı sigara ve fiziksel şiddet/kavga araştırma yönünü seçti, nihai dataset/taxonomy ve danışman/hak/etik kapıları açık. Önce zarar/yaş/bağlam [taksonomisi](research/CONTENT-TAXONOMY.md), sonra teknik işleme ve veri uygunluğu. Etik/lisans hard gate; erişim başarısı tek başına izin değildir. Hassas, yaşı belirsiz, izinsiz görüntüler, çocukların cinsel istismarına ilişkin hiçbir veri kullanılmaz, indirilmez, paylaşılmaz. Etik açıdan uygun ve doğrulanmış yetişkin kaynağı bile danışman ve saklama/işleme izni olmadan hassas veri hattına girmez. Tercih izinli canlandırma ve nötr/sentetik fixture. Kısıtlı veri için başvuru gerekiyorsa kullanıcı/danışman onayı; korumaları aşma yok.

## Storage ve versioning

```text
Google Drive (private)/SafeVision/
  00-datasets/{quarantine,raw,canonical,processed,splits,reports}/
  01-pretrained/{detection,segmentation,scene-analysis,inpainting}/
  02-training-runs/{detection,segmentation,scene-analysis}/
  03-models/{candidates,approved,exported,archived}/
  04-benchmarks/ 05-evaluation/ 06-academic-results/ 07-backups/
```

`raw/<source>/<version>` immutable; quarantine yalnız saklama izni olan, teknik kontrol bekleyen dosya. `canonical/<dataset-id>/<version>` normalized labels; `processed` türevler, augmentasyon offline ise train-only; `splits` kaynak grup manifesti; each archive SHA-256 and extracted manifest. Drive paylaşımı private; link/id/auth Git'te yok. İzinli veri yalnız gereken subset; arşivleme koşullarına uy. Local data root config/env, Git ignore. Colab `/content/` ephemeral scratch; Drive kapasitesi Colab disk kapasitesi değildir. Local disk alanı, arşiv boyutu + çıkarılmış boyut + checkpoint budget ölç. Checksum ön/son; scratch cleanup only owned dirs. Ham veri public CI'a erişmez.

GitHub: schema, registry summary, sanitized metadata, code, config, aggregated metrics; private Drive: permitted raw/media, processed versions, weights, checkpoint, detailed run. Manifest + SHA-256 ilk yaklaşım; DVC + Google Drive pilot only if permissions, API auth/quota and reproducibility good. DVC remote private, `.dvc/config.local` ignored, no client secret; no CI credentials for forks. Use one source of truth for versioning; if pilot fails continue manifest. Git LFS not default for datasets. DVC not necessary to start.

## Dataset lifecycle

REGISTERED → RIGHTS_APPROVED → DOWNLOADED → VALIDATED → CANONICAL → FROZEN → TRAINING_READY. RESTRICTED / REJECTED / BLOCKED when necessary. Separate published and verified counts; no verified boolean without evidence. Approval includes training, derivatives, cloud storage, distribution, attribution, human review rules, source ownership (not only repo code license). For video rights assess actual media vs annotations. Source inaccessible or IDs only: benchmark/annotation-only, not training-ready. Record retrieval date and exact version, media hashes, archive bytes, errors. No automated download before rights gate. A source is not TRAINING_READY until split and annotation sanity validated.

## Mevcut metadata registry — M1-WP01

[JSON registry](../datasets/registry/candidates.json), [şema/komutlar](../datasets/registry/README.md)
ve [kaynaklı audit](datasets/M1-WP01-AUDIT.md) uygulanmıştır. Önceki YAML örneği yerine
stdlib JSON kontratı kullanılır. Registration, rights/ethics, access ve technical
lifecycle ayrıdır. Tüm gerçek kayıtlar metadata-only; verified/unique/sizes null,
no download/validation/canonical/freeze/training-ready. Gelecek full lifecycle
uygulaması M1-WP02/03’e aittir; mevcut validator o statülere geçişi reddeder.

Schema with enum/status invariants, null for unknown; private paths kept outside public manifest. Per sample metadata canonical ID, source group, license ref, path (relative, no PII), SHA256, class IDs, label ref, dimensions/duration/fps, split, transform provenance. Video source/group ID anonymized when necessary. Build manifest hash stable ordering + normalized serialization. Raw archive never mutated.

## Tooling sequence

Proposed CLI `safevision dataset register/audit/download/verify/deduplicate/convert/split/build/report`. Implement only necessary tools each WP; Python scripts acceptable before unified CLI. Download resumable only if provider permits, timeouts, hash/size, safe archive extraction (path traversal/symlinks/zip bombs), no executable input. Audit script checks decode, dimensions, invalid coords/unknown labels, mismatch, corrupt/missing files, counts, negatives, duration, fps, frame/time mapping. Exact hash + perceptual hash for duplicates, near duplicates manually inspect; same video or source grouping, duplicates across datasets, augmented copies. Log counts and quarantined/excluded reasons; no sample thumbnails in public reports. Representative manual audit e.g. 50–100 samples per candidate stratified by class/source/negative, budget and permission dependent; report denominator and sampling method. Label box/mask coverage and false positives; distinguish cigarette from person-smoking label. CVAT or other permission-compatible manual tool when needed; second reviewer subset if available. No label inference from filename alone.

## Canonical format & splits

COCO JSON for detection (xywh in source pixels) and segmentation polygon/RLE; internal runtime xyxy converted with test. Classification JSONL/Parquet; scene JSONL with source_id, clip_id, category, start/end ms, annotation granularity (clip vs interval vs frame), completeness, fps/timebase. Mask quality reviewed. Conversion to YOLO or framework format happens in repeatable adapter, class order versioned. Resize/letterbox/normalize deterministic eval, train-only augmentations (flip/color/crop/scale if semantically safe; mask/bbox transformed with image); do not apply before split. Video coherent augmentations within clip; avoid independent random frame transforms that destroy temporal signal.

Split by video/source group, not frame; de-duplicate before split, cross-dataset leakage checks. 70/15/15 initial candidate with grouped stratification; if small dataset or official split adjust with ADR. Preserve official benchmark split when required, no reusing test in tuning. Assign group once with deterministic seed/hash and freeze; class balance/negative diversity report. Negative cases: pens, straws, normal drinks, kitchen knives, toy objects, sports/dance/play, medical/educational contexts. External real online videos held out separately; no download/retention if rights unclear. Test set read-only after freeze, tuning via train/validation only. If failure after test analysis, create separate new test protocol, not tune and report same test as unbiased.

## Selection scoring

Gate: verified rights + ethics + actual access (for training). 2026-12-11 yetkili pakette uygulanan geçici proje yöneticisi ağırlık önerisi önceki planı supersede eder: annotation quality30%, project/domain suitability30%, diversity20%, quantity10%, access/storage practicality10%. [0–5 anchors](datasets/M1-WP01-AUDIT.md), unknown=null; eksik skor varsa toplam/rank yok. Hak/etik ayrı hard gate, numerical cutoff onay değildir. Scores backed by audit. Object and scene data judged by different label needs (bounding box/mask vs temporal interval). Initially small feasibility subset (100–300 object images, small video clips) then scale if useful; tentative 1k–3k positives, 500–1k negatives, 200–500 masks not guarantees or strict requirements. No downloads of all candidates. At least one feasible object and one scene candidate target; record why alternatives rejected or restricted. Human rights/ethics approval precedes training.

## Onaylı ingestion yönü — M1-WP02 ön hazırlığı

Büyük dataset arşivleri kişisel bilgisayara indirilmez. Resmî izinli kaynak → remote
CPU/cloud temporary workspace → verified staging → private Drive SafeVision/.
Archive/extracted/subset budget ve cloud rights bilinmeden transfer yok; Drive quota,
Colab scratch disk, RAM ve VRAM ayrı kaynaklardır. AI Pro/storage kararı WP02’de
kullanıcıyla; bugün mount/auth/purchase/transfer/DVC pilot uygulanmadı.


## Scope-specific rights — review correction

[V2 registry contract](../datasets/registry/README.md) replaces blanket all-six approval.
Limited retrieval/inspection/private-cloud, training/evaluation, metrics vs media,
derived-model use/distribution and raw redistribution are separate. Optional raw
redistribution prohibited need not block a private pilot; required unknown/prohibited
or unfulfilled conditions always block their own operations. Human scoped ethics/
purpose/reviewer/date/evidence and limitations required; no actual approval granted.
WP01 still cannot download/validate/freeze/promote data. Source/decision history is
base-relative with explicit supersession/revision notes, not an independent full ledger.


## M1-WP02 uygulanmış offline sınır

[Kontrollü plan ve manuel adımlar](datasets/M1-WP02-INGESTION-PLAN.md),
[ADR009](adr/ADR-009-OFFLINE-INGESTION.md) ve [rapor](reports/M1-WP02.md):
stdlib scoped preflight, SHA256/bounded ZIP, staging manifest ve Git payload guard
uygulanmış; DVC deferred. Gerçek download/Drive/annotation audit/canonical/split
yok, WP02 PARTIAL. Yukarıdaki storage/lifecycle tam akışı halen ileri plan.
