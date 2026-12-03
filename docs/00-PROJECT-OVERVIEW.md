# 00 — Proje kapsamı ve charter

## Amaç

Yaşa uygun olmayan görsel içerikleri tespit et, mümkünse görüntünün bütünlüğünü koruyarak kaldır, güvenilir kaldırılamayan içeriği engelle veya zaman sınırları doğrulanabiliyorsa atla. Kullanıcının açtığı çevrim içi videoda çalışabilen tarayıcı prototipi. Ana araştırma katkısı model icadı değil, doğal tamamlama ile uyarlanabilir müdahale, zamansal tutarlılık ve kullanım/performance trade-off'larının deneysel incelenmesi.

## Kaynak ve karar ayrımı

TÜBİTAK yöntem metni §§2.1–2.8: görüntü sınıflandırma, nesne tespiti, bölütleme; transfer öğrenme/ince ayar; başlangıçta sigara ve çıplaklık *değerlendirilir*; farklı kategori eklenebilir; görüntü/video inpainting (LaMa, ProPainter araştırma adayları), video bütünlüğü, tarayıcı erişimi, ses-görüntü uyumu, CPU/GPU ölçümü, güvenilir kaldırılamayan içeriği göstermeme alternatifleri. Sahne atlama metinde açık isimle taahhüt edilmemiştir, kullanıcı tarafından araştırmaya dahil edilmiştir. Başvuru metnini değiştirme; kapsam önemli değişirse danışmanla doğrula. [Gereksinim izi](01-REQUIREMENTS.md) ve [akademik yöntem](14-RESEARCH-METHODOLOGY.md).

| Karar | Statü |
|---|---|
| Public repository; güçlü yerel eğitim GPU'su yok, Colab öncelikli | Kullanıcı kararı |
| Ölçülü yazılım mühendisliği, yaşayan docs, iş paketi bazlı ajan yönetimi | Kullanıcı kararı |
| Nesne kaldırma + uygun durumda sahne atlama/engelleme | Kullanıcı hedefi |
| SafeVision / Nisa-q/safe-vision | Kullanıcı kararı; Python namespace safevision |
| Tek Python dağıtımı, monorepo, modüler monolit, bağımsız TS Chrome MV3 | Kabul edilmesi önerilen baseline |
| Yerel CPU inference, özel Drive izinli veri, eğitim ayrı | Baseline; deney ve hak denetimi gerekli |
| Sigara, çıplaklık dahil aday taksonomi, 7–12 yaş önerisi | Açık; kesin seçim değil |
| Python/uv, npm, FastAPI, WebSocket, ONNX Runtime/OpenVINO | Başlangıç adayları; sürüm ve transport fizibiliteye bağlı |
| Model ailesi, dataset, FPS, lisans, dağıtım | Açık kararlar |

## Kapsam ve öncelik

P0: kontrollü video erişimi, nesne tespiti ve maskesi, en az iki tamamlama yaklaşımı (öğrenmeli aday dahil hedef), doğal kaldırma, güvenli engelleme, tarayıcı prototipi, ölçüm/CI. P1: bir sahne kategorisinde zamansal tespit ve atlama, zamansal tutarlılık, birden fazla kategori mümkünse, ses senkronu ve bütünleşik karar motoru. P2: OCR/logo/bahis, yaş profilleri, alternatif platformlar, tarayıcı inference/uzak GPU değerlendirmesi. P3: ses tanıma/sansürleme, daha geniş multimodal filtreleme. Ürün hesabı, abonelik, mobil, ebeveyn dashboard, mikroservis/cluster kapsam dışı. P0/P1 sınıflaması TÜBİTAK taahhütlerini kaldırmaz: tamamlama, ses-görüntü değerlendirmesi ve çevrim içi testler son akademik teslimin gereklilikleri olarak korunur.

## Başarı ve sınırlar

Önce bir nesne ve bir sahne kategorisinde veri/model fizibilitesi; uygun veri yoksa neden ve alternatif, danışmanla kapsam kararı. Hedef 3 veya daha fazla eğitim dışı gerçek çevrim içi video (proje içi hedef; yöntem metni sayı belirtmiyor). Referans donanım başvuruda Intel Core i5-1240P / 16 GB RAM, gerçek envanter M0'da doğrulanacak. Gerçek zaman, çocuk sağlığı etkisi ve tüm platform desteği vaat edilmez. Performans ve koruma ölçümleri [benchmark](12-BENCHMARK-PROTOCOL.md) ve [araştırma](14-RESEARCH-METHODOLOGY.md) altında.

## Roller

Kullanıcı proje sahibi/geliştirici; danışman akademik/etik kapsamı doğrular; sohbet asistanı paket planı ve rapor incelemesini yapar; uygulama ajanı yalnızca verilen iş paketini uygular ve kanıt raporlar. Asistan/ajan arka planda kendiliğinden izleme veya görev yürütme yapmış sayılmaz. GitHub Projects/Issues/Milestones kalıcı iz; CURRENT-STATE yeni ajanların başlangıç noktası.
