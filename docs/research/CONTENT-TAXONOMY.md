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
