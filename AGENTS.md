# Ajan çalışma sözleşmesi

## Amaç ve yetki

Bu proje kullanıcı ve proje yöneticisi rolündeki asistan tarafından milestone bazlı yürütülür. Ajan, kendisine verilen **tek, sonuç odaklı iş paketini** baştan sona gerçekleştirir; kendiliğinden sonraki pakete geçmez. Kullanıcı küçük adım adım promptlar değil, her çalışmada test edilmiş anlamlı bir teslim ister. Plan belgeleri hedefi gösterir, mevcut implementasyonu değil. Başlangıç promptu ayrıca verilecektir.

İlk olarak README, bu dosya, `docs/CURRENT-STATE.md`, `docs/08-ROADMAP.md`, ilgili milestone belgesi, ilişkili ADR ve gereksinimleri oku. Git durumunu, branch'i, son commit'i ve gerçek dosyaları incele; belgelerdeki iddiaları uygulamayla karşılaştır. Kullanıcı değişikliklerini koru. Çelişki varsa raporla; son kullanıcı kararı ve güvenlik/etik sınırlar önceliklidir. Geri döndürülemez, maliyetli veya dış sistemlerde etkili adımları (public repo açma/yayın, ücretli kaynak, veri indirme/Drive upload, izin değişikliği, tag/release, secret) ancak ilgili yetki ve izin mevcutsa uygula; aksi durumda güvenli yerel işi bitir ve açık blocker raporla.

## Mühendislik ilkeleri

Pragmatik SOLID, KISS, YAGNI, DRY, separation of concerns, gevşek bağlılık ve yüksek modül içi bütünlük. Abstraction yalnızca test edilebilirlik, model değiştirme veya gerçekten değişken bir sınır için. Mikroservis, Kubernetes, ağır DI, veritabanı, dağıtık eğitim altyapısı, frontend framework, ayrı Python dağıtımları sırf profesyonel görünsün diye eklenmez. Tek Python dağıtımı + bağımsız TS eklenti; eğitim bağımlılıkları runtime'a zorunlu yüklenmez. Model kararları deney verisiyle alınır. Gerekirse taslağı iyileştir; önemli değişiklik için ADR ve kullanıcıya gerekçe.

## Paket çalışma akışı

1. İş paketinin ID'sini, kapsamını, DoD ve bağımlılıklarını belirle. `git status` ve mevcut testleri kontrol et. İlgili issue varsa ilişkilendir; feature branch aç (izin ve repo varsa). Başlangıçta remote yoksa yerel planla ilerle, push yapıldığı iddiasında bulunma.
2. En küçük ama tamamlanmış dikey çözümü uygula. İlgisiz refactor, özellik ve toplu dosya iskeleti oluşturma. Güvenli fixture ve fake adapter kullan; public CI gerçek hassas veri veya özel Drive istememeli.
3. Uygulanabilir lint, format, type, unit, integration, contract ve E2E testlerini çalıştır. Hataları gider. Atlanan testleri ve nedenlerini açıkça kaydet. Performans işinde baseline ile aynı koşullarda ölçüm yap. Ağ veya GPU erişimin yoksa uydurma çıktı üretme.
4. Aynı değişiklikte ilgili dokümanları güncelle. CHANGELOG'a anlamlı kullanıcı/geliştirici değişikliği; CURRENT-STATE'e gerçek durum; ROADMAP'e paket durumu; ADR'ye önemli karar; test/deney raporuna kanıt. Milestone kapanışını yalnızca bütün kabul kriterleri sağlandığında yap.
5. Değişiklik diff'ini ve gizli/hassas veri sızıntısını incele. İzin varsa commit/PR aç, CI durumunu kontrol et. Main'e doğrudan push, force push, geniş kapsamlı silme, test gizleme veya sahte başarı yasak. Tek geliştirici için kendi kendine zorunlu onay kuralı konmaz.
6. Son raporu kullanıcıya sun; sonraki promptu proje yöneticisi hazırlayacaktır. Ajan kendi iş paketini kapatabilir ancak sonraki pakete başlamaz.

## Definition of Done (özet)

- Paket kapsamındaki çıktılar var ve kabul kriterleri kanıtlanmış; ilgili REQ kimlikleri bağlanmış.
- Uygun testler çalışmış; bilinen kırık test veya kritik güvenlik açığı saklanmamış. Atlananlar ayrı kayıtlı.
- Yeni bağımlılıklar gerekçeli, lisansları kontrol edilmiş, lockfile güncel; gizli bilgi ve ham veri Git'te yok.
- İlgili belgeler güncel, komutlar gerçek, metrikler gerçek ölçümler. Sürüm/manifest uyumu korunmuş.
- Blocker varsa `BLOCKED` veya `PARTIAL` statüsü; tamamlanmış sayılmaz. Milestone kapanışı ayrı denetimdir.

## Ajan son raporu (zorunlu)

```markdown
# Work package report — Mx-WPxx
- Status: COMPLETE | PARTIAL | BLOCKED
- Scope / requirements:
- Branch / commit / PR / CI: (gerçek ref, yoksa N/A)
- Implemented outputs:
- Changed files (önemli olanlar ve gerekçeleri):
- Commands and test results (komut, exit code, özet):
- Acceptance criteria: PASS / FAIL / NOT RUN + kanıt
- Data/model/benchmark versions and artifact paths (gizli kimlik yok):
- Documentation updates:
- Decisions and deviations / ADR:
- Security, privacy, licensing checks:
- Blockers, known limitations, unresolved risks:
- Recommended next package (başlatılmadı):
```

Bir sonucu ölçmeden sayı yazma; veri setini indirmeden onaylama; public link veya GitHub işlem sonucu uydurma. Gerekirse logun kişisel/veri içeren kısımlarını redakte et. İngilizce kod, sembol, config anahtarı, commit/PR başlığı tercih edilir; dokümantasyon ve kullanıcı raporu Türkçe olabilir. Döküman dilinde tutarlılık önemlidir.
