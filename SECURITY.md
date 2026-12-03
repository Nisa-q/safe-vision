# Güvenlik politikası

Proje health-only servis ve durum popup’ı içeren araştırma foundation aşamasındadır; desteklenen yayımlanmış sürüm yoktur. Çocuk güvenliği garantisi vermez. Ayrıntı: [güvenlik ve gizlilik](docs/11-SECURITY-PRIVACY.md).

Güvenlik açığını veya veri sızıntısını herkese açık issue'da ayrıntılı paylaşmayın. GitHub Private Vulnerability Reporting etkinleştirildi ve API ile doğrulandı; repository Security sekmesinden özel bildirim yapılabilir. Alternatif özel iletişim kanalı kullanıcı tarafından belirlenir; e-posta uydurulmaz. Raporda etkilenen sürüm, tekrar üretme koşulları (zararsız fixture ile), beklenen/gerçek davranış ve öneri bulunmalı. Gerçek çocuk, hassas içerik, kimlik bilgisi veya gerçek video görüntüsü eklenmemeli.

Kritik sorunlar: ham kare/ses sızıntısı, hatada fail-open, yetkisiz localhost bağlantısı, keyfi dosya erişimi, gizli veri/model kaynağı sızıntısı, tedarik zinciri riski. Kritik açık tespitinde dağıtım durdurulur; geçerli önceki sürüm ancak güvenli ise kullanılır, aksi halde korumalı oynatım devre dışı bırakılır ve engellenir. Olayın etkisi değerlendirilir, sızan secret iptal edilir, kanıt gizli tutulur, düzeltme ve regresyon testi hazırlanır. Destek ve yanıt süresi henüz taahhüt edilmemiştir.
