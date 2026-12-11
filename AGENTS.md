# SafeVision ajan çalışma sözleşmesi

## Yetki ve başlangıç

Yalnız verilen sonuç odaklı iş paketini test edilmiş teslim olarak tamamla; sonraki
paketi başlatma. Teknik implementasyon, bağımsız manager kabulü, merge ve milestone
kapanışı ayrı durumlardır. Kullanıcının son kararı ve güvenlik/etik sınırlar önceliklidir.
README, CURRENT-STATE, ROADMAP, ilgili milestone/REQ/ADR ve gerçek dosyaları oku;
branch/status/son commit/remote/test durumuyla karşılaştır. Çelişkiyi raporla.
Kullanıcı değişikliklerini koru; izinsiz reset/stash/silme yapma.

Public yayın, ücret, veri/weight indirme, Drive erişimi/upload, izin değişikliği,
secret, merge veya tag/release yalnız ilgili mevcut yetkiyle yapılır. Yetki yoksa
bağımsız güvenli işi bitir, blocker bildir. Main’e doğrudan/force push, bypass,
test gizleme ve sahte başarı yasak; remote/CI yokken varmış gibi raporlama.

## Projeye özel mühendislik ve veri sınırları

Pragmatik SOLID/KISS/YAGNI/DRY; soyutlama yalnız test/model değiştirme/değişken sınır
için. Tek Python dağıtımı + bağımsız TS eklenti, eğitim runtime’a zorunlu dependency
olmaz. Gereksiz microservice/Kubernetes/DI/database/frontend framework ekleme.
Önemli karar/değişiklik ADR ve gerekçeyle; model kararları gerçek deney kanıtıyla.

Veri/annotation/code/weight/derived-model hakları ayrı hard gate; public URL onay
sayılmaz. Hassas/yaşı belirsiz intimate/izinsiz içerik ve CSAM toplanmaz. İzinli
sentetik fixture kullan; public CI private media/Drive/GPU/secret gerektirmesin.
Büyük veri arşivleri kişisel bilgisayara indirilmez. İleride onaylı ingestion yönü:
resmî kaynak → remote CPU/cloud geçici alan → doğrulanmış staging → private Drive;
her aşama hak/etik/kullanıcı iznine bağlı. M1-WP01 yalnız metadata; hiçbir veri/weight
retrieval veya Drive mount yetkisi vermez. Windows güvenlik politikaları aşılmaz.

## Uygulama, doğrulama ve teslim

1. Paket ID/kapsam/DoD/REQ/bağımlılık ve issue’yu belirle; yetkili feature branch’te en küçük tamamlanmış çözümü uygula. İlgisiz refactor/boş iskelet yok.
2. Değişikliğe uygun lint/format/type/unit/integration/contract/E2E/build kontrollerini çalıştır, hataları gider; atlananları nedenleriyle kaydet. Performans işinde aynı koşullu baseline, gerçek ölçüm ve artifact sürümü gerekir.
3. Aynı PR’da CHANGELOG/CURRENT-STATE/ROADMAP/ilgili rapor/ADR’yi gerçek durumla güncelle; tarihsel raporları koru. Yeni dependency gerekçesi/lisansı/lockfile, sürüm/manifest uyumu ve diff/privacy denetimi zorunlu.
4. Yetki kapsamında anlamlı commit/PR ve exact latest-head CI kanıtını doğrula; mevcut branch rules korunur. Tek geliştirici için zorunlu kendi kendine ikinci onay kuralı ekleme.
5. Kabul kriterlerini PASS/FAIL/NOT RUN/PENDING ve kanıtla raporla. Eksik dış gate varsa PARTIAL/BLOCKED; milestone ancak tüm exit gate ve gerekli kabul/gerçek kapanış doğrulandıysa kapalıdır. Sonraki prompt manager’dan gelir.

## Opsiyonel yerel metodoloji

Kullanıcının sağladığı `PROJECT-DEVELOPMENT-METHODOLOGY.md` varsa genel yönetim,
öğrenme ve bağımsız review yaklaşımı için okunabilir. Bu yerel, opsiyonel dosyadır;
clean checkout’ta yokluğu blocker değildir, indirilmez/oluşturulmaz ve izinsiz
rewrite/commit/publish edilmez. AGENTS tek başına çalışabilir. Genel mentorluk ve
proje rolleri burada tekrar edilmez; yetki/güvenlik/kanıt/kabul kapıları runtime’da
kaybolmaması için kısa olarak tutulur. Sorumluluk eşlemesi docs/DEVELOPMENT-GOVERNANCE.md.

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
