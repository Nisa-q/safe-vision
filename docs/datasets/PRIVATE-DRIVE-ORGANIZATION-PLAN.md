# Private Drive organization — user preference, NOT EXECUTED

This preferred proposal updates the naming direction of earlier ingestion plans;
it creates no remote folders and grants no OAuth, upload or dataset permission.
All real Drive/ingestion work remains NOT RUN. [WP02 manual gates](M1-WP02-INGESTION-PLAN.md).

```text
SafeVision/
  datasets/raw/
  datasets/interim/
  datasets/processed/
  datasets/annotations/
  datasets/masks/
  datasets/splits/
  models/pretrained/
  models/checkpoints/
  models/exported/
  experiments/object_detection/
  experiments/scene_detection/
  experiments/inpainting/
  reports/dataset_audits/
  reports/benchmarks/
```

Within dataset roots use <dataset-id>/<source-version>/<category>/<artifact-version>/;
raw archives immutable by SHA256, annotation versions separate from raw/source version.
Processed and split manifests reference original archive/file hashes, canonical schema,
class-map, annotation version, generation/source groups, seed/config and code revision.
Mask manifests reference source image plus instance/annotation version. Dataset category
labels remain proposed until taxonomy approval; never mix real candidate IDs with the
neutral synthetic fixture. Duplicate aliases reference original source records.

Models use <adapter-id>/<model-version>/ and manifests linking code/checkpoint/data
rights separately, dataset/split and artifact hashes. Experiments use <run-id>/ with
config/environment/input revisions; audits and benchmarks link the exact manifests.
No model exists or is installed in this task. Do not store OAuth tokens in manifests.

Manual sequence, only after separate authorization: provider/advisor rights and ethics
review → approved small remote CPU staging → checksum/safe extraction/audit → approved
private Drive location/access test → verified copy plus manifest. No wholesale local
archive download. DVC remains deferred: deterministic stdlib manifests suffice now;
remote access evidence and actual scale must justify any later dependency.

Pilot implementation: initialize_drive creates all listed folders after user Colab
mount consent, without overwriting files/sharing changes. Raw archives use dataset/
version/hash; interim manifests and private reports use unique run IDs. This is
implemented preparation only; actual creation/mount still NOT RUN. [User steps](CIGDET-COLAB-INSPECTION.md).

## CigDet manual incoming exception

Owner uploads the official browser-downloaded CigDet_dataset.zip only to
MyDrive/SafeVision/incoming. This untrusted incoming area is separate from verified
content-addressed datasets/raw/cigdet-v1/1/<sha>. Colab validates and copies without
modifying incoming; existing verified raw is hash/size/type checked, never overwritten.
All existing dataset/version/category/manifest and model/experiment folders retained.
User manages temporary transport copies under pilot-only retention; agent deletes none.
