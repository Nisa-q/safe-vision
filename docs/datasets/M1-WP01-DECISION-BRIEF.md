# M1-WP01 — Kullanıcı/danışman karar özeti

2026-12-11. **Bunlar proje yöneticisi önerileridir; alınmış kullanıcı kararları değil.**
M1-WP01 PARTIAL, PR49 açık. Aşağıdaki tüm seçim ve izin kararları PENDING.
Şu anda dataset/annotation payload indirme/görme, Drive, satın alma veya eğitim yok.

## Önerilen sınırlı başlangıç

| Öneri | Teknik avantaj | Sınır / ek kanıt | Karar sahibi |
|---|---|---|---|
| Araştırma yaş aralığı7–12 | Tek araştırma profili politika değerlendirmesini daraltır | Resmî klinik uygunluk veya RTÜK eşlemesi değil; yaş/bağlam kriterleri açıkça yazılmalı | Kullanıcı + akademik danışman |
| İlk nesne: cigarette detection | CigDet v1 küçük, localization bbox etiketi var | Negative/consent/source hakları açık; person-smoking etiketi cigarette box değil; REMOVE için gerçek maske gerekir | Kullanıcı/danışman kategori; sağlayıcı haklar |
| İlk sahne: physical violence | UBI frame labels; VID canlandırılmış alternatif | İzin/consent/secondary processing ve gerçek event sınırları doğrulanmalı; spor/şakalaşma zor negatif | Kullanıcı/danışman scope; sağlayıcı/kurum izin |
| Alternatif: frightening-scene localization | LIRIS2018 begin/end fear annotation | Subjektif/yaşa bağlı affect; koleksiyon EULA + her film lisansı; cloud/model hakkı açık | Kullanıcı/danışman tercih; kurum yetkilisi ve sağlayıcı |
| Nötr/sentetik teknik baseline | Pipeline testinde hassas medya gerektirmez | Harm detection başarısı veya psikolojik etki kanıtı değil | Mevcut test kapsamı; yeni media ayrıca izinli |

İlk scene için violence **veya** fear seçeneği değerlendirilsin; iki ayrı büyük görev
kendiliğinden scope’a eklenmesin. Nihai kategori kararı **M1-WP04**, izinli veri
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

- Bu özeti danışmanla değerlendirip yaş/nesne/sahne önerilerine cevap verin; otomatik
kabul veya varsayılan onay yok. Kararlar PENDING kalabilir.
- Gerekli görülürse [sağlayıcı taslaklarını](PROVIDER-INQUIRY-DRAFTS.md) kişi/kurum ve
amaç açısından gözden geçirin. Bunlar gönderilmedi; göndermek için ayrı talimat gerekir.
- Kurumun etik/izin ve imza yetkisini netleştirin. Şimdilik indirme, account/mount,
satın alma veya EULA imzalama yapmanız gerekmiyor. Sonraki prompt bağımsız review sonrası.
