# M1-WP02 — Kontrollü ingestion ve manuel inceleme planı

Targeted readiness update: existing-stage type checks now precede every manifest
read; actual Python3.13.18 CI smoke PASS. [CPU-only pinned notebook steps](M1-WP02-COLAB-SMOKE.md)
and [review report](../reports/M1-WP02-REVIEW-REMEDIATION.md) supersede the earlier
absence of a notebook/3.13 proof. Actual user CPU-only Colab smoke is now PASS with [validated evidence](../reports/evidence/M1-WP02-COLAB-SYNTHETIC.json); Drive and real ingestion remain NOT RUN.

**PARTIAL.** Bu teslim yalnız çevrimdışı güvenlik altyapısı ve sentetik smoke'tur.
Kullanıcı araştırma yönü7–12 yaş, sigara/CigDet ve fiziksel şiddet-kavga/UBI-Fights/VID
olarak onaylıdır; danışman, nihai dataset/taxonomy, sağlayıcı/kurum ve etik kararları
PENDING.17 gerçek registry adayı aynı PENDING/restricted durumlarında kalır.
Smoker Detection Dataset önceki kaynak araştırmasında ilişkili parent kaynaktır;
burada yeni registry kaydı veya kullanım onayı oluşturulmadı.

## Mevcut komutlar — gerçek veri okumaz

Repo root'tan, mevcut geliştirme ortamında:

```powershell
uv run --locked python scripts/ingest_dataset.py preflight --candidate cigdet-v1 --scope private_cloud_pilot
uv run --locked python scripts/ingest_dataset.py synthetic-smoke --output .tools/ingestion-smoke
uv run --locked python scripts/check_data_git.py
```

İlk komut şu an **exit2 / missing scoped approval** vermelidir; bu doğru güvenli
davranıştır. UBI için `ubi-fights`, VID için `vid-2024`, Open Images için `openimages-v7`
ID'leri kullanılır. Preflight PASS olsa bile tek başına yürütme/indirme izni değildir.
İkinci komut yalnız kendi oluşturduğu2×2 geometrik PPM ve sentetik label JSON'u ZIP'ler,
doğrular ve çıkarır. Aynı çıktı tekrarlandığında manifest/file hash'leri doğrulanır;
farklı içerik varsa üstüne yazılmaz. Gerçek arşiv yolu alan bir CLI komutu yoktur.

`scripts/ingestion.py` gelecekteki ayrı yetkili orchestration için `stage_dataset`
fonksiyonunu içerir: explicit execution authorization + private_cloud_pilot hak/etik
preflight'ı, payload I/O'dan önce çalışır; gerçek staging Git dışında olmalıdır.
Low-level `extract_zip` yalnız parser güvenliğidir; bu fonksiyon hak onayı vermez.
Registry lifecycle değiştirilmez; staging başarıyla bitsin bile canonical/frozen/
training-ready olmaz. Teknik dosya, decode/annotation ve bilimsel uygunluk ayrı kapılardır.

## Arşiv ve manifest sözleşmesi

Yalnız ZIP stored/deflated desteklenir. SHA256 operatörün ayrı doğruladığı beklenen
hash ile eşleşmeli; yanlış hash'ten sonra ZIP parse/çıkarma yok. Aynı kaynağın
kontrolsüz hash dosyası tek başına provenance kanıtı değildir.
Traversal/absolute/Windows drive-ADS/backslash, unsafe/nonportable isim, symlink/
reparse/special file, duplicate/case alias, file-directory collision, encrypted veya
bozuk arşiv reddedilir. TAR/RAR/7z sessizce denenmez; formatı yeniden adlandırmak çözüm değildir.

Default konfigürasyon bütçeleri:8MiB arşiv,2MiB/file,20MiB toplam expanded,256 üye,
compression ratio200. Bunlar ölçülmüş veri boyutu veya gerçek dataset yetkisi değil,
küçük prototip limitleridir. Gerçek subset/boyut koşulları ayrıca onaylanmalıdır.
Declared ve streamed byte limitleri/CRC kontrolü var; extraction yalnız yeni owned
temp dizinde, tamamlanınca aynı filesystem'de rename ile publish edilir.

```text
<private-staging-root>/<archive-sha256>/
  manifest.json
  payload/<portable-relative-paths>
```

