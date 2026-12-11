# Aday dataset ve hazır model kataloğu

## Güncel M1-WP01 denetimi — 2026-12-11

[17 aday/37 kaynak gözlemiyle metadata denetimi (önceki27 +10 takip), hak tablosu ve koşullu kısa liste](M1-WP01-AUDIT.md),
[machine-readable registry](../../datasets/registry/candidates.json) ve
[şema/validator kullanımı](../../datasets/registry/README.md) güncel normatif kayıttır.
Hiçbir aday download/validated/training-ready değildir; hak/etik kararları açık.
Aşağıdaki katalog eski araştırma kuyruğunu korur. Aşağıdaki eski sayılar/license
beyanları, güncel audit satırı veya açık deferred kararı olmadan doğrulanmış sayılmaz.

## Önceki araştırma kuyruğu (tarihsel, onaysız)

Durum: **REGISTERED / doğrulama bekliyor**. Sayılar önceki araştırmada kaynakların bildirdiği miktarlar; unique, kullanılabilir veya güncel erişim sayısı değildir. `CC` beyanları bağımsız hak doğrulaması değil. Linkler ve lisanslar M1'de yeniden denetlenmeli. Güvenilirliği kanıtlanmamış kaynak veya hassas kategori otomatik indirilmez.

## A. Nesne ve bölge

