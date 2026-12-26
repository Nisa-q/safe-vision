# Python / ML compatibility evidence — M0-WP03

Verified: 2026-12-03. This is a candidate investigation, not dependency/model approval.
Levels: **E** actual execution; **M** version-specific package metadata/wheel inventory;
**D** official documentation or pinned upstream source. None of the ML candidates was
installed or executed locally. On 2026-12-11, the pinned preflight actually passed
stdlib CPU, Torch CPU and Torch CUDA on free Colab Tesla T4: Python3.13.18,
Torch2.14.1+cu130, driver580.82.07, driver CUDA maximum13.0 and Torch CUDA build13.0.
Torchvision0.29.1+cu130, NumPy2.4.6 and OpenCV5.1.0.95 are metadata observations;
their imports/operators and all model candidates remain unverified. See
[actual evidence](reports/evidence/M0-WP03-COLAB-2026-12-11.json) and
[scope/provenance](reports/M0-WP03.md). The version-specific matrix below retains
its 2026-12-03 investigation date; it is not a new latest-release survey.

## Environments and recommendation

Keep the working **Python 3.14.2 local service** (E). Recommend **Python 3.12 as the
initial training/export compatibility investigation baseline**, in a separate environment
using the same repository, not another Python distribution. The preflight runs with stdlib
on Python >=3.11; grammar is tested for 3.11, actual local execution is 3.14.2. Colab's
actual Python and installed Torch must be observed rather than assumed or force-downgraded.

A wheel or broad Requires-Python lower bound does not establish an end-to-end compatible
model stack. In particular legacy model recipes below do not justify forcing 3.14 onto
training, and moving the local runtime to 3.12 would not automatically fix them either.
[ADR-007](adr/ADR-007-RUNTIME-TRAINING-ENVIRONMENTS.md) records alternatives and limits.

## Core package matrix — M, not execution

Windows means x64; Linux wheel presence is not proof of the current Colab image/driver.
`cp314` = matching CPython wheel, `abi3` = stable ABI candidate, `py3` = Python 3 wheel
whose transitive native dependencies still require review. GPU support is package/provider
specific. Exact version JSON links preserve the investigation target.