Manifest v1: sorted file path/bytes/SHA256, archive hash, provenance (real orchestration
için registry digest ve scope), uygulanan limitler, synthetic flag,
status=staged_not_validated ve training_ready=false. Deterministik serialization,
zaman/absolute path/credential/Drive ID yok. Gerçek manifest içindeki göreli isimler
de kişisel bilgi taşıyabilir: private kalır, Git'e veya public CI'a konmaz.
Tekrarda manifest ve bütün dosyalar yeniden doğrulanır; bozulma/ek dosya üzerine yazılmaz.

Git ignore data/staging/ingestion-runs ve media/archive kalıplarını kapsar. Existing docs
CI'da `check_data_git.py` Git index'indeki payload paths/extensions'ı reddeder;
force-add ignore'ı aşsa bile guard fail eder. Bu içerik DLP değildir: yeniden adlandırılmış
ve yanlış yere kopyalanmış her dosyayı yakalama garantisi yok; diff/privacy review şarttır.

## Gerçek izinler — kısa kontrol listesi

Önceki [audit](M1-WP01-AUDIT.md), [odaklı kaynak takibi](M1-WP01-RIGHTS-FOLLOWUP.md)
ve registry temel alınır; bu tablo yeni hukuki karar veya sağlayıcı araştırması değildir.

| Kaynak | Gerçek kullanım öncesi açık kontrol |
|---|---|
| CigDet | Exact v1 asset/provenance ve ilgili Smoker parent eşleşmesi; media vs bbox annotation hakları; kişi consent/secondary-use, retrieval/inspection/private cloud; all-instance bbox ve gerçek negatif kapsamı |
| Smoker Detection Dataset | Parent sınıflandırma etiketini CigDet bbox annotation/negatif hakkı sayma; search-engine/asset ownership/consent zinciri, cloud/secondary training ve türev hakları; ayrı kullanılacaksa ayrı registry/provenance kararı |
| Open Images | Media'nın asset bazında kaynağı/lisansı/consent ve annotation lisansı ayrımı; uygun sınıf/bbox subset, secondary/cloud koşulları; public URL/code license'ı bütün medya onayı sayma |
| UBI-Fights | Açık media/annotation şartları, source ownership/consent ve surveillance privacy; retrieval/inspection/cloud kapsamı; frame timebase, event label completeness ve source groups |
| VID | Makale lisansı yerine dataset terms; secondary/cloud/model için consent kapsamı; originals/pose-masked türev ilişkisi, actor/session grouping ve zaman annotation kapsamı; robot/erişim korumasını aşma |

- [ ] Danışman araştırma kapsamı ve kurum etik/secondary-use değerlendirmesi kayıtlı.
- [ ] İlgili operasyonların hakları; koşulların sağlandığı readable evidence ve insan
reviewer/date; scoped ethics kaydı ve sınırlar doğrulanmış. Kullanıcı tercihi bunların yerine geçmez.
- [ ] Retrieval/inspection ile private cloud storage/processing ayrı kapsamda; eğitim,
annotation türetme, metrics/media publication ve model use/distribution ayrıca değerlendirilmiş.
Opsiyonel raw redistribution ihtiyacı uydurulmaz; gerekli unknown/prohibited hak engeller.
- [ ] Gerçek kaynak/subset, resmi version/hash, kapasite bütçesi ve yürütme izni ayrıca verilmiş.
- [ ] Drive erişimi/klasörü private olarak ayrıca yetkilendirilmiş ve gerçek kanıtla doğrulanmış.

[Mevcut sağlayıcı taslakları](PROVIDER-INQUIRY-DRAFTS.md) **NOT SENT** olarak aynen
korunur. Yeni mesaj/başvuru/imza yapılmadı; gerçek dataset/model indirme yoktur.

## Gelecek Drive ve Colab çalışma planı — uygulanmadı

Resmî izinli kaynak → onaylı remote CPU/cloud scratch → verified staging → private
Drive. Büyük arşiv kişisel bilgisayara indirilmez. Scratch disk, RAM, expanded/archive
alanı ve Drive quota ayrı ölçülür; ücretsiz kaynak varlığı garanti değildir.
Checksum yerinde/transfer sonrası doğrulanır, ham arşiv immutable; hata yeni stage'i
yayınlamaz. Drive upload/OAuth/mount veya downloader bu teslimde uygulanmadı.

Private Drive önerisi önceki [storage planıyla](../05-DATA-STRATEGY.md) uyumludur:

