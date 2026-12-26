# M1-WP01 — Kullanıcı/danışman karar özeti

## Latest WP03 user clarification

Cigarette object segmentation/inpainting; fight event skip evaluation. No claim to
hide entire smoking behavior. Publication strategy undecided; prefer modular
adapters preserving commercial options. Models PROPOSED only.
[Preferences and external checklist](M1-WP03-RIGHTS-AND-RESEARCH-DECISIONS.md).


**Güncel kullanıcı kararı:** araştırma yaş grubu7–12, ilk nesne sigara, ilk olay
fiziksel şiddet/kavga. CigDet birincil nesne adayı; UBI-Fights ve VID olay adayları.
Bu tercihler kullanıcı tarafından onaylandı; nihai dataset/taxonomy, akademik danışman,
sağlayıcı hakları veya etik onayı değildir. Danışman ve sağlayıcı/kurum kararları PENDING.
M1-WP01 teknik kapsamı bağımsız manager tarafından ACCEPTED; bütünsel paket PARTIAL.
Şu anda dataset/annotation payload indirme/görme, Drive, satın alma veya eğitim yok.

## Kullanıcının onayladığı araştırma yönü ve bekleyen kapılar

| Öneri | Teknik avantaj | Sınır / ek kanıt | Karar sahibi |
|---|---|---|---|
| Kullanıcı ONAYLI: araştırma yaş aralığı7–12 | Tek araştırma profili politika değerlendirmesini daraltır | Danışman/yaş-bağlam kriterleri PENDING; klinik uygunluk veya RTÜK eşlemesi değil | Kullanıcı tercihi kaydedildi; danışman değerlendirmesi bekliyor |
| Kullanıcı ONAYLI: ilk nesne sigara; CigDet birincil aday | Localization bbox etiketli aday | Nihai dataset, negatif/consent/source hakları PENDING; person-smoking etiketi cigarette box değil; REMOVE için maske gerekir | Kullanıcı yönü kaydedildi; danışman ve sağlayıcı hakları bekliyor |
| Kullanıcı ONAYLI: ilk olay fiziksel şiddet/kavga; UBI-Fights ve VID aday | UBI frame labels; VID canlandırılmış alternatif | Nihai dataset, izin/consent/secondary processing ve event sınırları PENDING; spor/şakalaşma zor negatif | Kullanıcı yönü kaydedildi; danışman ve sağlayıcı/kurum onayı bekliyor |
| Tarihsel alternatif: frightening-scene localization | LIRIS2018 begin/end fear annotation | Seçilen ilk olay değil; ileride kapsam kararı olmadan eklenmez; EULA/per-film hakları açık | Yeni kullanıcı/danışman kararı gerekir |
| Nötr/sentetik teknik baseline | Pipeline testinde hassas medya gerektirmez | Harm detection başarısı veya psikolojik etki kanıtı değil | Mevcut test kapsamı; yeni media ayrıca izinli |

İlk olay araştırma yönü fiziksel şiddet/kavga olarak seçildi; fear ek görev değildir.
Nihai dataset/taxonomy ve akademik kapsam kararı **M1-WP04**, izinli veri
incelemesinden sonra. Şimdiki seçim yalnız pilot araştırma yönüdür, canonical class
ID, detector/model ailesi veya koruma politikası onayı değildir.

## Kim neyi onaylayabilir?

1. **Kullanıcı:** Araştırma yönünü, kişisel kaynak kullanımını ve gelecekteki ayrı iş
paketini yetkilendirebilir; üçüncü taraf media haklarını bu onayla veremez.
2. **Hak sahibi/sağlayıcı:** Kendi yetkisi dahilinde retrieval/inspection, private cloud,
academic training/evaluation, metrics vs media publication, derived-model use/distribution
ve raw-media redistribution koşullarını açıklamalıdır. Public URL veya code license yetmez.
3. **Kurum/danışman/etik süreç:** Proje amacını, secondary consent/privacy/review protocol
ve kurum adına taahhüt yetkisini değerlendirir. Dataset yazarının ethics beyanı bizim
kurum kararımız değildir. LIRIS EULA yetkili akademik imza koşulu içerir; kullanıcı tek
başına yetkili imzacı sayılmaz. Burada hiçbir belge imzalanmadı/gönderilmedi.

No child participants önerilir; çalışma içerik/model/teknik deney düzeyinde kalır.
Çocuk katılımcı deneyi, psikolojik efficacy veya klinik koruma iddiası yok.
Hassas/yaşı belirsiz intimate veri ve CSAM toplanmaz; consent/privacy çözümsüz medya
getirilmez. Bu sınırlar yeni kapsam/kurum onayı olmadan genişletilmez.

## Sınırlı onay nasıl okunacak?

Örneğin gelecekte izinli **retrieval_inspection** kararı yalnız retrieval+inspection
kapsar. **private_cloud_pilot**, bunlara cloud_storage+cloud_processing ekler.
Raw redistribution yasak kalabilir; bunun kapsam dışında oluşu pilotu tek başına
engellemez. Buna karşılık gerekli retrieval/cloud hakkı unknown/prohibited veya license
koşulu unresolved ise ilgili kapsam geçemez. Training, metrics/media publication ve
model dağıtımı ayrı onay ister. Bu örnek bir gerçek izin değildir;17 adayda hiçbir
human grant oluşturulmadı. WP01’de izin kaydı olsa bile data lifecycle ilerlemez.

## Kullanıcının Yapması Gereken Manuel İşlemler

- Onayladığınız yaş/nesne/olay yönünü danışmanla değerlendirin; kullanıcı tercihi
yeniden onay beklemiyor. Akademik kapsam, nihai taxonomy, hak ve etik kapıları PENDING.
- Gerekli görülürse [sağlayıcı taslaklarını](PROVIDER-INQUIRY-DRAFTS.md) kişi/kurum ve
amaç açısından gözden geçirin. Bunlar gönderilmedi; göndermek için ayrı talimat gerekir.
- Kurumun etik/izin ve imza yetkisini netleştirin. Şimdilik indirme, account/mount,
satın alma veya EULA imzalama yapmanız gerekmiyor. Sonraki prompt bağımsız review sonrası.
