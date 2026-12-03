# 07 — Colab eğitim ve MLOps

## Tercih

Kullanıcı güçlü yerel eğitim GPU'su olmadığını belirtti. Colab-first GPU training; local CPU code/smoke/inference/benchmark; Drive private persistent storage; GitHub source/config. Colab ücretsiz GPU, tür, VRAM, çalışma süresi/kota garanti değil. Ücretli plan veya alternatif GPU sadece kullanıcı onayı. No always-on runtime, no notebook-only implementation. GPU eğitimi public CI'da yok. Büyük model/ham veri yerine küçük aday ve incremental fine-tune.

## Notebook ve script düzeni

`ml/notebooks/00_environment_check.ipynb`, `01_dataset_audit`, `02_prepare_dataset`, `03_train_detection`, `04_train_segmentation` (if needed), `05_train_scene_analysis`, `06_evaluate_export`. Notebook thin wrapper: approved commit SHA clone/checkout (not floating main), verified dependency install, drive mount explicit user, local scratch stage, CLI calls, persist. No credentials in notebook, clear outputs before commit; no eval sensitive samples in public. Core modules `ml/training/<task>`, `ml/evaluation`, `ml/export`, `ml/preprocessing`; training dependency environment separate from runtime, Colab Python/CUDA compatibility preflight. Record exact versions and git dirty status. Code same on GPU alternatives.

### Run flow

1. GitHub merged/tested commit, approved dataset ID/hash, upstream checkpoint hash, config ID. Preflight confirms GPU available (torch cuda, GPU name/VRAM), CPU RAM, Python/PyTorch/CUDA/driver, free scratch space, dependency versions. No GPU? run safe CPU smoke or mark BLOCKED; do not pretend training.
2. Drive mount with user consent, check dataset rights include cloud storage and processing. Copy needed archive to `/content` local scratch, verify SHA, safe extract and validate manifest. Do not read thousands of tiny files directly via Drive. Stage subset/shards if full data exceeds free disk; measure I/O. No restricted data in Colab without approval.
3. Resolve validated YAML config + CLI overrides, seed, run_id. Dry run shapes and labels, tiny overfit/one-epoch smoke; check loss finite, expected outputs, GPU peak memory, eval works. If OOM lower batch, use gradient accumulation, mixed precision if supported, lower resolution/clip length with recorded config change (new run).
4. Fine-tune: initial pretrained weights; model-native preprocessing/optimizer/learning schedule; head adaptation for new class set. Freeze backbone initially only if appropriate; compare full unfreeze on validation. Train augmentation only; group split frozen. Validation each epoch, early stop on predeclared metric; save best + last. Use class balance/weighted sampling if model supports and only train. No test metrics for choosing hyperparameters.
5. Checkpoint local atomic write, then copy to Drive temp/versioned file, validate checksum/readability, update manifest to newest valid; keep prior valid checkpoint. Every epoch and bounded step/time if long epochs. Recover from last verified checkpoint; exact run config/dataset/source version check. If mismatched, start new run (warm start, not resume). Persist metrics and environment regularly; Colab can stop without warning.
6. Evaluate validation, error analysis, export ONNX or chosen format, compare reference runtime output and metric parity; candidate artifact stored private; local download by user-approved path/hash for target CPU benchmark. Promotion PR contains sanitized manifest, card and metrics, no raw weights unless allowed. Final locked test in M12 only.

## Config schema (illustrative, not chosen training recipe)

```yaml
schema_version: 1
experiment:
  name: detector-baseline
  seed: 42
dataset:
  id: pending-audit
  version: pending
  manifest_sha256: null
model:
  architecture: yolox_nano  # candidate
  pretrained: true
  checkpoint_sha256: null
training:
  image_size: 416
  max_epochs: 50
  batch_size: 16
  learning_rate: 0.0001  # placeholder; use model-native defaults after selection
  optimizer: adamw       # placeholder
  mixed_precision: true
  gradient_accumulation: 1
  early_stopping_patience: 10
checkpoint:
  every_epochs: 1
  keep_periodic: 2
  resume: null
evaluation:
  primary_metric: recall_at_validated_precision
  metrics: [precision, recall, f1, map50, map50_95]
export:
  format: onnx
  validate_parity: true
```

`configs/training/{detection,segmentation,scene_analysis}/...yaml`; resolved config saved per run, schema enforces allowed range/model-specific fields. Example placeholders should fail production train until real manifest/checkpoint supplied. CLI `python -m ml.training.detection --config ...` proposed not implemented. Config paths relative to root or environment; never absolute personal Drive folder path. Record dataset transforms and versions. Seed initial 42; deterministic settings where supported, GPU differences not bit-exact guarantee.

## Experiment plan and budget