```text
SafeVision/00-datasets/
  quarantine/<candidate>/<version>/   # yalnız saklama izni olan teknik kontrol bekleyen
  raw/<candidate>/<version>/          # immutable archive + private checksum
  staging/<candidate>/<archive-sha256>/
  reports/<candidate>/<version>/      # private audit/manifest
  canonical/ processed/ splits/       # WP03; bugün oluşturulmaz
```

Colab'da ilk ileriki adım GPU gerektirmeyen sentetik smoke ve ortam uyum kontrolüdür;
gerçek kullanıcı CPU-Colab3.13.18 smoke artık PASS ve kaynak hash'leri doğrulandı. Bu tek koşu gelecekteki Colab sürümünü veya gerçek medya/Drive kullanımını doğrulamaz; runtime paketi veya ağır ML dependency kurmak varsayılmaz.
Sonra ancak ayrı hak/etik/yürütme izniyle küçük subset remote scratch'te denenebilir.
Drive bağlama ve upload için ayrı kullanıcı talimatı gerekir. DVC **DEFERRED**:
[ADR-009](../adr/ADR-009-OFFLINE-INGESTION.md); bugün manifest+hash yeterli, yeni dependency yok.

## Kullanıcının daha sonra örnek/etiket incelemesi

İzinler tamamlandığında manager küçük, source-group bazlı bir audit bütçesini ve
deterministik örnekleme listesini ayrıca onaylar. Her pozitif/negatif/zor negatif
grubun payı ve paydası kaydedilir; sadece iyi görünen örnekler seçilmez. Hiçbir örnek
bu teslimde açılmadı veya görüntülenmedi.

1. Private ortamda salt-okunur küçük preview (ileride yetkili notebook/local viewer)
   ve bbox overlay kullanılacak; ham dosya/thumbnail/notebook output public olmayacak.
2. Sigara pozitiflerinde küçük/örtülü nesneler, tüm görünen sigaralara box var mı,
   eksik/yanlış box ve kişi-smoking ile cigarette-object ayrımı işaretlenecek.
   Negatiflerde gerçekten tam label coverage doğrulanmadan “nesne yok” denmeyecek.
3. Zor negatiflerde kalem/pipet/elde benzer nesne; olaylarda spor/oyun/şakalaşma
   ve kamera hareketi ele alınacak. Yeni sınıflar için eski negatifler bilinmeyen
   etiketli olabilir; re-annotation ihtiyacı raporlanacak.
4. Decode edilemeyen/bozuk dosya, boyut/timebase, missing label, invalid bbox,
   aynı hash duplicate ve yakın duplicate notları private audit tablosuna yazılacak.
   Hash duplicate, bağımsız sample sayılmaz; etiket uyumsuzluğu ayrıca incelenir.
5. Aynı video/frame türevi, actor/session/site/source ve originals/masked copies
   grupları korunacak. Bu WP split/canonical dönüşümü yapmaz; WP03 için audit girdisi üretir.
6. Olay adaylarında frame/clip/interval etiket ayrımı ve gerçek başlangıç/bitiş
   incelenecek. İnceleme bilimsel uygunluk/onay değildir; hata/unknown açık kaydedilir.

## Kullanıcının yapacağı manuel işlemler — şimdi ve sonraki izinli aşama

**Şimdi:** karar özetini danışmana sunup akademik kapsam/etik prosedürü ve kurum adına
imza yetkisini netleştirin. Sağlayıcı taslaklarının amaç/kimlik alanlarını inceleyebilirsiniz;
gönderim veya başvuru için ayrı açık talimat gerekir. Terminal/Drive/Colab işlemi zorunlu değil.

**İleride ayrı onay sonrası:** Drive hesabınızın kapasite ve paylaşım ayarlarını
kontrol edin; gerekiyorsa Yeni → Klasör ile private SafeVision alanı oluşturun,
Paylaş → Genel erişim → Kısıtlı ayarını doğrulayın. Link/ID/credential'ı public repo'ya
koymayın. Hesap/OAuth ekranlarını kullanıcı tamamlar; bugün mount yapmayın. Colab
runtime/region/cloud koşulları izinle uyumlu olmadan gerçek medya taşımayın.
Sonraki yetkili prompt private scratch/subset/hash/transfer doğrulama adımlarını
somutlaştıracak. Satın alma, GPU eğitimi, WP03/M2/model geliştirme bu kapsamda değildir.
