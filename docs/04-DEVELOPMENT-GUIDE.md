# 04 — Geliştirme rehberi

M0 foundation: Python 3.14.2, uv 0.13.12, Node 24.15.0 LTS, npm 11.12.1.
[ADR-006](adr/ADR-006-FOUNDATION-TOOLCHAIN.md) sürüm gerekçesi ve Python 3.11
çalıştırma engelini kaydeder. Training ortamı ayrı doğrulanacak; CUDA/ML kurulmaz.

## Kurulum ve kontroller

uv yoksa [resmî kurulum](https://docs.astral.sh/uv/getting-started/installation/)
kullanılır. Bu makinede uv ve gh `.tools` içinde yerel kuruldu; PATH değişmedi.
Aşağıdaki `uv` komutları için burada `.tools/python/bin/uv.exe` kullanıldı.
Sistem Python alias’ı çalışmadığından mevcut yorumlayıcı açık yolla seçildi;
kişisel yol public dokümana alınmadı. Normal temiz ortamda Python PATH/uv ile seçilir.

```shell
uv sync --locked --group dev
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pyright
uv run --locked pytest
uv run --locked python scripts/check_docs.py
uv run --locked safevision
```

Başka terminalde `curl http://127.0.0.1:8765/health` veya PowerShell
`Invoke-RestMethod http://127.0.0.1:8765/health`. Yanıt yalnız `{"status":"ok"}`.
Sunucuyu Ctrl+C ile kapatın. CORS açılmaz; Host denetimi vardır. Health dışında
medya, readiness, dosya erişimi veya inference API yoktur. Access log kapalı;
hata kodu INTERNAL_ERROR, exception metni/URL/query loglanmaz. Uvicorn yaşam döngüsü
logları standarttır. Origin/token eşleştirme M2 transport işi; şu an medya kabul edilmez.

```shell
cd apps/extension
npm ci
npm run lint
npm run format:check
npm run typecheck
npm test
npm run build
npm run verify:build
```

`dist` yalnız build çıktısıdır ve Git dışında kalır. Chrome extensions Developer
mode içinde Load unpacked ile `apps/extension/dist` yüklenir; popup korumanın
kullanılamadığını gösterir. Manifest ek izin, service worker veya content script
istemez. Ağ isteği yoktur. Otomatik test DOM durumunu ve build manifest/asset/sürüm
uyumunu denetler. Manuel browser kontrolü raporda ayrı statüdedir.

## Tekrarlanabilirlik ve sınırlar

Python runtime FastAPI/Uvicorn, dev pytest/Ruff/Pyright/httpx2. Lockfile dev ve
transitive sürümleri kilitler. `uv sync --locked --no-dev` runtime-only kurulumdur.
Training bağımlılığı yoktur. npm doğrudan dev sürümleri exact, transitives lockfile.
Esbuild popup’ı yerel paketler; remote executable code, React ve Vite gerekmez.
`0.0.1` foundation metadata sürümüdür; release veya tag değildir.

Python type hint, Ruff, strict Pyright; TS strict + ESLint + Prettier. Gereksiz
katman ve boş modül oluşturulmaz. Veriler, modeller, `.env`, araçlar, log ve
notebook çıktıları Git dışında; registry/manifest metadata yolları ignore edilmez.
Pre-commit eklenmedi: aynı hafif kontroller CLI/CI ile çalışır, ek hook bağımlılığı yok.
CODEOWNERS eklenmedi: tek geliştirici için zorunlu ikinci onay şartı yoktur.

GitHub Flow: issue → feature branch → test/docs → PR → CI/inceleme → squash.
İlk bootstrap boş remote istisnasıdır. İlk uygulama PR’ı otomatik merge edilmez.
Kaynak lisansı kullanıcı kararı bekler. [Rapor](reports/M0-WP01-WP02.md),
[AGENTS](../AGENTS.md), [CI](10-CI-CD.md), [güncel durum](CURRENT-STATE.md).

## Runtime log privacy — review düzeltmesi

Hata yanıtını sanitize etmek Uvicorn traceback loglarını tek başına durdurmaz.
Desteklenen `safevision` / `python -m safevision` başlatıcısı lifecycle ve ERROR
olaylarını koruyan exception log filtresini yükler. Doğrudan `uvicorn ...` veya
özel logging config aynı privacy garantisiyle test edilmedi. Regresyon mevcut
`uv run --locked pytest` komutuna dahildir; [kanıt](reports/M0-WP02-REVIEW-REMEDIATION.md).

## M0-WP03 ortam ve notebook kontrolleri

`uv run --locked python scripts/environment_check.py --json preflight-reports/local.json` JSON + safe summary üretir; opsiyonel `--require-gpu` koşulu sağlanmıyorsa exit2. Torch yoksa kurmaz. `uv run --locked python scripts/check_notebooks.py` onaylı kaynak notebook’u kontrol eder. Stdlib preflight/validator için Ruff per-file py311 grammar hedefi vardır; runtime requires-python3.14 değişmedi. [Matris](ENVIRONMENT-COMPATIBILITY.md), [bootstrap](07-TRAINING-PIPELINE.md).

M1 registry check: `uv run --locked python scripts/check_dataset_registry.py`; [contract](../datasets/registry/README.md). Metadata validation permission approval değildir.
