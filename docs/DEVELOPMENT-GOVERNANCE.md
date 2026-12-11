# Geliştirme belgelerinin sorumluluk ayrımı

2026-12-11. Yerel metodoloji incelendi; değiştirilmedi/yayımlanmadı. Burada yalnız
sorumluluk karşılaştırması var; kullanıcı belgesinin kopyası veya alıntısı yok.

| Sorumluluk | Önce | Sonra / normatif yer |
|---|---|---|
| Roller, öğrenme/mentorluk, prompt hazırlama | Yerel metodoloji ayrıntılı; AGENTS kısmen tekrar | Evrensel yerel metodoloji; AGENTS’te rol dersleri yok |
| Paket ritmi/bağımsız review | Her ikisinde | Metodoloji açıklaması; AGENTS’te kısa yürütme/kabul kapısı |
| SOLID/KISS/YAGNI ve gerekçe | Her ikisinde genel açıklama | Metodoloji genel yaklaşım; AGENTS kısa ilke + bu reponun Python/TS/ML sınırı |
| Yetki, kullanıcı işi, Git güvenliği | İkisinde | Bilinçli kısa tekrar; yerel dosya yokken de enforce edilir |
| Test/kanıt/dürüst statü | İkisinde | AGENTS operasyonel komut/CI/rapor ve PARTIAL gate; metodoloji öğrenme/review amacı |
| Belge haritası | İkisinde | CURRENT-STATE gerçek durum; ROADMAP plan; ADR gerekçe; rapor ölçüm. AGENTS yalnız güncelleme kuralı |
| Teknoloji/veri/cloud kuralları | AGENTS + proje docs | AGENTS proje sınırı; REQ/ADR/data stratejisinde ayrıntı; evrensel dosyaya eklenmez |
| Teslim raporu | İkisinde farklı ayrıntı düzeyi | AGENTS minimum zorunlu şema korunur; ek öğretici açıklama gerektiği kadar |

Çelişki: önemli kararların konuşulması genel hedefi, her küçük adımda yeni izin
istemek anlamına gelmez. Bu prompt registry/metadata çalışmasını zaten yetkilendirir;
hak, etik, yaş ve satın alma kararları açık kalır. Kabul, merge ve kapanış eşanlamlı
sayılmaz. Yerel metodoloji zorunlu dependency veya repository-relative link değildir.

AGENTS standalone çalışır. Safety, scope, gerçek test/CI ve acceptance kayıtlarının
kısa tekrarını DRY adına silmek temiz checkout davranışını zayıflatırdı; korundu.
Evrensel metodolojiye SafeVision/Python/Colab/Chrome/dataset özel kuralı eklenmedi.
Dosyanın byte hash’i yerel before/after karşılaştırmasıyla korunur; Git’te yoktur.
