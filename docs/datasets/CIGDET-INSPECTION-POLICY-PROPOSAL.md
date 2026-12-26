# CigDet sınırlı inceleme — manager politika karar önerisi

Status: **ACCEPTED / IMPLEMENTED only for the recorded CigDet private inspection scope**.
Current manager decision: [authority record](CIGDET-INSPECTION-AUTHORIZATION.md),
[concrete institution/privacy review](CIGDET-INSTITUTION-PRIVACY-ASSESSMENT.md).
External institution ethics remains UNDETERMINED; no approval/exemption invented.

The text below records the original proposal; its NOT APPLIED/future-decision wording
is historical and superseded by the implemented scoped decision above.

Historical status: **PROPOSED / NOT APPLIED**. M1-WP02/03 altında gerçek inceleme hazırlığı;
yeni sentetik paket veya M1-WP04 değildir. Mevcut ADR008/registry hard gate değiştirilmedi.

## Birbirinin yerine geçmeyen dört kayıt

| Konu | Gerçek durum | Anlamı |
|---|---|---|
| Lisans | [Resmî CigDet v1](https://data.mendeley.com/datasets/6hyrr8typ7/1), DOI10.17632/6hyrr8typ7.1, CC BY4.0 doğrulandı | Lisans verenin yetkisindeki çoğaltma/uyarlama hakları için yeniden sağlayıcı izni istenmez; atıf/koşullar korunur |
| Proje sahibi yetkisi | Kullanıcı bu oturumda sınırlı, özel, akademik CigDet incelemesini açıkça yetkilendirdi | CPU Colab, özel Drive, kalite/annotation incelemesi; eğitim/model/yayın onayı değil |
| Kurum/etik gerekliliği | Danışman/kurum etik kararı veya muafiyet belgesi YOK; kurum ve uygulanacak politika belirtilmedi | Zorunlu dış kurul şartı kanıtlanmadı; muafiyet veya onay varmış gibi yazılamaz |
| Proje içi kontrol | ADR008, dataset_rights.py ve scoped registry preflight, onaylı insan etik kaydını dört operasyon için hard gate yapıyor | Bu mevcut engel proje politikasıdır; tek başına kanuni/kurumsal zorunluluk kanıtı değildir |

[CC BY4](https://creativecommons.org/licenses/by/4.0/) kullanım serbestilerini atıf
şartlarıyla tanır; privacy/publicity/moral rights gibi lisans dışı hakları garanti etmez.
Bu ayrı risk incelemesidir, her public veri seti için otomatik ek sağlayıcı izin şartı değildir.
Mevcut registry'de CigDet retrieval/cloud_storage conditional, inspection/cloud_processing
unknown; decisions boş ve ethics pending. Agent bunları approved yapmadı. Sahip
operasyon yetkisini bir etik kurul kararı, kişi rızası veya kaynak sahipliği kanıtı saymadı.

## Dış zorunluluk hakkında değerlendirme

Bu projede bu sınırlı pilot için zorunlu etik kurul kararına dayanak olan belirli bir
kurum yönergesi gösterilmedi. Dolayısıyla “etik kurul onayı kesin zorunlu” denemez.
Kamuya açıklık tek başına her kurum/ülkede otomatik muafiyet de değildir. Örneğin
[HHS/OHRP karar şemaları](https://www.hhs.gov/ohrp/regulations-and-policy/decision-charts-2018/index.html)
kendi ABD düzenlemesi kapsamında secondary-research/exemption ayrımını yapar ve başka
kurum koşullarını kapsamadığını belirtir; bu kaynak SafeVision için muafiyet kararı
veya Türkiye'de uygulanacak kural değildir. Kurum politikası bilinmeden dış şart uydurulmaz.

## Manager'a sunulan kapsam bazlı değişiklik

1. CC BY4 ile zaten verilen hakları tekrar sağlayıcı imzasına bağlama. Lisans sürümü,
   kaynak/atıf ve varsa açık sınırlamalar kaydedilsin; üçüncü taraf riskleri ayrı kalsın.
2. Bu public, önceden yayımlanmış veri için yalnız retrieval/inspection/private cloud
   kapsamını değerlendiren **proje içi sınırlı risk-review** kararı tanımlansın. Bu karar
   “IRB approved/exempt” olarak adlandırılmasın; training/evaluation/media/model dağıtımı
   veya başka adaylara genişlemesin. Sahip yetkisi, manager kararı ve dayanak ayrı alanlar olsun.
3. Kurumsal gereklilik confirmed-required / confirmed-not-required / undetermined olarak
   ayrı kaydedilsin. Gerçek bir zorunluluk varsa somut politika/kapsam referansı istenilsin;
   yalnız “belge yok” gerekçesiyle yeni bir dış izin zorunluluğu üretilmesin.
4. Manager bu dar risk-review yolunu kabul ederse ADR008/schema/registry ve negatif
   testleri ayrı, küçük ve izlenebilir düzeltmeyle güncellensin. Geçmiş kararlar silinmesin;
   mevcut gerçek registry'ye bu öneriyle sahte approved etik kaydı eklenmesin.
5. Belirgin hak/mahremiyet/sensitif içerik şüphesi çıkarsa ilgili öğe özel quarantine'de
   durdurulsun. Yeni kişi tanımlama, yüz tanıma, reidentification veya hassas içerik toplama yok.

**Bu teslimde politika değişmedi.** Notebook hücre4 mevcut iç kapıda durur. İstenen
manager kararı, bu sınırlı pilot için proje içi risk-review yolunun kabulü veya somut
kurumsal dayanakla ek karar gereğinin belirlenmesidir. Yeni sağlayıcı mesajı gönderilmez.
