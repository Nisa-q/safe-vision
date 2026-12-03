# ADR-006 — Çalışan foundation araç zinciri

Date: 2026-12-03. Status: ACCEPTED. Scope: M0-WP01/02, REQ-14/16/17.

SafeVision, `Nisa-q/safe-vision` public monorepo ve `safevision` Python namespace
kullanır. Kullanıcı mevcut plan belgelerinin hassas bilgi denetimi sonrası public
yayınını bu oturumda onayladı. Kaynak kod lisansı kararı açık kalır; LICENSE eklenmez.

Tek Python dağıtımı, `src/safevision/api.py` içinde health-only FastAPI ve bağımsız
framework kullanmayan TypeScript MV3 popup uygulanır. Henüz domain/ports/model/training
iskeleti gerekmez. Esbuild yalnız popup'ı paketler; Vite geliştirme sunucusu ve React
gerekmiyor. Popup ağ isteği yapmaz ve Chrome izni istemez. Health liveness anlamındadır;
model hazır olma veya filtreleme iddiası taşımaz. Yerel sunucu loopback'e bağlanır,
access log kapalıdır, hata mesajları sabit kodla sınırlıdır.

Python 3.11 başlangıç adayıydı; uv ile indirilen 3.11.18 yorumlayıcısını Windows
Application Control engelledi (4551). Mevcut Python 3.14.2, FastAPI/Pydantic ve test
bağımlılıklarıyla kuruldu ve test edildi. Runtime bu minor sürümle sınırlandırıldı;
Colab/training uyumluluğu bundan çıkarılmaz. Eğitim bağımlılıkları bu teslimde yoktur.
Python sürümü [resmî durum tablosu](https://devguide.python.org/versions/) ile;
mevcut Node 24 LTS [resmî sürüm listesi](https://nodejs.org/en/about/previous-releases)
ile kontrol edildi. Node yükseltilmedi. uv 0.13.12 ve CLI 2.106.0 yerel araç olarak
kuruldu; `.tools` Git dışında tutulur.

Güncel Starlette test istemcisi httpx2 gerektirdiği için yalnız dev grubunda httpx2
kullanılır. ESLint 9 / Vitest 3 ilk denemesi deprecated araç ve kritik transitive
açıklar üretti; Node 24 ile uyumlu ESLint 10 / Vitest 5'e geçildi. Lockfile ve
testler esas kanıttır. Proje kaynak lisansı bağımlılık lisanslarından ayrıdır.

CI tek workflow'dur: backend (Linux ve Windows), extension, docs, ci-gate.
Gerekli job eksik/skipped/cancelled/failed ise gate başarısızdır. Ağır E2E, model ve
eğitim işleri eklenmez. Action commit'leri upstream tag API'lerinden doğrulandı.
CI artifacts yayımlamaz; cache yalnız dependency download içindir.

Geri dönüş: araç sürümleri lockfile ve bu ADR ile birlikte değiştirilir; Python
sürüm değişikliğinde temiz kurulum ve tüm kontroller tekrar gerekir. M0 kapanmaz;
M0-WP03 kapsam dışıdır. Gerçek dış durum [CURRENT-STATE](../CURRENT-STATE.md) ve
[uygulama raporunda](../reports/M0-WP01-WP02.md) tutulur.

CI ilk deneyi: ubuntu-latest 26.04 üzerinde Python 3.14.2 setup paketi yoktu. Resmî actions/python-versions manifesti 24.04 x64 paketini doğruladığı için Linux runner ubuntu-24.04 olarak pinlendi; Python yükseltilmedi.
