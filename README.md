# SafeVision

> 3 Aralık 2026 · M0-WP01/02 foundation · Araştırma prototipi · AI filtreleme henüz yok

Çocukların çevrim içi videolarda karşılaşabileceği yaşa uygun olmayan görsel unsurları yapay zekâ ile belirleyip, mümkünse doğal görüntü/video tamamlama ile kaldırmayı; bu güvenilir değilse ilgili sahneyi atlamayı veya geçici olarak engellemeyi araştıran bitirme projesi. Hedef, kullanıcının dosya yüklemesine gerek kalmadan tarayıcıda açtığı videoda çalışan bir araştırma prototipidir. Yüzde yüz koruma, gerçek zamanlı performans veya bütün platform desteği garanti edilmez. Ebeveyn gözetiminin yerine geçmez.

## Başlangıç noktası

Bu monorepo minimal yerel FastAPI health servisi, TypeScript Chrome MV3 durum popup’ı, testler ve CI yapılandırması içerir. Model, video yakalama/işleme, inpainting ve sahne atlama uygulanmadı. Repository açıklaması hedeflenen araştırma yeteneklerini anlatır; mevcut çalışan özelliklerin beyanı değildir. [Gerçek durum](docs/CURRENT-STATE.md), [tarihsel ilk uygulama raporu](docs/reports/M0-WP01-WP02.md) ve [review düzeltmesi](docs/reports/M0-WP02-REVIEW-REMEDIATION.md) plan, uygulama ve kabul durumunu ayırır. M0-WP03 başlatılmadı; M0 kapanmadı.

| Okuma sırası | Belge |
|---|---|
| 1 | [AGENTS.md](AGENTS.md) — çalışma kuralları ve rapor formatı |
| 2 | [CURRENT-STATE](docs/CURRENT-STATE.md) — gerçek durum ve sıradaki iş |
| 3 | [PROJECT-OVERVIEW](docs/00-PROJECT-OVERVIEW.md) — kapsam ve kaynak ayrımı |
| 4 | [REQUIREMENTS](docs/01-REQUIREMENTS.md) — izlenebilir gereksinimler |
| 5 | [ARCHITECTURE](docs/02-ARCHITECTURE.md), [MODULE-CONTRACTS](docs/03-MODULE-CONTRACTS.md) |
| 6 | [ROADMAP](docs/08-ROADMAP.md) ve ilgili [milestone planı](docs/milestones/README.md) |
| 7 | [DEVELOPMENT](docs/04-DEVELOPMENT-GUIDE.md), [CI-CD](docs/10-CI-CD.md), [TEST](docs/09-TEST-STRATEGY.md) |
| 8 | [Doküman indeksi](docs/README.md) — veri, ML, güvenlik, akademik yöntemler |

## Tasarım özeti

- Public GitHub monorepo; standart hosted runner'lar üzerinde CI; GitHub Releases ile Continuous Delivery. Açık repo veri/ağırlık paylaşım izni değildir.
- Chrome Manifest V3 + TypeScript; yerel Python motoru, modüler monolit; FastAPI ve WebSocket ilk adaylar. Video yakalama yöntemi fizibilite ile seçilir.
- Colab GPU ile ön eğitimli modellerin fine-tuning'i; izinli veri, checkpoint ve model dosyaları özel Google Drive'da; inference yerel CPU öncelikli.
- Nesne / bölge / sahne analizi, bağımsız adapter'lar, ortak protokol, deterministik politika; PASS / REMOVE / SKIP / BLOCK.
- Kaynak kodu ve tekrarlanabilir deney metadata'sı Git'te; ham veri, gerçek hassas içerik, gizli yollar, kimlik bilgileri ve izleme geçmişi Git dışında.

## Kurulum ve kullanım

Python 3.14.2, uv 0.13.12, Node 24.15.0 ve npm 11.12.1 ile:

```shell
uv sync --locked --group dev
uv run --locked safevision
```

Servis yalnız `127.0.0.1:8765` üzerinde dinler. `GET /health` → `{"status":"ok"}`
yalnız process liveness bildirir. Durdurmak için Ctrl+C. Filtreleme hazır değildir.

```shell
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pyright
uv run --locked pytest
uv run --locked python scripts/check_docs.py
cd apps/extension
npm ci
npm run lint
npm run format:check
npm run typecheck
npm test
npm run build
npm run verify:build
```

Chrome `chrome://extensions` → Developer mode → Load unpacked ile
`apps/extension/dist` seçilir. Popup “Protection is unavailable” gösterir ve
Chrome erişim izni istemez. Manuel Chrome yükleme durumu raporda ayrıca belirtilir.
Ayrıntılar [geliştirme rehberinde](docs/04-DEVELOPMENT-GUIDE.md).

## Akademik kaynaklar ve katkı

[İlgili çalışmalar](docs/research/RELATED-WORK.md), [kaynakça](docs/research/REFERENCES.md), [yöntem](docs/14-RESEARCH-METHODOLOGY.md). TÜBİTAK yöntem metni gereksinimlerin dayanağıdır; yayımlanmamış başvuru metni public repoya otomatik eklenmez. Proje adı SafeVision, owner [Nisa-q](https://github.com/Nisa-q/safe-vision) olarak belirlenmiştir. Kaynak kod lisansı ve kurum hak sahipliği açık; LICENSE henüz yoktur. Public erişim açık kaynak lisansı vermez.

[Katkı rehberi](CONTRIBUTING.md) · [Güvenlik](SECURITY.md) · [Changelog](CHANGELOG.md) · [Lisans durumu](LICENSE-DECISION.md) · [Üçüncü taraflar](THIRD_PARTY_NOTICES.md)
