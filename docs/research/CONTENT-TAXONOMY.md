# İçerik taksonomisi — adaylar, kesin sınıflar değil

Zararın bilimsel dayanağı → yaş ve bağlam → müdahale tipi → veri/etik → model ve performans. Bir kategoriye düşük teknik öncelik verilmesi zarar derecesinin düşük olduğu anlamına gelmez. Çocukların gelişimsel özellikleri, maruz kalma süresi/sıklığı, bağlam ve yaş farklılıkları dikkate alınır. RTÜK Akıllı İşaretler (genel/7+/13+/18+), YouTube Kids (0–4/5–8/9–12), UNICEF, WHO, OECD, AAP, Ofcom başlangıç referansları; 7–12 yaş önerisi kesin değil. M1'de danışmanla hedef yaş ve politika doğrulanır. Ebeveyn profili UI P2, çekirdek politika tek doğrulanmış profil ile başlar.

| Kategori | Potansiyel risk / bağlam | Müdahale adayı | Veri durumu |
|---|---|---|---|
| Sigara/puro | tütün kullanımının normalleşmesi; eğitim vs özendirme | REMOVE/BLOCK | CigDet vb. |
| Elektronik sigara/nargile | nikotin özendirme, ayırt edici nesne | REMOVE/BLOCK | Roboflow adayları |
| Alkol | kullanımın normalleşmesi; şişe tek başına kanıt değil | REMOVE/SKIP | BeerBB/Open Images |
| Silah/kesici alet | bağlama bağlı korku/şiddet; mutfak, oyuncak negatif | REMOVE/SKIP/BLOCK | Open Images/şiddet veri |
| Fiziksel şiddet/kavga | korku, taklit, duyarsızlaşma; spor/şakalaşma ayrımı | SKIP/BLOCK | VID/UBI/XD |
| Kan/yaralanma | korku, bağlam tıbbi/eğitsel olabilir | SKIP/BLOCK, mask uygunsa REMOVE | VSD/SVAD |
| Korkutucu sahne | kaygı/uyku, yaşa çok bağımlı | SKIP/BLOCK | LIRIS/MOB |
| Hayvana şiddet/kazalar | korku, rahatsız edici olay | SKIP/BLOCK | SVAD |
| Çıplaklık/cinsel içerik | yaşa ve bağlama uygun olmayan içerik; tıp/sanat ayrımı | SKIP/BLOCK, güvenilir maske varsa REMOVE | hassas/etik gate; hazır model adayı |
| Uyuşturucu kullanımı | özendirme, araç tek başına kanıt değil | SKIP/BLOCK | MCD/Harmful Contents sınırlı |
| Kumar/bahis reklamı | normalleşme, reklam vs haber | REMOVE (logo/OCR)/BLOCK | SMVL/BetXplain dolaylı |
| Tehlikeli meydan okumalar | taklit kaynaklı yaralanma | SKIP/BLOCK | KidRisk vb. sınırlı |
| Kendine zarar verme özendirme | yüksek hassasiyet ve bağlam | SKIP/BLOCK | erişim/etik engelli, ileri aşama |
| Zorbalık | aşağılama/şiddet, dil ve eylem bağlamı | SKIP/BLOCK | format ve bağlam sorunu |
| Küfür/hakaret/nefret/ayrımcılık | dil ve bağlam | ses/metin, P3 | ayrı araştırma |
| Zararlı beden algısı/yeme bozukluğu, yanıltıcı sağlık bilgisi | çoklu modal anlam ve bağlam | P3, görsel kaldırma yetersiz | ayrı araştırma |
| Zararlı ürün reklamı/sağlıksız gıda | ürün pazarlama bağlamı | OCR/logo P2 | genel logo kaynakları |

Canonical taxonomy version and stable class IDs only after audit, mapping source labels to canonical class/unknown/ignore. Never collapse cigarette smoker/person to cigarette bbox; bottle != alcohol; weapon != violence. Detection, policy and annotation independently versioned. High risk uncertain -> block, not raw pass. Scope first one localized object and one scene, not all above. Criteria [05](../05-DATA-STRATEGY.md).

