# Katkı ve geliştirme düzeni

Önce [AGENTS](AGENTS.md), [geliştirme rehberi](docs/04-DEVELOPMENT-GUIDE.md), [CI/CD](docs/10-CI-CD.md) ve [roadmap](docs/08-ROADMAP.md) okunur. Repo public Nisa-q/safe-vision olarak doğrulandı; plan belgelerinin denetim sonrası yayını onaylandı. Kaynak kod lisansı açık karardır. Dış katkılar varsayılan olarak güvenilmeyen kod kabul edilir.

Issue başlığı `M#-WP##: kısa amaç`; açıklama: bağlam, REQ, kapsam, kapsam dışı, bağımlılıklar, çıktılar, kabul kriterleri, testler, risk ve doküman değişiklikleri. Branch `feat/m1-dataset-registry` / `fix/...` / `docs/...` / `chore/...`; Conventional Commits (`feat`, `fix`, `test`, `docs`, `perf`, `refactor`, `ci`, `build`, `chore`). GitHub Flow: issue → branch → test ve docs → PR → CI ve inceleme → squash merge. Main'de lineer geçmiş ve force-push yasağı hedeflenir.

PR açıklamasında issue/REQ, ne/neden, test komutları, gerçek sonuçlar, güvenlik/etik/lisans etkisi, migration/rollback, dokümantasyon ve bilinen sınırlamalar yer alır. Küçük ama tamamlanmış, tek sorumluluklu PR tercih edilir. Bir iş paketi gerekirse birkaç ilişkili PR içerebilir; paket bitmeden sonraki paket başlatılmaz. Açık PR'da hassas örnek, Drive erişim linki veya kişisel veri paylaşılmaz.

Gerçek komutlar [geliştirme rehberinde](docs/04-DEVELOPMENT-GUIDE.md) doğrulama kayıtlarıyla yer alır. İleride lint/format/type/unit/integration/contract/E2E kontrolleri ilgili değişikliklerde zorunlu olur. Coverage hedefi test kalitesinin yerine geçmez. Yeni modelin eğitim kodu ve config PR'ı, model kabul PR'ından ayrılabilir; onaylı commit ve model manifesti ilişkilendirilir.

Dokümantasyon yaşayan bir sistemdir: [docs indeksi](docs/README.md) her belgenin sahipliğini tanımlar. Roadmap, current-state, changelog ve milestone raporu farklı amaçlara hizmet eder. Gereksiz tekrarlama ve boş belge üretmekten kaçın.