| Kaynak | Bildirilen veri/etiket | Önceki bulgu / denetim |
|---|---|---|
| [CigDet](https://data.mendeley.com/datasets/6hyrr8typ7/1) | 557 (446 train/111 test), YOLO bbox | CC BY 4.0 beyanı; sigara bbox ve source group doğrula |
| [Cigarette Vape Detection](https://universe.roboflow.com/smoking-detection-3wy2m/cigarette-vape-detection-eirw6) | 5.774 görüntü beyanı | CC BY 4.0; augment/unique/labels/provenance |
| [Cigarette Smokers](https://universe.roboflow.com/smoking-pwchg/cigarette-smokers) | 8.407 beyanı | kişi vs sigara bbox, haklar |
| [Smoking Detection Dataset](https://universe.roboflow.com/objectdetection-rrcdv/smoking-detection-dataset) | 1.138 beyanı, sigara/kül | hak, source, unique |
| [Takoyati cigarette-vape](https://universe.roboflow.com/takoyati/cigarette-vape-detection) | sürümler | alternate audit |
| [BeerBB-1K](https://github.com/devfoo-one/BeerBB-1K) | 1.000, beer bbox/brand | CC BY-SA 4.0 beyanı, görüntü izinleri, non-beer negatives |
| [Open Images V7](https://storage.googleapis.com/openimages/web/index.html) | ~9M toplam, 600+ bbox classes | beer/wine/gun vb. sınıf ve mask subset doğrula, her image license ayrı |
| [Hookah Detect](https://universe.roboflow.com/denpetenevs-workspace/hookah-detect) / [Hookah alternate](https://universe.roboflow.com/main-oqo2e/hookah-r1zd7) | bbox adayları | license/provenance/quality doğrula |
| [DeepCens](https://github.com/gulsahtan/HarmfulContentDetectionWeb) | harmful categories | actual media/labels, rights unknown |
| [MS COCO](https://cocodataset.org/) | 80 classes, bbox + masks | neutral baseline; bottle != alcohol; annotation/image rights separate |

## B. Sahne ve video

| Kaynak | Bildirilen veri | Uygunluk / engel |
|---|---|---|
| [MOB](https://github.com/syedhammadahmed/mob) / [MMOB](https://github.com/syedhammadahmed/mmob) | child-oriented clips, labels | clip boundaries not exact event, video availability/rights verify |
| [VidHarm](https://vidharm.github.io/) | 3.589 clips, 300+ trailers | expert-labeled, data/rights audit |
| [VID](https://doi.org/10.7910/DVN/N4LNZD) | 3.020 clips, 72 volunteers, 3–12s | staged, balanced violence/normal; domain shift, terms |
| [UBI-Fights](https://socia-lab.di.ubi.pt/EventDetection/) | 1.000 videos, ~80h, frame annotation | temporal boundary candidate; surveillance vs online, rights |
| [XD-Violence](https://roc-ng.github.io/XD-Violence/) | 4.754, ~217h, audio/visual | weak train labels, temporal test, big storage rights |
| [RWF-2000](https://github.com/mchengny/RWF2000-Video-Database-for-Violence-Detection) | 2.000 clips | clip classification, not exact boundaries |
| [UCF-Crime](https://www.crcv.ucf.edu/projects/real-world/) | 1.900 videos | temporal test; access, domain/rights |
| [AVA](https://research.google.com/ava/) | ~430 movie clips | spatio-temporal action, film rights |
| [Kinetics](https://research.google/pubs/the-kinetics-human-action-video-dataset/) | general action | pretraining/transfer, ID availability |
| [SVAD](https://github.com/EEML-HC/SVAD-Dataset/) | 383 short videos; event intervals | animal mistreatment, accidents, injuries, fights; research-only declaration |
| [LIRIS-ACCEDE](https://liris-accede.ec-lyon.fr/database.php) | MediaEval fear subset 44 dev/12 test films | fear intervals, per-film CC, site timeout previously |
| [VSD](https://www.interdigital.com/data_sets/violent-scenes-dataset) | violent scenes, blood/injury tags | temporal/extra tags subset; film rights, no pixel mask guarantee |
| [THVL-Bench](https://huggingface.co/datasets/THVL/THVL-Bench) | 450 videos, 1.099 intervals reported | IDs/annotations only, not ready raw media |
| [MetaHarm](https://zenodo.org/records/14647452) | 19.422 videos, 66.7GB reported | restricted access, frames/metadata |
| [SafeWatch](https://safewatch-aiguard.github.io/) | large-scale safety benchmark claim | exact scope, raw access, license, size/ethics unverified |

## C. Daha sınırlı / dolaylı kaynaklar

| Kaynak | Durum |
|---|---|
| Movies2Scenes Mature Content Dataset (MCD) | 44.581 clips reported, substance/violence/sexual/normal labels; public download not verified, no sensitive data collection |
| Harmful Contents (2025) | 5.153 images reported across categories; classification only, sensitive provenance/age/rights unverified; do not retrieve pending ethics |
| ZV Self-harm Dataset | staged 1.120 videos reported; institutional permission/NDA, no verified paper; restricted and deferred |
| [KidRisk](https://arxiv.org/abs/2606.25298) | 2026 candidate; verify publication/availability, child data ethics before anything |
| [ViDAS](https://huggingface.co/datasets/pranked03/ViDAS) | dangerous behavior candidate; provenance/rights unverified |
| [Omdena safer challenges](https://www.omdena.com/projects/ai-kids-harmful) | 240+ clips claim, no verified public data |
| [Safe/unsafe behaviours](https://data.mendeley.com/datasets/xjmtb22pff/1) | 691 videos reported, work safety domain not child online |
| [Bullying10K](https://doi.org/10.6084/m9.figshare.19160663) | 10k DVS events not normal RGB, format mismatch |
| [Bullying GIF paper](https://www.mdpi.com/2078-2489/15/8/446) | GIF/RGB candidate, actual data rights verify |
| [BetXplain](https://aclanthology.org/2026.findings-aacl.205/) | gambling ad classification candidate; bbox not guaranteed; verify publication |
| [SMVL](https://dataset2021.github.io/SMVL/) | sports logos, gambling classes unverified |
| [LogoDet-3K](https://github.com/Wangjing1551/LogoDet-3K-Dataset) | 158.652 images/3.000 logos reported; target brands rights/coverage |
| NudeNet | pretrained ONNX detector candidate, not dataset; ethical/weight/license review before use |
| PaddleOCR | pretrained OCR candidate, not dataset; P2 |

## D. Inpainting/neutral testing

[COCO](https://cocodataset.org/) masks for neutral prototype; [DAVIS 2017](https://davischallenge.org/) video object masks for tracking and temporal inpaint; [YouTube-VOS](https://youtube-vos.org/) research-only declared constraints, verify licenses; permitted clean reference images/videos with synthetic objects/masks for paired PSNR/SSIM. Real object-removal background unknown, no invented ground truth. Synthetic neutral fixtures in CI, permitted examples private.

## Initial audit order

CigDet, BeerBB-1K, Open Images/DeepCens for object; MOB/MMOB, VidHarm, VID, SVAD, UBI-Fights/LIRIS for scene; neutral COCO/DAVIS or owned test clips. Prioritize rights/access and label granularity, not largest dataset. Audit any additional candidates only if gaps remain. Keep status and reason per source; no category selection before audit. Earlier counts and links may be inaccurate/stale; M1 records corrected primary evidence.