## M1-WP01 taksonomi taslağı — 2026-12-11

Bu ID’ler **proposal IDs**, canonical class index veya final age policy değildir.
Source label → visual observation → context/age policy → intervention ayrı katmanlar.
[Audit](../datasets/M1-WP01-AUDIT.md) bbox/mask/clip/interval uygunluğunu ayırır.
[RTÜK resmî Akıllı İşaretler](https://www.rtukisaretler.gov.tr/content?id=1)
genel/7/13/18 yaş grupları ve şiddet/korku/cinsellik içerik uyarıları kullanır; bunlar
otomatik detector class’ı veya SafeVision yaş aralığı onayı değildir. Hedef yaş açık.

| Proposal ID | Gözlem / label gap | Zor negatif/bağlam | Önerilen ilk deney / gate |
|---|---|---|---|
| object.tobacco | Cigarette/vape bbox; smoker/person bbox doğrudan eşlenmez. REMOVE için gerçek pixel mask eklenmeli | Kalem/pipet/parmak, oyuncak, küçük/örtülü nesne, eğitim vs özendirme | CigDet şartlı bbox pilot; tütün final seçilmiş değil; rights/yaş/etik + sample audit |
| object.alcohol_container | Beer bottle bbox bir container gözlemi; içeriği/alkol kullanımını kanıtlamaz | Su/meşrubat, boş/alkolsüz şişe, mutfak/marka bağlamı | BeerBB alternatif; negatives ve mask etiketi ek maliyet |
| object.neutral | İzinli nötr object/mask, sınıf policy’den bağımsız | Karmaşık arka plan/occlusion | COCO/DAVIS veya izinli sentetik baseline; harmful efficacy iddiası yok |
| scene.violence | Klip etiketi video-level weak supervision olabilir; güvenli SKIP için exact event end gerekir | Spor/dans/şakalaşma/kurtarma, kurgu/canlandırma vs gerçek olay | UBI frame-label veya VID staged clip koşullu; MOB/XD clip label interval yerine geçmez |
| scene.fear | Öznel affect ve yaş/bağlam farklı; per-second/interval annotation gerek | Sürpriz/komedi/gerilim/karanlık tek başına zararlı değil | LIRIS MediaEval2018 fear interval ayrı alternatif; yaş etkisi klinik/psikolojik ölçüm değil |
| scene.harm_unspecified | MOB/VidHarm geniş malicious/age etiketleri | Dil/müzik/animasyon farklılıkları; site yaşı model sınıfı değil | Clip-domain araştırması; tam event localization için ek annotation |

LIRIS [resmî collection](https://liris-accede.ec-lyon.fr/database.php)2018 fear için
44 development/12 test film ve event begin/end bildirir; per-film CC BY/SA/NC
hakları değişir. Conditional temporal-fear alternative olarak metadata registry’ye kaydedildi;
actual sizes/file access/quality ve project ethics unverified.
İlk scene tercihi violence vs fear kullanıcı/danışman kararıdır; iki kategori birden
ilk scope’a eklenmez. Multiclass uzatma proposal mapping ile mümkün, model class ID
sırası M1-WP04/canonical freeze sonrası sürümlenir.

Kan/yaralanma, hayvana şiddet/kaza, silah/knife ve tıbbi/eğitsel bağlam ek etik/etiket
incelemesi ister. Bbox’ı doldurulmuş dikdörtgen gerçek object mask ground truth değildir;
mask quality/temporal consistency ölçülmeden removal uygunluğu iddia edilmez.
Intimate/cinsel içerik, yaşı belirsiz materyal, kendine zarar verme ve consent/privacy
çözülmemiş media ilk deneyden dışlanır; CSAM hiçbir koşulda toplanmaz. Reklam/logo/OCR,
audio/nefretsöylemi, bullying/tehlikeli challenge P2/P3 veya ayrı inceleme olarak deferred.
Hiçbir kategori doğrudan çocuk güvenliği garantisi veya otomatik yaş kararı üretmez.
