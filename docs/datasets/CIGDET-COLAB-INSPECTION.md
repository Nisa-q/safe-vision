# CigDet özel Colab inceleme kılavuzu

M1-WP02/03 devamı; kullanıcı Colab preflight PASS bildirdi. Gerçek arşiv incelemesi **NOT RUN**. [Politika önerisi](CIGDET-INSPECTION-POLICY-PROPOSAL.md)
manager tarafından dar CigDet kapsamı için kabul edildi; [gerçek kayıt](CIGDET-INSPECTION-AUTHORIZATION.md) ve [kurum/mahremiyet değerlendirmesi](CIGDET-INSTITUTION-PRIVACY-ASSESSMENT.md) ayrı tutuluyor. `training_ready=false`; SAM/model/weight/eğitim yok.

## Notebook'u açma ve güvenli kopya

[Colab'da pilot branch notebook'unu aç](https://colab.research.google.com/github/Nisa-q/safe-vision/blob/codex/m1-cigdet-inspection-pilot/ml/notebooks/02_cigdet_inspection_pilot.ipynb).
[GitHub kaynak notebook](https://github.com/Nisa-q/safe-vision/blob/codex/m1-cigdet-inspection-pilot/ml/notebooks/02_cigdet_inspection_pilot.ipynb).
Branch push edilmeden bağlantı çalışmaz; teslimde aynı draft PR üzerinden yayımlanır.

1. Google hesabınızla Colab'a giriş yapın, yalnız **size özel** kopyada çalışın.
   Runtime → Change runtime type → Python3 ve CPU/None seçin; ücretli runtime almayın.
2. Colab notebook ayarlarında kaydederken hücre çıktılarını çıkarma seçeneğini kullanın.
   Görüntüleri veya çalıştırılmış notebook'u GitHub'a yüklemeyin; paylaşım ayarı değiştirmeyin.
3. Hücre1 ve altındaki kaynak import hücresini sırayla çalıştırın. Python3.13/3.14,
   Pillow13.0.0 ve Colab'ın ipywidgets8 ortamı doğrulanır. Gerekirse yalnız küçük Pillow
   decoder paketi kurulur; ipywidgets8 yok/uyumsuzsa yalnız ipywidgets==8.1.9 kurulur ve
   **RESTART_REQUIRED** ile durur. Runtime → Restart session seçip hücre1’den yeniden başlayın; SafeVision runtime paketi/ML stack kurulmaz. Eski Pillow modülü
   bellekteyse notebook açık hata verir; runtime session yeniden başlatılıp hücre1 ile
   devam edilir, decoder sürümü varmış gibi raporlanmaz. Kod
   72979961e01507ebfa87ba18cdf86805e698c2cb commit'inden alınır; main'e fallback yok.

## Hücre2–4: Drive ve mevcut proje kapısı

4. Hücre2'yi siz başlatın ve Google Drive izin ekranını siz tamamlayın. Şifre/token
   yapıştırmayın. Agent sizin yerinize OAuth/mount çalıştırmadı. `force_remount=False`.
5. Hücre3 mevcut `SafeVision/` altında klasörleri otomatik oluşturur; tek tek klasör
   açmanız gerekmez. Var olan dosyaları overwrite etmez, paylaşım ayarına dokunmaz.
6. Hücre4 artık pinned registry'deki gerçek owner/manager kararıyla yalnız CigDet v1
   özel incelemesini doğrular. Beklenen çıktı **INTERNAL_REVIEW_PASS**, kurum etik
   durumu **UNDETERMINED**, training_ready=false. Bu dış kurul onayı/muafiyet değildir.
   Eksik/geri alınmış karar, prohibited permission, yanlış kapsam veya somut zorunlu
   engelde durur. İnceleme dışındaki eğitim/yayın/model hakları açılmaz.
   Eski private reviewed-registry.json yeni kararla uyuşmuyorsa fail-closed durur;
   dosyayı onaylı gösterecek boolean/örnek kayıt üretmeyin, manager'a tutarsızlığı bildirin.
7. Her hücre tekrarında kendi sonucu ve tüm bağlı alt aşamaların eski değerleri temizlenir.
   Setup/import hatasında da eski başarılı state kullanılamaz. Kaynak modülü bellekte
   başka checkout'tan kaldıysa session restart istenir. Hücre4'ü tekrar çalıştırdıktan
   sonra5-12 yeniden yürütülmelidir; eski rapor otomatik yeni geçerli kanıt sayılmaz.

## Gate PASS sonrası hücre5–10

7. [Resmî CigDet v1 sayfasını](https://data.mendeley.com/datasets/6hyrr8typ7/1)
   normal tarayıcınızda açın. **CigDet_dataset.zip** dosyasını geçici, Codex/Git/shared
   klasörü dışında bir yere siz indirin. Normal erişim de reddedilirse durun; proxy,
   token/cookie veya User-Agent taklidi kullanmayın. Bu yalnız CigDet v1 için açık
   kullanıcı aktarım istisnasıdır; ajan bilgisayarınızdaki arşive erişmez.
8. Drive web arayüzünde **özel MyDrive/SafeVision/incoming/** içine aynı dosya adıyla
   siz yükleyin. incoming hücre3 ile otomatik oluşur; upload bitmeden hücre5'i çalıştırmayın.
   Aynı isimde dosya varsa üzerine yazmayın/ikinci aynı isimli kopya oluşturmayın;
   mevcut dosyanın doğru ve tamamlanmış olduğunu kontrol edin. Drive yolunda tek
   CigDet_dataset.zip olmalı. Yayıncı33.1MB yuvarlanmış gösterir; kesin byte/hash bilinmiyor.
   Hücre5 varsayılan **manual_incoming** ile dosyayı Colab geçici alanına yeni kopyalar;
   kaynak dosya değişmez, ağdan arşiv talebi yoktur. Resmî API yolu yalnız açık seçimle
   korunur;403 sonrasında otomatik fallback/erişim aşma yapılmaz.
9. Sadece ZIP desteklenir. RAR/TAR/çoklu dosya veya farklı host/şema çıkarsa durur;
   yeniden adlandırma veya güvenlik limitini artırma yok. Gerçek arşiv türü/boyutu burada
   ölçülmedi. Limitler önerilmiş pilot tavanlarıdır:256MiB arşiv,16MiB/file,512MiB expanded,
   2500 üye,ratio100,20MP/image. Daha fazlası için ölçüm ve açık bütçe kararı gerekir.
10. Hücre6 SHA256 kaydını doğrular. Publisher SHA256 yoksa kaydedilen hash transfer
    tutarlılığıdır; bağımsız authenticity kanıtı diye sunulmaz. Hücre7 güvenli extraction,
    CRC/manifest ve doğrulanmış raw arşivin private Drive kopyasını oluşturur.
11. Hücre8 dosya yapısı/count, hücre9 YOLO annotation, hücre10 kalite/leakage özetini verir.
    557 toplam/446 train/111 test yalnız yayıncı beyanıdır; gerçek gözlemle karşılaştırılır.
    Eksik etiket unknown, boş etiket negatif adayıdır; verified negatives otomatik artmaz.

## Hücre11: görüntü ve annotation inceleme

12. İlk görünüm seed42 ile split/şüpheli/küçük/duplicate/pozitif-negatif-adayı strata'larından
    en çok30 farklı kaydı seçer. Eksik strata veya30'dan az örnek varsa sahte denge üretmez.
13. **Previous/Next** ile gezin; **Bounding boxes** aç/kapat, **Zoom** ile büyütün.
    **Split** train/test/unknown seçer. **Filter** small, negative_candidate, suspect veya
    duplicate örneklerini gösterir. Initial diverse30 seçeneği kapalıyken tüm kayıtlara geçilir.
    Küçük/negatif strata yoksa boş görünüm doğru sonuçtur.
14. Her örnekte correct / incorrect / suspicious seçip **Save separate review** kullanın.
    Her işaret yeni private review JSON'udur; raw annotation değişmez. Oturum tekrarında
    eski işaretler silinmez. Viewer önizlemesi2048px ile sınırlı; tam çözünürlük iddiası yok.
    Görsel onay, bbox doğruluğu ve tüm instance'ların kapsanması ayrı kontrol edilmelidir.
15. Otuz örneklik ilk audit tüm dataset kalite onayı değildir. Tüm görüntüler incelenmeden
    etiketlerin tamamen doğrulandığını veya gerçek negatif sayısını kesinleştirmeyin.

## Hücre12: rapor ve sonraki öneri

16. Hücre12 private aggregate raporunu üretir; sadece aggregate istenirse ayrı olarak
    `download_aggregate()` çağrılır. Ham payload indirilmez. Otomatik public yayın yok.
    Dosya adları/row refs/private yollar/previews/manual notlar summary'ye konmaz.
17. Private raporlar `reports/dataset_audits/cigdet-v1/<run-id>/` altında; raw arşiv
    `datasets/raw/cigdet-v1/1/<sha>/`, manifest `datasets/interim/.../<run-id>/` altındadır.
    Aynı raw arşiv varsa tür/boyut/SHA eşleşerek tekrar kullanılır; mismatch overwrite
    edilmez. Diğer aynı private rapor adları hata verir; yeni runtime/run-id kullanın.
18. Gerçek sonuç ve manual audit geldikten sonra bbox düzeltmesi, negatif/hard-negative
    bütçesi, offline SAM için bbox uygunluğu ve küçük nesne/çeşitlilik önerileri hazırlanır.
    Şu anda bu sorular **NOT RUN / yetersiz kanıt**. CigDet, Smoker Detection Smoking
    alt kümesinden türemiştir; parent kaynak gelecekte kullanılırsa çapraz dedup gerekir.

Drive klasör organizasyonu [ayrı planda](PRIVATE-DRIVE-ORGANIZATION-PLAN.md).
Notebook kaynağı üç onaylı notebook envanterine eklendi; eski M0/WP02 kanıtları korunur.

## Class0 ve kurum kapsamı için güncel sınır

Class0 tek başına sigara kanıtı değildir. Araç gerçek classes.txt/obj.names veya
desteklenen names metadata'sını ve gözlenen annotation ID'lerini doğrular. Metadata
yoksa UNVERIFIED, çelişkide CONFLICT; cigarette_instances=null. Sigara sayısı ancak
VERIFIED mapping ile geçerli etiketlenmiş instance sayısıdır, tüm nesne completeness
onayı değildir. Generic bbox incelemesi mapping bilinmezken de mümkündür.

Sahip bilgisi: KBÜ Yazılım Mühendisliği4.sınıf bitirme projesi;2209-A başvuru hazırlığı
var, aktif destek kesinleşmedi; kişisel Google hesabı. Kişisel/private hesap kurumsal
uyumluluk veya veri yerleşimi garantisi değildir. Tanımlanabilir/hassas içerik veya
somut üniversite/TÜBİTAK/KVKK engeli ortaya çıkarsa ilgili işlemi durdurun; görselleri
Colab AI/chat'e veya public notebook'a göndermeyin, kimliklendirme yapmayın.

## STOP ve aktarım kanıtı

Hücreler hata metni, özel yol, URL parametresi veya içerik basmaz; sabit kategori verir:
INPUT_MISSING yüklemeyi tamamlayın; INPUT_TYPE link/özel dosya kabul edilmez;
SIZE_LIMIT boş veya tavan dışı dosya; SOURCE_CHANGED aktarım sırasında değişmiş dosya;
ARCHIVE_INVALID geçersiz ZIP/CRC; SCOPE_REVIEW güncel kayıt/izin gerekli;
FILESYSTEM_IO kota/erişim; VALIDATION_FAILED güvenli yol/bütünlük/çıkarma reddi;
PREREQUISITE_NOT_READY önceki PASS eksik. Hatalı/aşırı arşivi yeniden adlandırmayın,
limitleri artırmayın; yalnız kategori ve aggregate sonuçla manager'a bildirin.

Hücre7 özel receipt: kaynak sayfa/sürüm/ad, kullanıcı beyanına dayanan browser→Drive
aktarım yöntemi, gerçek boyut ve yerel SHA256 içerir. Yayıncı doğrulaması değildir.
Ham ZIP, manifestteki özel yollar veya görüntüleri GitHub/sohbete göndermeyin.
Geçici yerel kopyanın saklama süresini pilot ihtiyacıyla sınırlayın; ajan silme yapmaz.
KurumUNDETERMINED ve training_ready=false kalır. Model/SAM/eğitim başlatmayın.