- Detector: quick 1–3 epoch smoke; base 30–80 epoch max with early stopping 10–15 candidate, model native learning rate and nearby values; resolution 320/416/640, batch 4–32 constrained by GPU; compare one factor at time, baseline before optimization; FP16 training supported only. Use two or three lightweight candidates, not exhaustive grid. Small-object recall vs speed.
- Scene: pretraining on permitted existing weights, first image feature extractor + GRU/TCN or MoViNet; clip length/sample rate 8/16/32 frames candidate (seconds and FPS recorded), temporal threshold and smoothing on validation. Real temporal annotations necessary for interval eval; avoid overfit surveillance domain. Clip class ≠ scene boundaries. Freeze/unfreeze selective. Memory OOM handling as above.
- Segmenter: start pretrained or bbox mask; fine-tune only audited masks and unmet quality. Inpainting: pretrained OpenCV/LaMa/ProPainter evaluation first, avoid training costly new models. No OCR/audio training until scope approval.
- 30 GPU-hour example planning budget (not Colab quota): 3 smoke, 10.5 detector, 9 scene, 3 segmentation, 4.5 final/export. Reallocate based on measured per-epoch time and resources; log actual hours. If quota tight prioritize one valid detector, one scene baseline, at least two inpainting comparisons. No paid spend automatic. Repeat selected experiments across seeds if feasible; report uncertainty and number of trials, don't fake variance.

## Checkpoint contents and run artifact

Model state, optimizer, scheduler, epoch/global step, AMP scaler, RNG states (Python/NumPy/Torch CPU/CUDA), sampler state if necessary, best validation metric, dataset/config hash, code commit, framework version. Epoch-boundary resume minimum; exact mid-epoch resume only if sampler supports. Never load untrusted checkpoint serialization. Keep `last`, `best`, periodic retention; write hash and completion marker. Verify resume using deliberate short interrupted run before long training. Storage budget and cleanup user-authorized, keep prior approved model and essential thesis evidence.

```text
02-training-runs/detection/<run-id>/
  config.yaml  environment.json  dataset-manifest.json
  metrics.csv  run-summary.json  checksums.sha256
  checkpoints/{last.pt,best.pt,epoch-NNN.pt}
  plots/ logs/ export/
```

Metrics CSV/JSON portable mandatory, TensorBoard optional local, MLflow only if comparison complexity warrants; no tracking SaaS uploads without permission. Log sanitized errors only; public experiment report aggregate. Run summary: commit, dataset/source/weights IDs, times, hardware, seeds, batch/optimizer, metrics, early stop/resume, exported hash and limitation. Model promotion details [06](06-MODEL-STRATEGY.md). Dataset freeze and storage [05](05-DATA-STRATEGY.md).

## M0-WP03 preflight — uygulanan sınır

[00_environment_check.ipynb](../ml/notebooks/00_environment_check.ipynb) thin bootstrap,
[environment_check.py](../scripts/environment_check.py) core inspection ve tiny synthetic
CPU/CUDA smoke içerir. [Profile](../configs/training/preflight.json) inspection-only:
ML package install, Drive mount ve model/data download yoktur. Notebook içindeki
SOURCE_COMMIT full40hex ile stdlib scripti sabitler; root runtime paketi Colab’a pip
install edilmez. [ADR-007](adr/ADR-007-RUNTIME-TRAINING-ENVIRONMENTS.md),
[kaynaklı matris](ENVIRONMENT-COMPATIBILITY.md).

Yerel kontrol: `uv run --locked python scripts/environment_check.py --json preflight-reports/local.json`.
`--require-gpu` gerçek GPU computation PASS değilse exit2 döndürür; bu bir benchmark
değildir. Missing Torch/CUDA NOT RUN; driver-supported CUDA maximum ile Torch CUDA build
ayrı alanlardır. JSON schema1 yalnız allowlisted metadata içerir, özel path/hostname/envdump yok.

Colab: committed notebook’un fullSHA GitHub linkini File → Open notebook → GitHub ile açın
veya rapordaki pinned Colab linkini kullanın. Google oturumunu kullanıcı tamamlar. Runtime
→ Change runtime type → ücretsiz GPU (uygunsa), sonra Run all. Kaynak commit baskısını,
CPU/GPU smoke status/device ve exit code’u kontrol edin; final hücre sanitize JSON’u indirir.
Drive bağlamayın, ücretli runtime seçmeyin. Kaynak notebook’a outputs/execution count kaydetmeyin.
Actual Colab/GPU sonucu [WP03 raporunda](reports/M0-WP03.md); çalıştırılmadıysa hazır sayılmaz.

Inspection profile bir training lockfile değildir. İleride model/data hakları ve task-stack
seçiminden sonra exact Torch/Torchvision/build index/transitive ortam pinleri ve actual
preflight kanıtı aynı training config ile saklanacak; bugünkü değişken Colab preinstalled
ortamının yalnız sürümleri gözlenir. Kapsam dışı notebook/train komutları yukarıda plan kalır.
