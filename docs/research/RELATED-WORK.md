# İlgili çalışmalar ve profesyonel referanslar

Sohbet boyunca araştırılan adaylar; kaynakların güncel sürümleri ve tam metinleri M0/M12'de yeniden kontrol edilecek. Ticari ürünlerin özellikleri yayın beyanı, bağımsız benchmark değil. Bazı kaynaklar daha önce erişilemedi. “Gösterilmemiş” yokluğun kesin kanıtı değildir.

| Çalışma | Yayımlanan yaklaşım | Bizim uyarlama / fark |
|---|---|---|
| DeepCens (Yüksel & Tan, 2023), DOI 10.1111/exsy.13436 | zararlı içerik tespiti, YOLO, blur, video tamponlama, masaüstü uygulama | veri/benchmark aday, blur baseline; doğal kaldırma + tarayıcı |
| MOB (Ahmed vd., 2023) | 1–5 yaşa yönelik video uygunluk, VTN/ConvLSTM/I3D, klip annotation ve web etiketleme aracı | scene classification aday; clip interval ≠ kesin zararlı olay sınırı, mask yok |
| MMOB (2024) | görsel ve işitsel uygunluk | multimodal future scope, görsel ana hedef |
| Stanford Dude, Where’s My Beer? (2019) | YOLOv3 + Open Images + Telea/NS ile bira image removal | doğal kaldırma fikri yeni değil; video temporal/browser ve adaptive policy |
| LaMa (Suvorov vd., 2022) | büyük maske image inpainting | öğrenmeli baseline, hak ve CPU uygunluk |
| ProPainter (Zhou vd., 2023) | video inpainting, propagation/temporal context | offline/Colab quality benchmark, future context ve GPU maliyeti |
| Online real-time memory-based video inpainting (2024), StreamErase (2026 ön baskı adayı) | online/streaming inpainting | doğrulanmış kod/ağırlık/lisans ve gerçek donanım benchmark varsa |
| VidAngel, ClearPlay, Skipit | scene skipping/muting beyanı | skip baseline, mevcut işlev yeni değil |
| Censr, DeniedPixels, SafeStream Pro | tarayıcı AI sansür/atlama beyanları | install/perf bağımsız doğrulanmadı; doğal video inpainting kanıtı aranmalı |
| VideoVet | tarayıcıda şiddet ve konuşma analizi adayı | bibliyografik ve işlev kontrolü gerekli |
| US 20260006273 (1 Ocak 2026 yayın adayı) | çocuklara uygunsuz video moderasyonu, tespit ve interval | patent başvurusu özgünlük incelemesi; hukuki görüş değil |

Özgün katkı hipotezi: doğal video nesne kaldırma ve doğrulanabilir alternatif müdahaleyi birleştiren local-first tarayıcı prototipinin kalite/temporal/performance/exposure ölçümü. Dünya ilki iddiası yok. M12 güncellenmiş karşılaştırma sütunları: detection, pixel mask, image/video inpainting, adaptive skip/block, live/direct browser, actual hardware, evidence type, limitation.

## Profesyonel uygulamalardan ölçekli uyarlama

| Referans | Uygulama | Bizde |
|---|---|---|
| Google Rules of ML | modelden önce altyapı, train/serve parity | fake pipeline, validation, ONNX parity |
| Microsoft VS Code | sorumluluk bazlı modül organizasyonu | domain/ports/adapter, TS extension ayrı |
| ONNX Runtime/OpenVINO | execution provider, profiling | runtime adapter, CPU benchmark |
| Torchvision/PyTorch | bağımsız train/eval script ve checkpoint | notebook wrapper, resume |
| Hugging Face | dataset/model card | audit ve model acceptance |
| MLflow | experiment, version, model promotion | başlangıç JSON/CSV + private artifacts, sonradan MLflow gerekirse |
| DVC | Git metadata, remote data versioning | SHA manifest, Drive pilot |
| GitHub/OpenSSF/OWASP | CI least privilege, supply chain, branch rules | SHA pin, fork izolasyonu, required gate |

Kamuya açık dokümantasyon/repodan öğrenilen yaklaşım; şirketlerin özel iç sistemleri denetlenmedi. Kurumsal karmaşıklığı kopyalama. Kaynakça [REFERENCES](REFERENCES.md).