| Component / purpose | Version | Requires-Python | Win x64 / Linux artifacts | CPU / GPU and important constraints | License / source |
|---|---|---|---|---|---|
| torch | 2.15.0 | `>=3.11` | cp314 + cp312 / cp314 + cp312 | CPU and supported CUDA builds exist. Latest PyPI Linux metadata pulls CUDA toolkit 13.2.2, cuDNN 9.26, NCCL and Triton; do not blindly reinstall this in Colab. Driver/build match and actual tensor execution required. | Apache-2.0 AND Apache-2.0 WITH LLVM-exception AND BSD-2-Clause AND BSD-3-Clause AND BSL-1.0 AND ISC AND MIT AND Zlib; [M](https://pypi.org/pypi/torch/2.15.0/json) |
| torchvision | 0.29.2 | `!=3.14.1,>=3.10` | py3 win_amd64 / py3 manylinux x64 | Metadata requires torch >=2.14.0, NumPy and Pillow; version/ops pairing still needs execution, no automatic selection. | BSD; [M](https://pypi.org/pypi/torchvision/0.29.2/json) |
| numpy | 2.5.5 | `>=3.12` | cp314 + cp312 / cp314 + cp312 | CPU numeric library; no CUDA requirement. Latest requires >=3.12, unlike some legacy candidate environments. | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0; [M](https://pypi.org/pypi/numpy/2.5.5/json) |
| opencv-python | 5.1.0.95 | `>=3.6` | cp37-abi3 win_amd64 / cp37-abi3 manylinux | Standard wheels are CPU-oriented, CUDA build not established. Python >=3.9 requires NumPy >=2; legacy NumPy<2 recipes conflict. | Apache 2.0; [M](https://pypi.org/pypi/opencv-python/5.1.0.95/json) |
| onnx | 1.23.2 | `>=3.10` | cp314 + cp312 / cp314 + cp312 | CPU interchange/export; NumPy>=1.23.2, protobuf>=6.31.1, ml_dtypes>=0.5.4. Opset/provider parity untested. | Apache-2.0; [M](https://pypi.org/pypi/onnx/1.23.2/json) |
| onnxruntime | 1.32.0 | `>=3.11` | cp314 + cp312 / cp314 + cp312 | onnxruntime CPU package; CUDA uses a different GPU package/provider with matching CUDA/cuDNN. Do not install CPU/GPU distributions together. | MIT License; [M](https://pypi.org/pypi/onnxruntime/1.32.0/json) |
| openvino | 2026.5.0 | `>=3.11` | cp314 + cp312 / cp314 + cp312 | Intel CPU candidate; GPU needs its own driver/device support. NumPy>=1.16.6,<2.6.0 and openvino-telemetry require review. Official framework validation table is narrower than newest package metadata. | Apache-2.0; [M](https://pypi.org/pypi/openvino/2026.5.0/json) |
| yolox | 0.3.0 | `>=3.6` | sdist only / sdist only | Torch>=1.7, torchvision, pycocotools; source Linux precompiles ops; onnx-simplifier==0.4.10 is an older transitive constraint. Requires-Python >=3.6 is not proof of 3.14 support. | Apache-2.0 upstream (see pinned source); [M](https://pypi.org/pypi/yolox/0.3.0/json) |
| ultralytics | 8.4.226 | `>=3.8` | py3-none-any / py3-none-any | Torch>=1.8; Windows excludes torch2.4.0; torchvision, OpenCV, NumPy; export extras add separate pins. GPU training conditional, CPU inference candidate only. | AGPL-3.0; [M](https://pypi.org/pypi/ultralytics/8.4.226/json) |

## Model implementation candidates — D only

| Candidate / exact source revision | Python/platform evidence | CPU/CUDA and dependency limits | License / open issue |
|---|---|---|---|
| [YOLOX](https://github.com/Megvii-BaseDetection/YOLOX/tree/6ddff4824372906469a7fae2dc3206c7aa4bbaee) `6ddff4824372` | Setup declares >=3.6; source build on Linux, no PyPI wheel at 0.3.0. Windows skips precompiled op path. No modern end-to-end Python matrix. | README supports CPU/GPU demo; training is GPU-oriented. Unpinned broad core requirements + older simplifier pin; no actual install tested. | Apache-2.0 source; weights/data rights separate. |
| [MobileSAM](https://github.com/ChaoningZhang/MobileSAM/tree/f706ad9c4eb7f219c00d9050e46328518ffb65d2) `f706ad9c4eb7` | README Python>=3.8, torch>=1.7, torchvision>=0.8; setup version1.0 has empty mandatory install_requires, so pip metadata alone is insufficient. No dedicated Win wheel verified. | CPU device fallback documented; CUDA recommended. Timm/torch/torchvision API and export extras require candidate-specific review. No weights retrieved. | Apache-2.0 source; checkpoint provenance and redistribution still to verify. |
| [LaMa](https://github.com/advimman/lama/tree/786f5936b27fb3dacd2b1ad799e4de968ea697e7) `786f5936b27f` | Pinned conda recipe Python3.6.13 / CUDA10.2; old Linux build strings. Windows support not established. This recipe cannot be assumed to install on 3.12/3.14. | CPU prediction command exists. pytorch-lightning1.2.9, scikit-image0.17.2, scikit-learn0.24.2 and albumentations0.5.2 are significant legacy constraints. | Apache-2.0 source; referenced code/checkpoints have separate notices/rights. A maintained port or isolation requires a later decision. |
| [ProPainter](https://github.com/sczhou/ProPainter/tree/326782529a63d997cab80ab21439b92ed422b3d3) `326782529a63` | README recommends Python3.8; source requirements torch>=1.7.1 / torchvision>=0.8.2. Current Win/3.14 compatibility not established. | README CUDA>=9.2; GPU-oriented video processing. No validated local CPU runtime claim; old recipe vs current frameworks unresolved. | NTU S-Lab1.0 non-commercial source/model terms; not a permissive-license substitution. Rights review before use. |

## Official references and uncertainties

- [Python version support](https://devguide.python.org/versions/): local runtime version
  is a tested foundation choice, not a training compatibility guarantee.
- [PyTorch installer](https://pytorch.org/get-started/locally/) distinguishes CPU/CUDA builds.
  The rendered installer text and UI can lag the release metadata; version-specific PyPI
  JSON above was used for exact versions/wheel inventories, not the generic page's UI label.
- [Torchvision installation table](https://github.com/pytorch/vision#installation): pairing
  matters. Metadata and generic documentation are not a substitute for actual operator tests.
- [ONNX Runtime installation](https://onnxruntime.ai/docs/install/): provider-specific
  dependencies differ; chosen export/opset/provider parity remains M4/M10 work.
- [OpenVINO requirements](https://docs.openvino.ai/2026/about-openvino/release-notes-openvino/system-requirements.html):
  platform/Python support and fully validated framework versions are different claims.
- [Colab FAQ](https://research.google.com/colaboratory/faq.html): free GPU availability and
  runtime resources vary; choosing a GPU runtime does not prove that code actually uses it.
- [NVIDIA-SMI](https://docs.nvidia.com/deploy/nvidia-smi/index.html): driver-supported CUDA
  maximum differs from `torch.version.cuda`. Preflight reports both, separately.

## Minimal bootstrap and reproducibility boundary

`configs/training/preflight.json` is versioned **inspection-only** configuration: no pip
installs, no model download and no Drive mount. The notebook checks out a full source SHA,
then runs the stdlib CLI using the current Colab interpreter. It records exact observed
package versions, driver/build CUDA, source SHA, dirty-state and profile hash. Missing Torch
or CUDA is NOT RUN, never simulated readiness. The tiny fixed CPU/CUDA tensor calculation
is not a benchmark. No future model catalog or training lockfiles are installed here.

For a future selected training run: approve rights and task stack first; pin the matching
Torch/Torchvision/build index and transitive environment with the training config; preserve
its lock/export and actual preflight report at the approved commit. The current inspection
profile does **not** make Colab's changing preinstalled environment bit-reproducible and does
not approve a training stack. A mismatch with the recommended 3.12 baseline triggers review,
not a silent interpreter migration or OS-policy bypass.

## Essential report schema (version 1)

Fields: timestamp_utc, execution_environment (local/colab/ci), python, os (system/architecture),
cpu.logical_count, ram.total_bytes/available_bytes, disk.temporary_free_bytes, allowlisted
packages, nvidia (status/driver_version/driver_cuda_max/devices name+VRAM), torch
(version/cuda_build/cuda_available/CPU+GPU smoke), stdlib_cpu_smoke, repository
(commit/tracked_changes), compatibility (profile schema/hash, Python observations,
training_stack_approved=false). Unknown measurements are null; smoke is PASS/FAIL/NOT RUN
with a fixed safe code and device. No usernames, hostnames, IPs, device UUIDs, file paths,
Drive identifiers or environment-variable dumps belong in the report.

## M1-WP02 offline ingestion compatibility evidence

Runtime Python3.14.2 is unchanged. Seven shared stdlib ingestion/registry scripts use
per-file Python3.13 formatter targets. Core45d8bb5 / [CI51772060501](https://github.com/Nisa-q/safe-vision/actions/runs/51772060501)
actually selected CPython3.13.18, compiled the import graph and passed synthetic repeat
smoke/index guard. Local3.13 unavailable; user actual CPU-only Colab3.13.18 smoke now PASS, source/syntax/repeat PASS, clean pinned source and7/7 GitHub file hashes verified: [JSON](reports/evidence/M1-WP02-COLAB-SYNTHETIC.json). This is separate
from M0's frozen GPU evidence and does not approve a model/training stack or Drive.
The output-free [CPU ingestion notebook](../ml/notebooks/01_synthetic_ingestion_smoke.ipynb)
pins the tested core SHA; [user steps](datasets/M1-WP02-COLAB-SMOKE.md).
