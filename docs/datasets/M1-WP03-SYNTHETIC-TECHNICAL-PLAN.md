# M1-WP03 — Sentetik teknik iş planı (PROPOSED / NOT STARTED)

Bu belge yalnız sonraki teknik paketin planıdır; implementasyon veya yürütme yetkisi
vermez. M1-WP02 sentetik/CPU-Colab hazırlığı COMPLETE, bütünsel WP02 PARTIAL.
WP03 için ayrı manager promptu/bağımsız sınırlı onay gerekir. M01'in gerçek dataset,
hak/etik ve training-ready exit gate'leri bu sentetik planla tamamlanmış sayılmaz.
REQ-01/02/15/17; [mevcut milestone](../milestones/M01.md),
[WP02 Colab kanıtı](../reports/M1-WP02-COLAB-EVIDENCE-ACCEPTANCE.md).

## Amaç ve sınır

Yalnız üretilmiş nötr geometrik fixture ile annotation → canonical metadata → exact
dedup → source-group split zincirini küçük, tamamlanmış bir teknik çıktı olarak
sınamak. Gerçek sigara/şiddet verisi, medya indirme, Drive/OAuth, model/weight/eğitim,
M2 capture veya büyük altyapı yok. Bugün code/schema/config/test fixture oluşturulmadı.
Araştırma kategorisi tercihi, synthetic shape etiketi veya bu plan nihai taxonomy onayı değildir.

## Girdiler ve önerilen çıktılar

- İzinli kendi ürettiğimiz küçük geometrik görüntüler/etiketler; WP02 staging ve
  hash/manifest sözleşmesi korunur. Public CI private medya/Drive/GPU gerektirmez.
- Versioned synthetic canonical manifest taslağı: stable sample_id, synthetic=true,
  source_group_id, archive/file SHA256, relative payload/label reference, dimensions,
  class-map version ve annotation completeness. Tam alanlar implementasyon promptunda
  review edilecek; henüz kabul edilmiş yeni schema değildir.
- COCO-compatible xywh bbox aday sözleşmesi; açık class/coordinate mapping ve
  dönüştürme provenance'ı. Runtime xyxy dönüşümü gerekirse ayrı contract testi.
  Sadece annotation metadata işlenir; detector veya segmentation modeli eklenmez.
- Dedup/conflict raporu ve immutable grouped split manifesti; input/code/config/seed
  provenance, deterministik serialization/hash, synthetic=true ve training_ready=false.
  Gerçek registry permissions/lifecycle/canonical/frozen/training_ready değiştirilmez.

## İş sırası ve gelecekteki kabul kanıtları

| Adım | Teknik çalışma (henüz yapılmadı) | Kabul hedefi / negatif testler |
|---|---|---|
| 1 Annotation contract | Gerekli alanlar, unique IDs, doğru file/label eşleşmesi, pozitif görüntü boyutları, class-map sürümü | Missing file/label, duplicate ID, unknown class, bool/string numeric, NaN/Inf ve malformed JSON reddi; payload/path hataları raw içerik sızdırmaz |
| 2 Bbox/canonical conversion | Açık xywh referansı; sonlu sayılar, x/y alt sınırı, pozitif w/h, görüntü sınırları; kayıpsız mapping/provenance | Dışarı taşan/negatif/zero-area box, mismatched dimensions, eksik bbox ve kısmi annotation sessizce geçmez; aynı input aynı canonical manifest |
| 3 Negatif ve completeness | complete/partial/unknown label coverage ayrımı; yalnız complete + zero-object sample doğrulanmış negatif sayılır | Eksik/kısmi etiketli görüntü background/negative yapılmaz. Eski negatif yeni sınıf için unknown olabilir; re-annotation ihtiyacı açık tutulur |
| 4 Exact dedup | Dosya SHA256 ile duplicate kümeleri; alias/provenance saklanır, kaynak dosya silinmez | Aynı dosya farklı isimle tekrarlandığında iki bağımsız sample sayılmaz; aynı hash çelişkili annotation varsa conflict/BLOCKED, rastgele label seçimi yok |
| 5 Group-aware split | Duplicate kümeleri ile source/generation/clip family grupları birlikte tutulur; sabit seed + stable ordering | Aynı source veya duplicate component hiçbir fold arasında bölünmez; tekrar aynı split hash'i; az grup/uygunsuz balance açık blocker, sahte stratification yok |
| 6 Tam sentetik smoke | Doğrulama → canonical → dedup → grouped split → aggregate rapor | Beklenen invalid örnekler fail-closed; geçerli zincir tekrarlanabilir; real-data/training-ready bayrakları false; Git payload guard PASS |

Mask/temporal annotation ihtiyacı çıkarsa ancak aynı sentetik kapsam ve ayrı açık
schema review ile eklenir; bbox sınıfını event interval veya mask ground truth sayma.
Perceptual/near-duplicate tespiti şimdilik DEFERRED: yeni kütüphane/model yok; exact
hash farklı görsel kodlamaları yakalamaz, bu sınırlılık raporlanır. Split oranı/seed ve
fixture bütçesi manager promptunda belirlenir; ölçülmüş sample sayısı veya başarı oranı
uydurulmaz. Augmentation yalnız gelecekte train tarafında; test üzerinde tuning yok.

## Manuel annotation inceleme yöntemi (gelecek ayrı aşama)

Sentetik pozitif, boş-negatif ve zor-negatif/benzer şekil örnekleri; eksik/yanlış box,
bozuk dosya, duplicate ve source group bilgisi küçük salt-okunur private audit listesiyle
sunulabilir. Aynı generation family türevleri grup olarak gözden geçirilir. Gerçek
örnek/etiket incelemesi için ayrıca kaynak hakları/etik ve kullanıcı izni gerekir;
mevcut [WP02 manuel planı](M1-WP02-INGESTION-PLAN.md) korunur, bugün görüntü açılmaz.

## Gelecek Definition of Done ve dış kapılar

- Uygun unit/contract/negative/integration smoke; aynı kaynakla Python3.13 offline
  ve Python3.14 runtime kontrolleri. Yeni dependency gerekirse gerekçe/lisans/ADR;
  varsayılan stdlib, DVC/database/framework yok.
- Diff/privacy, index payload guard, tüm backend/extension/docs/history ve exact-head
  CI; sentetik raporda gerçek counts/hash ve atlanan test nedenleri.
- Mevcut branch'ler/PR57/manager kabulü korunur; yeni WP03 branch/PR ancak ayrı
  yetkili promptla. Bu görevde canonical/dedup/split/annotation kodu/testi yazılmadı.
- Gerçek WP03 dataset freeze/quality/rights/Drive/staging gate'leri PENDING kalır;
  sentetik teknik başarı gerçek training-ready dataset veya model kabulü değildir.

Önerilen sonraki adım: bu planın manager tarafından review edilmesi ve yalnız
sentetik kapsam için açık iş paketi promptu. Hiçbir implementasyon başlatılmadı.
