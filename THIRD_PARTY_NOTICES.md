# Üçüncü taraf bileşenleri

## M2-WP03 ekleri — 2026-12-27

Tek Python runtime'a dummy OpenCV roundtrip için aşağıdaki CPU bileşenleri eklendi;
training/weights/GPU yok. Sürümler uv.lock ve kurulu metadata ile doğrulandı.
Bu liste release lisans/NOTICE/SBOM kapısını kapatmaz; dağıtımda wheel içindeki
upstream ve bundled third-party metinler de korunmalıdır.

| Bileşen | Sürüm / metadata lisansı | Gerekçe |
|---|---|---|
| [numpy](https://pypi.org/project/numpy/2.5.5/) | 2.5.5 / BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 | RGBA byte view; bundled wheel lisansları dahil |
| [opencv-python-headless](https://pypi.org/project/opencv-python-headless/5.1.0.95/) | 5.1.0.95 / Apache 2.0 | CPU gray/invert; GUI/Qt dependency yok, bundled notices ayrı |
| [websockets](https://pypi.org/project/websockets/17.4/) | 17.4 / BSD-3-Clause | Uvicorn SansIO WS ve gerçek süreç karşılaştırması |
| [psutil](https://pypi.org/project/psutil/7.2.2/) | 7.2.2 / BSD-3-Clause | Yalnız dev, kendi motor sürecinde CPU/RSS ölçümü |

OpenCV paketinden yalnız cvtColor/bitwise_not kullanılır; model/veri retrieval yok.
Native wheel codec lisansları uygulamada kullanılmasa da dağıtım incelemesinde
atlanmamalıdır. Root LICENSE kararı değiştirilmedi. Aşağıdaki eski sürüm envanteri
tarihsel foundation kaydıdır; güncel çözüm uv.lock/package-lock.json'dadır.

2026-12-03 — Aşağıdaki sürümler kurulu paket metadata’sından okundu. Kaynak kodu,
model ağırlığı ve veri lisansları birbirinden ayrıdır; model/veri kurulmadı.
Uygulama lisansı henüz seçilmedi. Bu kayıt upstream lisans metinlerinin yerine geçmez;
dağıtımda ilgili metinler ve notice’lar korunmalıdır. Release/SBOM M13 işidir.

## Python runtime ve dev ortamı

FastAPI ve Uvicorn runtime; pytest/Ruff/Pyright/httpx2 geliştirme içindir.
Diğer kayıtlar kilitlenmiş transitif bağımlılıklardır. Kaynak paket metadata ve
PyPI üzerindeki sürüme özgü upstream bağlantılarıdır.

| Paket | Sürüm | Metadata lisansı |
|---|---|---|
| [annotated-doc](https://pypi.org/project/annotated-doc/0.0.7/) | 0.0.7 | MIT |
| [annotated-types](https://pypi.org/project/annotated-types/0.8.0/) | 0.8.0 | MIT |
| [anyio](https://pypi.org/project/anyio/4.16.0/) | 4.16.0 | MIT |
| [click](https://pypi.org/project/click/8.5.1/) | 8.5.1 | BSD-3-Clause |
| [colorama](https://pypi.org/project/colorama/0.4.6/) | 0.4.6 | BSD License |
| [fastapi](https://pypi.org/project/fastapi/0.165.0/) | 0.165.0 | MIT |
| [h11](https://pypi.org/project/h11/0.16.0/) | 0.16.0 | MIT License |
| [httpcore2](https://pypi.org/project/httpcore2/2.17.0/) | 2.17.0 | BSD-3-Clause |
| [httpx2](https://pypi.org/project/httpx2/2.17.0/) | 2.17.0 | BSD-3-Clause |
| [idna](https://pypi.org/project/idna/3.20/) | 3.20 | BSD-3-Clause |
| [iniconfig](https://pypi.org/project/iniconfig/2.3.1/) | 2.3.1 | MIT |
| [nodeenv](https://pypi.org/project/nodeenv/1.12.0/) | 1.12.0 | BSD License |
| [opentelemetry-api](https://pypi.org/project/opentelemetry-api/1.45.3/) | 1.45.3 | Apache-2.0 |
| [packaging](https://pypi.org/project/packaging/26.4/) | 26.4 | Apache-2.0 OR BSD-2-Clause |
| [pluggy](https://pypi.org/project/pluggy/1.7.0/) | 1.7.0 | MIT License |
| [pydantic](https://pypi.org/project/pydantic/2.14.4/) | 2.14.4 | MIT |
| [pydantic_core](https://pypi.org/project/pydantic_core/2.50.5/) | 2.50.5 | MIT |
| [Pygments](https://pypi.org/project/Pygments/2.21.0/) | 2.21.0 | BSD-2-Clause |
| [pyright](https://pypi.org/project/pyright/1.1.414/) | 1.1.414 | MIT |
| [pytest](https://pypi.org/project/pytest/9.2.0/) | 9.2.0 | MIT |
| [ruff](https://pypi.org/project/ruff/0.17.6/) | 0.17.6 | MIT |
| [starlette](https://pypi.org/project/starlette/1.10.0/) | 1.10.0 | BSD-3-Clause |
| [truststore](https://pypi.org/project/truststore/0.10.5/) | 0.10.5 | MIT |
| [typing-inspection](https://pypi.org/project/typing-inspection/0.4.5/) | 0.4.5 | MIT |
| [typing_extensions](https://pypi.org/project/typing_extensions/4.16.0/) | 4.16.0 | PSF-2.0 |
| [uvicorn](https://pypi.org/project/uvicorn/0.55.0/) | 0.55.0 | BSD-3-Clause |

## Extension build/test araçları

Tarayıcı runtime bağımlılığı yoktur; derlenen popup yalnız proje kodunu içerir.
Aşağıdakiler package-lock.json ile kilitlenmiş doğrudan dev bağımlılıklarıdır.

| Paket | Sürüm | Metadata lisansı |
|---|---|---|
| @eslint/js | 10.0.1 | MIT |
| esbuild | 0.28.2 | MIT |
| eslint | 10.16.0 | MIT |
| jsdom | 31.0.1 | MIT |
| prettier | 3.10.2 | MIT |
| typescript | 5.9.3 | Apache-2.0 |
| typescript-eslint | 8.74.0 | MIT |
| vitest | 5.1.2 | MIT |

Kurulu npm bağımlılıklarının lisans dağılımı (gerçek package kökleri; SBOM değildir):

- `Apache-2.0`: 16 paket.
- `BSD-2-Clause`: 8 paket.
- `BSD-3-Clause`: 3 paket.
- `BlueOak-1.0.0`: 3 paket.
- `ISC`: 7 paket.
- `MIT`: 120 paket.
- `MPL-2.0`: 2 paket.

Esbuild native binary MIT; araç ağacındaki MPL-2.0 ve BlueOak-1.0.0 dahil lisans metinleri ilgili upstream paketlerde korunur. Bu teslim node_modules arşivi yayımlamaz.

## Gelecek araştırma adayları — kullanılmadı

YOLOX, Ultralytics, Torchvision, LaMa, ProPainter, ONNX Runtime/OpenVINO ve DVC/MLflow
adaydır; [model stratejisi](docs/06-MODEL-STRATEGY.md) ve
[dataset audit](docs/datasets/README.md) gereklilikleri uygulanmadan indirilmez.
Ultralytics AGPL ve araştırma amaçlı kısıtlı ağırlıklar ayrı hak değerlendirmesidir.

## M0-WP03 inceleme kaydı

Yeni üçüncü taraf runtime/training bağımlılığı eklenmedi. Preflight ve notebook validator stdlib kullanır. ML adaylarının version-specific metadata, upstream source ve lisans koşulları [uyumluluk matrisinde](docs/ENVIRONMENT-COMPATIBILITY.md) kayıtlıdır; bunlar kurulu/onaylı bağımlılık beyanı değildir. Colab’da zaten kurulu Torch varsa yalnız synthetic tensor smoke yapılır; ağırlık indirilmez.
