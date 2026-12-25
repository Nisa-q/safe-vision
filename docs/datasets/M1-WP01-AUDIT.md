# M1-WP01 — Metadata denetimi, hak kapıları ve kısa liste

Verified: **2026-12-11**, yalnız resmî doküman/terms/orijinal makale. Media/sample,
archive, weights veya annotation payload indirilmedi/açılmadı. Kaynakların bildirdiği
sayılar ölçülmüş unique/kullanılabilir sayılar değildir; format bilgisi dosya inspection’ı
değildir. [Registry](../../datasets/registry/candidates.json) 17 ana adayın ayrıntılı,
makinece doğrulanan kaydı ve37 source observation kaydını (eski27 +10 takip gözlemi) tutar. Eski katalogdaki kalan
adaylar aşağıda açıkça deferred; onların önceki sayıları yeniden onaylanmış değildir.

## Karşılaştırma / koşullu inceleme sırası

| ID / sürüm | Bildirilen kapsam ve etiket | Hak/erişim ve kritik bulgu | İnceleme önerisi |
|---|---|---|---|
| cigdet-v1 /1 | 557 image; YOLO cigarette bbox;446/111 split; mask yok | [Mendeley v1](https://data.mendeley.com/datasets/6hyrr8typ7/1), 2024-03-28, DOI10.17632/6hyrr8typ7.1; CC-BY4 beyanı, provenance/consent ve negatives açık | İlk lokal nesne deneyi için küçük pilot adayı; tütün sınıfı seçilmiş değil |
| beerbb-1k /2017 README | 1000 image; per-image JSON xywh, brand/open-state; mask yok | [Resmî repo](https://github.com/devfoo-one/BeerBB-1K) CC-BY-SA4; tüm görüntüler beer-positive, non-beer negatives gerek | Alternatif container deneyi; genel şişe=alkol kullanımı çıkarımı yasak |
| rf-vape-v1 /1 | 5774 image; cigarette/vape bbox beyanı | [Provider](https://universe.roboflow.com/smoking-detection-3wy2m/cigarette-vape-detection-eirw6), 2025-08, CC-BY4; augmentation/unique/provenance bilinmiyor; model mAP kalite kanıtı değil | Daha sonra multiclass uzatma; ilk pilotun yerine otomatik seçilmez |
| openimages-v7 /2022-10 | ~1.9M dense image subset;600 bbox/350 mask class; target subset count bilinmiyor | [Resmî V7](https://storage.googleapis.com/openimages/web/factsfigures_v7.html): annotation CC-BY4, image listesi CC-BY2 fakat her image lisansı ayrıca doğrulanmalı | Class-filtered negatif/çeşitlilik alternatifi; her bbox class için mask var sayılmaz |
| coco-2017 | COCO bbox+polygon/RLE; generic bottle etiketi | [Makale](https://arxiv.org/abs/1405.0312), Lin vd.2014; [terms](https://cocodataset.org/dataset/termsofuse.htm): annotation CC-BY4, image hakları Flickr/per-image ayrı | İzinli nötr mask/bbox pipeline fallback; zararlı kategori dataset’i değil |
| davis-2017 | 150 sequence; object masks; trainval/test annotation kapsamı farklı | [Resmî distribution](https://davischallenge.org/davis2017/code.html), [original paper](https://fperazzi.github.io/files/publications/davis-cvprw-2017.pdf), [site-source license](https://github.com/davisvideochallenge/davisvideochallenge.github.io/blob/master/index.html) CC-BY-NC4 | Nötr video-mask/tracking fallback; harmful scene label değil |
| ubi-fights | 1000 video/~80h;216 fight/784 normal; frame labels | [Resmî sayfa](https://socia-lab.di.ubi.pt/EventDetection/) indexed metni okunabildi, direct fetch başarısız; Degardin/Proença IJCB2020; media license/consent belirsiz | Temporal fight incelemesinde öncelikli koşullu aday; event sınırları sonradan dosyayla denetlenecek |
| vid-2024 | 3020 orijinal3–12s clip;1510/1510; ayrıca3020 masked türev | [Mahi vd., Data in Brief2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11951989/), DOI10.1016/j.dib.2024.110875;72 katılımcı, consent/ethics provider beyanı; [dataset DOI](https://doi.org/10.7910/DVN/N4LNZD) erişilemedi; makale CC-BY-NC dataset lisansı değildir | Canlandırılmış clip alternative;6040 varlık6040 bağımsız olay değil, actor/session/türev grouping şart |
| mob-2023 | CSV clip bounds ve malicious/benign/feature labels | [Repo](https://github.com/syedhammadahmed/mob), [Ahmed vd. FLAIRS36](https://arxiv.org/abs/2305.15551); public license/medya consent/cloud hakkı saptanmadı | Çocuk-video domaini yakın clip baseline; sampled clip bounds kesin harmful event sınırı değil |
| mmob-2024 | Audiovisual clip attributes | [Repo/citation](https://github.com/syedhammadahmed/mmob), Ahmed vd. FLAIRS37; audio+frames links only, payload erişimi denenmedi; MOB overlap açık | Audio kapsamı ve leakage/haklar nedeniyle deferred |
| vidharm-2021 | 3589 expert-labeled clip,300+ trailer/37 language beyanı | [Repo](https://github.com/vidharm/vidharm), [Edstedt vd.2021](https://arxiv.org/abs/2106.08323); araştırma dağıtım beyanı; preprocess edilmiş sürümün kaybolmuş olabileceği uyarısı | Expert clip-level age/context karşılaştırması; İsveç etiketi Türk yaş politikası veya exact interval değil |
| liris-fear-2018 | 44 dev+12 test film; fear begin/end labels | [Resmî collection](https://liris-accede.ec-lyon.fr/database.php), Dellandrea vd.MediaEval2018; per-film CC-BY/SA/NC değişir,2017 10s labels ile karıştırılmaz | Fear temporal alternative; yaş/duygu transferi, film grouping ve haklar önce |
| rwf-2000 | 2000 surveillance clip, <=5s, binary clip | [Resmî README](https://github.com/mchengny/RWF2000-Video-Database-for-Violence-Detection): privacy nedeniyle video sunulmuyor; modification/redistribution/commercial için lab izni | İlk ingest listesinden deferred; mirror’dan kısıtı aşma yok |
| xd-violence /V1.0 | 4754 untrimmed video/~217h; weak train labels, temporal test link | [Wu vd. ECCV2020 official](https://roc-ng.github.io/XD-Violence/); multi-scene/audio; transfer linkleri hak/actual erişim kanıtı değil | Büyük depolama, train interval gap, movie/web provenance nedeniyle deferred |
| svad /observed README | 383 video,193 normal/190 abnormal; abnormal segment start/end frame | [Resmî repo](https://github.com/EEML-HC/SVAD-Dataset/): academic-only/application forms; provider anonymization/ethics beyanı bizim onayımız değil | Hassas mixed event ve kullanım taahhüdü: deferred, başvuru gönderilmedi |
| vsd /2011–2014 | Violent-event ground-truth ve kavram dosyaları | [InterDigital](https://www.interdigital.com/data_sets/violent-scenes-dataset) film/web annotations; film hakları ayrı, download koşulları tamamlanmadı | Temporal annotation benchmark alternative, ilk ingest değil |
| deepcens /unverified | Supporting research-code link; dataset release/format/count saptanmadı | [Resmî repo](https://github.com/gulsahtan/HarmfulContentDetectionWeb), [paper DOI](https://doi.org/10.1111/exsy.13436); yazılım varlığı dataset lisansı değildir | Deferred; kaynak/etiket/hak sözleşmesi olmadan veri adayı onaylanmaz |

Hiçbir kaydın actual sample kalitesi, unique sayısı, checksum’ı, archive/extracted
boyutu veya cloud işlemi doğrulanmadı. Negatifler/imbalance/grouping ayrıntıları
registry’de ayrı; bilinmeyenler null veya açık unknown notudur. Bbox/mask/frame/
interval bayrakları provider beyanı; bbox’tan gerçek mask veya clip’ten interval türetilmez.

## Puan yöntemi — teknik, geçici; hak/etikten bağımsız

Yetkili pakette kullanılan geçici proje yöneticisi ağırlık önerisi: annotation30, suitability30, diversity20, quantity10,
access/storage practicality10. 0–5; toplam=sum(weight*score/5), yalnız beş skor biliniyorsa.
Unknown sıfır sayılmaz, eksik ağırlıklar yeniden normalize edilmez. Bu turda actual
kalite ve boyut bilinmediği için **17 adayın tamamında toplam null**; kesin sıralama yok.

| Skor | Annotation quality (30) | Suitability (30) | Diversity (20) | Quantity (10) | Practicality (10) |
|---|---|---|---|---|---|
| 0 | Gereken görev etiketi yok | Amaç/görevle ilgisiz | Tek tekrar kaynak | 0 örnek | Açıkça ulaşılamaz/uygun değil |
| 1 | Çok eksik ve hatalı örnek denetimi | Dolaylı zayıf proxy | Tek dar sahne | 1–999 | Çok ağır/manuel, kanıtlı |
| 2 | Önemli ek etiketleme gerekli | Büyük domain/granularity farkı | Sınırlı bağlam/oturum | 1000–9999 | Büyük pilot maliyeti |
| 3 | İzinli örnek denetiminde kullanılabilir | Doğru broad task, önemli bağlam farkı | Birden çok domain/bağlam | 10000–99999 | Sınırlı subset yönetilebilir |
| 4 | İyi coverage + bağımsız örnek kontrolü | Hedef task/label yakın, küçük gap | Çoklu domain/source beyanı | 100000–999999 | Küçük/resumable, ölçülmüş |
| 5 | Ölçülmüş güçlü kalite/uyum | Doğrulanmış hedef domain/granularity | Ölçülmüş güçlü çeşitlilik | >=1000000 | Ölçülmüş kolay/reproducible subset |

Annotation skorları null; yayın format/uzman beyanı actual quality değildir. Suitability/
diversity değerleri yalnız belgelere dayalı geçici yorum; her birinin basis/evidence’ı
registry’de. Quantity yalnız bildirilen image/clip/sequence sayısı; görevler arasında
karşılaştırılmaz. Practicality boyut ve izinli transfer ölçümü olmadan null kaldı.
Teknik sıralama sonradan değişebilir; rights/ethics FAIL/PENDING ise puan ne olursa
olsun download/train yok. Kısa listeler yukarıda gerekçeli inceleme önerisidir.

## Kullanıcı/danışman hak ve etik karar tablosu

| Grup | Download | Cloud storage | Training | Derived model | Academic publication | Redistribution | Gereken karar |
|---|---|---|---|---|---|---|---|
| CigDet/Roboflow/Beer | Declared CC koşullu | Koşullu; provenance/consent açık | Koşullu; proje onayı yok | UNKNOWN | Attribution koşullu; sample basımı ayrıca | Koşullu CC/SA, üçüncü haklar ayrı | Kaynak sahipliği/kişisel haklar ve kullanım amacı incelemesi |
| OpenImages/COCO | Per-image hak incelemesi | UNKNOWN | UNKNOWN | UNKNOWN | Annotation atıf; media hakları ayrı | Tek blanket license yok | İzinli subset ve attribution ledger |
| DAVIS | Noncommercial şartlı | UNKNOWN/terms review | Araştırma koşullu | UNKNOWN | Atıf + media koşulları | CC-NC koşullarıyla inceleme | NC/scope ve per-asset provenance |
| MOB/MMOB/VidHarm | Dağıtım linki izin değil | UNKNOWN | UNKNOWN/research beyanı | UNKNOWN | Citation var, footage hakkı değil | UNKNOWN | Owner/platform/film ve cloud kullanım izni |
| VID | Repository terms erişilemedi | UNKNOWN | UNKNOWN | UNKNOWN | Makale CC-NC, medya ayrı | UNKNOWN | Katılımcı consent kapsamı ve veri lisansı |
| UBI/XD/VSD/DeepCens | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | Citation şartı lisans yerine geçmez | UNKNOWN | Yazılı kaynak/media/annotation hak kararı |
| RWF | Resmî raw unavailable | UNKNOWN | Kısıtlı | UNKNOWN | Citation +terms | Lab izni olmadan NO | Mevcut kısıt aşılmaz; ilk ingest’ten çıkar |
| SVAD | Başvuru/taahhüt gerekiyor | UNKNOWN | Academic şartlı | UNKNOWN | Academic şartlı | UNKNOWN | Kullanıcı/danışman izinli başvuru + kurum etik karar |

Her aday **project rights/ethics PENDING veya RESTRICTED**, APPROVED değil. Kod,
dataset/media, annotation, pretrained weight, trained-model hakları bağımsızdır.
[CC-BY deed](https://creativecommons.org/licenses/by/4.0/) ve
[CC-BY-SA deed](https://creativecommons.org/licenses/by-sa/4.0/) attribution ve
diğer hakların ayrıca gerekebileceğini belirtir; model türevi için otomatik hüküm yok.
Bu tablo hukuki onay/kurum kararı üretmez. Hiçbir başvuru/e-posta gönderilmedi.

## Kalan eski katalog adayları — ön eleme, deep audit yapılmadı

| Adaylar | Durum / gerekçe |
|---|---|
| Cigarette Smokers, Smoking Detection Dataset, Takoyati, iki Hookah kaynağı | DEFERRED; küçük CigDet/rf-vape alternatiflerine göre ek provenance/benzersizlik/label incelemesi bütçesi; eski count/license doğrulanmadı |
| AVA/Kinetics | DEFERRED; geniş action/pretraining; source film/video hakları ve availability; başlangıç task etiketi değil (AVA direct fetch başarısız) |
| UCF-Crime | DEFERRED; [resmî sayfa](https://www.crcv.ucf.edu/projects/real-world/) görüldü; bu tur license/temporal train coverage tam audit yok, eski1900 sayısı tekrar onaylanmadı |
| THVL-Bench/MetaHarm/SafeWatch | DEFERRED; ID/annotation-only veya restricted/mixed sensitive risk; MetaHarm link fetch başarısız; eski counts doğrulanmadı |
| MCD/Harmful Contents/ZV self-harm | DEFERRED/ETHICS BLOCKED; sensitive provenance/age/consent ve erişim belirsiz; bu pakette media toplanmaz |
| KidRisk/ViDAS/Omdena/Safe-unsafe behaviours | DEFERRED; publication/data release/provenance veya domain mismatch; eski claims unverified |
| Bullying10K/Bullying GIF | DEFERRED; DVS-vs-RGB ve temporal/context/rights uygunluğu açık |
| BetXplain/SMVL/LogoDet-3K | DEFERRED; logo/OCR reklam semantiği ve marka hakları P2; source class listesi incelenmeden bahis sınıfı kabul edilmez |
| YouTube-VOS | DEFERRED; neutral video-mask alternatifi; DAVIS önce, license/consent deep audit yapılmadı |
| NudeNet/PaddleOCR | Dataset değil model/tool; M1 veri shortliste alınmadı; code/weight ayrı gate |

Yeni dataset eklenmedi; mevcut adaylardan ilk kontrollü deney için yeterli seçenek
var. Hassas intimate/yaşı belirsiz içerik, CSAM ve çözülmemiş consent/privacy içeren
media retrieval/viewing bu pakette yasak. İlk öneri izinli nötr baseline + conditional
CigDet bbox; scene için rights önce UBI temporal veya VID staged, domain karşılaştırma
için MOB/VidHarm clip. Hedef yaş/kategori danışmanla belirlenmeden final sınıf yok.

## M1-WP02’ye hazırlık — uygulanmadı

User-approved direction: official authorized source → remote CPU/cloud temporary
workspace → checksum/safe extraction/verified staging → private Google Drive SafeVision.
Büyük arşiv kişisel PC’ye inmez. Archive A, extracted E, dönüştürülmüş C, scratch
budget A+E+C+headroom; her terim şimdilik UNKNOWN. Subset/shard, provider izinli
resumable HTTP Range, checksum ön/son, safe extraction path traversal/symlink/zip-bomb
koruması ve izinli örnek audit sonraki paketin işidir; downloader burada yok.

Drive quota persistent storage, Colab temporary disk ephemeral storage, RAM CPU working
memory, VRAM GPU memory’dir; birbirinin yerine geçmez. M0’daki112GiB civarı free disk
yalnız o oturum gözlemidir; future capacity garantisi veya Drive quota ölçümü değildir.
Her candidate archive/extracted size null. Görev için subset bütçesi ölçülmeden
abonelik/quota yeterli denmez. Google AI Pro ve storage capacity kullanıcıyla WP02’de
değerlendirilir; burada satın alma, OAuth, mount, Drive oluşturma veya transfer yok.
Manifest+SHA ilk yol; DVC private remote ancak gerçek ihtiyaç/izin/auth/quota pilotu
gerekçeliyse WP02’de değerlendirilecek; bugün DVC eklenmedi.

## Review sonrası hak/erişim düzeltmesi

V1 tablo araştırma özeti olup blanket approval değildir. [Scoped v2 contract](../../datasets/registry/README.md)
ve [beş aday follow-up](M1-WP01-RIGHTS-FOLLOWUP.md) güncel gate kaynağıdır.
UBI provider page manager tarafından okundu; agent fetch başarısızlığı payload unavailable
anlamına gelmez. LIRIS koleksiyon EULA/annotation koşulları per-film lisanslardan ayrıdır;
signed agreement yok. Scope dışı redistribution zorunlu değil; required rights/etik
kapıları korunur. Hiçbir actual approval/payload access oluşturulmadı.
