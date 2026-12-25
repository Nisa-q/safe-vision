# M1-WP01 — Beş aday için odaklı hak/provenance takibi

2026-12-11, metadata-only.17 aday korunur;37 source observation (önceki27 +10 takip),
benzersiz37 bağımsız kaynak iddiası değil. Eski source kayıtları/bağlantıları silinmedi;
yeni gözlemler appended/supersedes ile ayrıldı. Provider page okuma, payload erişimi,
hak sahibi izni ve kurum etik kararı ayrı kanıtlardır. Hiçbir dataset/annotation/media/
archive/weight payload indirilmedi/görülmedi; gerçek decisions listeleri boş.

| Aday | Yeni birincil kanıt / sayfa erişimi | Çözülmeyen hak ve teknik sorular |
|---|---|---|
| CigDet v1 | [Resmî v1](https://data.mendeley.com/datasets/6hyrr8typ7/1):557 image,446/111,YOLO,CC-BY4. [İlişkili same-author Smoker source](https://data.mendeley.com/datasets/j45dj8bgfc/1): search-engine provenance,560 Smoking/560 NotSmoking. [Khan vd.2022](https://www.mdpi.com/1424-8220/22/3/892) provider license açıklaması | Exact per-asset parent/subset eşleşmesi ve557/560 farkı dosya üzerinden doğrulanmadı. Classification negatives CigDet bbox negatives değildir. Bireysel consent/ownership zinciri, all-instance coverage, cloud/model/secondary-use kapsamı açık. Watermark olmaması izin kanıtı değildir. |
| BeerBB-1K | [Resmî README](https://raw.githubusercontent.com/devfoo-one/BeerBB-1K/master/README.md):1000 photo,JSON xywh/brand/open-state,CC-BY-SA4; tüm image’larda beer bottle var | Fotoğraf authorship/consent ledger ve tam box coverage kanıtı yok; non-beer negatives ve photo-session groups lazım. SA/atıf, annotation türevi ve trained-weight use/distribution etkisi ayrıca sorulacak. |
| UBI-Fights | [Resmî page](https://socia-lab.di.ubi.pt/EventDetection/) manager tarafından okunmuş:1000 video,80h,216 fight/784 normal,frame-level labels. Agent direct fetch yine başarısız; çelişki değil, gözlemci/araç farkı | Payload hiç denenmedi; global unavailable değil. Explicit media/annotation license, consent/provenance, cloud koşulları, label completeness/timebase/source-group kimlikleri açıklanmalı. |
| VID | [Makale](https://pmc.ncbi.nlm.nih.gov/articles/PMC11951989/): voluntary informed participants/ethics,face blur;3020 original+3020 pose-masked türev. [Repository landing](https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/N4LNZD) JS/robot-check gösterdi; bypass yok | Dataset terms hâlâ okunamadı; article license dataset grant değil. Consent secondary/cloud/training/model scope’u açık. Pose-masked copies removal segmentation ground truth değil; event intervals/actor-session grouping doğrulanmalı. |
| LIRIS2018 | [Collection](https://liris-accede.ec-lyon.fr/database.php):44dev/12test,fear begin/end. [Public collection EULA](https://liris-accede.ec-lyon.fr/files/EULA.pdf) altı collection’ı kapsar | Koleksiyon annotation/metadata BY-NC-SA3.0 beyanı ile per-film CC lisansları farklı. Akademik kullanım, yetkili kurum imzası ve kayıtlı araştırmacı erişimi koşulları; dağıtım/publication sınırları var. Current2018/cloud/model kapsamı sağlayıcı/kurumla teyit edilmeli; EULA imzalanmadı. |

LIRIS’te collection-level agreement tek tek film haklarını kaldırmaz. Metrics raporu
ile media reproduction ayrı scope’tur; illustrative media istisnası bulk redistribution
izni değildir. Ham database/access-link dağıtımı pilot dışında ve kısıtlıdır. Kapsam/
koşul fulfilled sayılmadı; registry’de yalnız PENDING EULA condition kaydı var.

Her aday için download/inspection/private-cloud/academic-training-evaluation/metrics/
media-publication/derived-model/raw-media boyutları ayrı sorulacak. İlgili koşul
bilinmiyorsa operasyon engelli; kapsam dışı redistribution ihtiyacı pilot için uydurulmaz.
[Gönderilmemiş inquiry taslakları](PROVIDER-INQUIRY-DRAFTS.md),
[karar özeti](M1-WP01-DECISION-BRIEF.md), [v2 contract](../../datasets/registry/README.md).
Public metadata araştırması hiçbir actual access/rights/ethics onayına dönüştürülmedi.
