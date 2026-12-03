# 14 — Akademik araştırma yöntemi

## Başvuru ile izlenebilirlik

Kullanıcının TÜBİTAK yöntem metni 2.1–2.8 bu planın kaynağıdır: deneysel/uygulamalı araştırma; bulanıklaştırma yerine doğal kaldırma, tespit + görüntü/video tamamlama; açık/izinli veri ve etik, kaynak bazlı ayrım; hazır model transfer learning; precision/recall/F1/IoU; LaMa ve ProPainter adayları, PSNR/SSIM referans varsa; gerçek tarayıcı video erişimi, AV senkron, tampon/çözünürlük; CPU/GPU; eğitim dışı video, ortalama/std/medyan; güvenilir kaldırılamayan içeriği göstermeme alternatifleri. Başvuruda prototip ve ölçülmüş model başarısı yoktu. Kaynak metin public repoya eklenmemiştir. Sonraki kullanıcı kararları sahne atlama, Colab, public repo ve iş paketi yönetimi. Çıplaklık/sigara aday olarak ele alınır, veri/etik/teknik sonuçtan önce kesin değil. Kapsam değişikliği danışmanla görüşülür.

## Araştırma soruları

- RQ1: Hafif ön eğitimli modeller hedef görsel içerikleri farklı video koşullarında ne kadar doğru ve hızlı tespit eder? (REQ-03/04/12)
- RQ2: Doğal görüntü tamamlama, temel klasik ve öğrenmeli yöntemlerde görüntü kalitesi, zamansal tutarlılık ve maliyet açısından nasıl değişir? (REQ-05/06)
- RQ3: Güvenilir kaldırma mümkün değilse uyarlanabilir müdahale (kaldır/atla/engelle) uygunsuz maruziyeti ve gereksiz video kaybını nasıl etkiler? (REQ-09/10)
- RQ4: Gerçek çevrim içi tarayıcı videosunda erişim, gecikme, FPS, RAM, AV senkron ve güvenli hata davranışı hangi koşullarda uygulanabilir? (REQ-07/08/11/13)

## Özgünlük ve karşılaştırma

MOB/MMOB çocuk odaklı tespit, DeepCens blur ve buffering, Stanford bira projesi image inpainting, VidAngel vb. skip, video inpainting araştırmaları. Tek tek bileşenler yeni değil; birleşik doğal video kaldırma + adaptif politika + gerçek tarayıcı prototipi ve ölçümlü kalite/güvenilirlik/performans tradeoff'ı araştırma katkısı adayı. Literatürün tamamında ilk olma iddiası yok. [İlgili çalışmalar](research/RELATED-WORK.md) ile karşılaştırma, kaynakları tekrar doğrula. Ticari açıklamalar bağımsız benchmark değil.

## Tasarım

Bağımsız değişken: model ailesi, pretrained/fine-tune, mask type, inpainting, resolution, video sahne/ışık/nesne boyutu, tracking/sampling/buffer, CPU/GPU runtime, müdahale stratejisi. Bağımlı: precision/recall/F1/mAP/IoU/Dice, PSNR/SSIM/LPIPS (paired ref), temporal artifact, risk exposure/overblock, skip boundary error, latency/FPS/memory/AV. Kontrollü değişken: aynı input split, preprocessing, seeds, hardware, versions, timing protocol; farklı donanımı ayrı raporla.

Baseline A blur (karşılaştırma, ürün ana yöntem değil); B skip-only; C remove-only (başarısızsa güvenlik için block, raw fallback yok); D hybrid remove/skip/block; normal PASS yalnız uygun analiz. Same test clips and labels, fixed thresholds chosen validation. Oracle/ground-truth intervention ayrı ideal üst sınır istenirse, gerçek model sonucu olarak gösterilmez. En az iki tamamlama yöntemi hedef: OpenCV Telea/NS ve LaMa veya uygun öğrenmeli alternatif, ProPainter/streaming video candidate offline comparison. No GPU runtime promise. If no approved learned method, document reason, advisor scope review. Evaluate box vs pixel mask, temporal tracking vs independent frames, ROI vs full, CPU vs GPU where available.

## Veri ve metrikler

Group split source video, dedup; stratification, train-only augmentation; independent test frozen before model selection. Separate clean controlled reference by adding synthetic object to known clean image/clip (mask known), then remove; PSNR/SSIM/LPIPS compute ROI and full separately (full background can inflate). Real object removal unknown original background: qualitative rubric (residual object, boundaries, color, realism, flicker) and temporal consistency (e.g. flow-aligned difference with occlusion handling), no fake ground truth. Annotation quality/limitations and observer bias report. Scene labels use temporal IoU and start/end error; weak clip labels not exact. Per-class confusion/PR curves, false positive/negative examples only sanitized. Exposure and safe time lost [benchmark](12-BENCHMARK-PROTOCOL.md).

## Evaluation protocol

Pre-register candidate metrics, threshold/selection and test conditions before final test; validation tuning only. Multiple seeds where feasible, report actual count and variability; mean/std/median/P95 for latency, confidence intervals or paired test if sample size and assumptions permit; no significance claims without suitable analysis. Group-level bootstrap or paired comparisons across video, not treating correlated frames as independent. Report negative results and confounders. At least three diverse unseen online video examples as project-internal target; lawfully accessed, direct browser playback, no file upload or prepared-only demo; include fail scenarios, no raw media published; if inaccessible mark and do not misrepresent. Controlled tests separately. No child participants or clinical efficacy claims. Thesis record exact commit, data/model version, hardware and metrics, screenshots only safe/permission-approved. [Experiment matrix](experiments/README.md) and [report template](experiments/TEMPLATE.md).

## Academic deliverables

Related work and citations verified (DOI, exact publication, dates); data/model cards, experimental methods and scripts, quantitative + qualitative tables, limitations, ethical statement, comparison and thesis. CITATION.cff after verified author/institution. Final release clean install, demo with permitted samples, report including supported platform and performance. No fabrication, no suppression of failed experiments.
