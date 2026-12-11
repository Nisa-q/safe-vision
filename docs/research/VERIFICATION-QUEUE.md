# Öncelikli doğrulama kuyruğu ve M1/M2 giriş hazırlığı

Baseline2026-12-03; updated2026-12-11. Yalnız M1-WP01 metadata implementasyonu yetkili; M2 başlamadı.
Haziran2027 yalnız planlama varsayımı, resmî akademik deadline doğrulanmadı.

| Öncelik / milestone | Soru ve beklenen kanıt | Gereken girdi/izin | Kapsam / bağımlılık |
|---|---|---|---|
| P0 M0-WP03 | Pinned notebook ile gerçek Colab CPU/CUDA tensor smoke, sanitize JSON | 2026-12-11 kullanıcı girişi/free T4; ücret/Drive yok | PASS CPU/cuda:0/exit0; evidence COMPLETE, manager review bekler |
| P0 M1-WP01 | Aday dataset gerçekten erişilebilir mi, media/annotation/weights hakları ne? | Resmî kaynak, license/provenance, hassas kategori için danışman/etik onay | Metadata audit önce; veri indirme ve Drive staging M1-WP02’den önce ayrı hak/onay |
| P0 M1-WP01/04 | Hedef yaş, bağlam ve zarar taksonomisi nasıl tanımlanacak? | Kullanıcı/danışman politika kararı; kategori adayları kesin seçim değil | İlk bir nesne + bir sahne hedefi; kaynak etiketini politika sınıfıyla karıştırma |
| P0 M2-WP01 | İzinli gerçek browser videosuna erişim mümkün mü? | Kullanıcının izinli/zararsız test kaynağı ve gesture; CORS/DRM aşılmaz | Kontrollü HTML5 ardından gerçek platform; popup açıklaması capture kanıtı değildir |
| P0 M2-WP02/03 | Raw video/audio gizleme, session/generation ve timing doğrulanabiliyor mu? | Capture fizibilitesi ve güvenli fixture | Başarısızsa unsupported/BLOCKED; model eğitimi bunu çözmez |
| P1 M1/M3/M4 | Hafif object detector adayları hangi hak/veri/CPU koşulunda uygun? | Audit edilmiş küçük izinli subset, model/code/weight lisansı | Final aile seçimi henüz yok; runtime/training uyumluluk matrisine ek actual import/op smoke |
| P1 M5 | Segmentation mask ve tracker koordinat/reset/drift maliyeti nedir? | M3/M4 baseline, mask label uygunluğu | MobileSAM aday; pretrained ağırlık/hak ve CPU ölçümü olmadan onay yok |
| P1 M7 | Scene clip etiketi gerçek olay sınırını veriyor mu? | Temporal annotation ve grouped split audit | Bilinmeyen son için blind seek yok; bir sahne fizibilitesi |
| P1 M6 | Klasik/öğrenmeli image/video inpainting kalite, temporal tutarlılık ve maliyet farkı? | En az iki izinli yaklaşım; paired sentetik temiz ref; ayrı weight hakları | LaMa legacy ortam, ProPainter non-commercial/CUDA riski; seçilmedi |
| P1 M4/M10 | ONNX/opset/provider parity ve local CPU throughput yeterli mi? | Dondurulmuş model/config, aynı input/donanım | Intel i5/Iris Xe, no verified CUDA GPU; CI runner performansı target benchmark değildir |
| P0 tüm / M11 | Model/dependency/data lisansları ve log/notebook gizliliği uygun mu? | Sürüm/commit/hash ve exact license/NOTICE | Public code lisansı hâlâ açık; model veya veri dağıtımına otomatik izin yok |
| P1 M12 | RQ1–4 bağımsız held-out değerlendirme nasıl kilitlenecek? | Group split/dedup, validation-only tuning, benchmark protokolü | FP/FN/exposure/overblocking, uygun istatistik; psikolojik fayda/yenilik iddiası yok |

## Giriş kapıları

| Alan | Çözülen | Açık / onay gerektiren | İlk beklenen çıktı |
|---|---|---|---|
| Ortak M0 | Accepted foundation merged + main CI; privacy regression/docs/fixtures; actual Colab Torch CPU/CUDA PASS | Proje yöneticisi WP03/closure kararı; kaynak lisansı/kurum hakları | Evidence tamamlanmış closure adayı; formal karar ve sonraki prompt bekler |
| M1 Data Engineering | Tek repo, audit şablonları, REQ-01/02/15 süreci | Veri hakları/erişimi, yaş/kategori, etik ve cloud storage izni; Drive oluşturulmadı | WP01 schema/audit/shortlist; indirmeden önce rights gate |
| M2 Video Feasibility | Minimal extension/backend ve test altyapısı | Gerçek Chrome/capture erişimi, desteklenen platform, kullanıcı gesture ve lawful test media | WP01 controlled + real-source feasibility; ölçüm/unsupported raporu |

M1 ve M2, M0 kabulü ve ayrı prompt sonrasında bağımsız/paralel araştırılabilir.
M3 gerçek pipeline M1/M2 kanıtına, M4/M7 eğitim ise audit ve fizibiliteye bağlıdır.
M1-WP01 registry uygulanmıştır; capture/model adapter/Drive veya veri/ağırlık indirme yoktur.
REQ izleri [01](../01-REQUIREMENTS.md), akademik yöntem [14](../14-RESEARCH-METHODOLOGY.md),
[roadmap](../08-ROADMAP.md), [compatibility](../ENVIRONMENT-COMPATIBILITY.md).

M0 formally CLOSED (PR42/main CI48737207029); [WP01 audit](../datasets/M1-WP01-AUDIT.md)
rights/ethics/age kararlarını PENDING tutar. Actual sample/size/dedup/group/split
kanıtları ayrı yetkili WP02/03 bekler; tablo tarihsel araştırma görevlerini korur.
