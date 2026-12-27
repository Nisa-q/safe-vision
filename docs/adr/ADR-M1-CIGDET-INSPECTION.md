# ADR-M1-CIGDET-INSPECTION — private inspection adapter

Status: IMPLEMENTED preparation; real execution/manager acceptance PENDING.
Scoped ID avoids parallel numeric ADR collisions; existing ADR010/011 unchanged.
M1-WP02/03 continuation, issues5/6; REQ-01/02/15/17. No M1-WP04/new synthetic package.

Use standalone Python3.13/3.14 inspection modules, a pinned output-free CPU notebook
and existing stdlib bounded ZIP extractor/rights transition validator. Payload only
remote Colab scratch then verified private Drive raw copy. No transport from cloud
to the user's PC/GitHub, no model/weight/ML framework. Safe publication is numeric
allowlisted aggregate only, with actual source hashes and no row/image/path fields.

Keep WP02 default Limits unchanged; explicit pilot ceiling256MiB archive/16MiB file/
512MiB expanded/2500members/ratio100,20MP/image. These are NOT measured sizes.
Unknown API shape/archive type/size/redirect/403 stops; never relax/rename silently.
Normal official UI metadata can be explicitly supplied by user without bypass or
credentials, under the same source/version/ZIP/size and existing rights preflight.
A computed SHA without publisher checksum is not independent authenticity evidence.

WP03 converter is intentionally synthetic P3/red-square-only: do not relabel real
images synthetic to reuse it. Reuse digest/JSON primitives and extractor; separate
observation schema handles JPEG/PNG/BMP/WebP decoding, YOLO errors, duplicates and
review candidates. Preserve original train/test paths; no canonical promotion/split
rewrite/freeze/training-ready. Empty label is a negative candidate, missing label unknown.
8x8 average hash is near-duplicate triage with false positives/negatives, not proof.

Pillow13.0.0 is the only new dev/test image-decoder dependency (MIT-CMU per upstream
[license](https://pillow.readthedocs.io/en/stable/about.html#license)); locked in uv.lock,
no runtime dependency. Colab installs the same pinned wheel only if needed. Required
3.13 docs CI also installs this small decoder and executes own-image smoke; old
seven-file Colab report contract unchanged. ipywidgets8 is a Colab-host prerequisite;
viewer imports dynamically, no new runtime frontend/ML framework dependency.

Rights declarations, owner execution authority and institution applicability remain
separate. [Policy proposal](../datasets/CIGDET-INSPECTION-POLICY-PROPOSAL.md) is NOT
APPLIED: no invented human ethics/approval, no redundant CC BY provider request.
Existing registry gate stays until manager decides the scope-specific policy.

## Manager activation

Internal scope policy is now accepted/recorded under ADR008's strictly bounded
CigDet review_basis. The earlier NOT APPLIED paragraph is a preparation snapshot.
Actual human evidence/conditions and mandatory-barrier/revocation controls remain;
no general or institutional ethics clearance. Source mapping and DAG state safeguards
are part of the same PR60, not a new package. [Activation](../reports/M1-CIGDET-ACTIVATION.md).

## Owner-authorized manual archive intake

Owner now permits their normal official browser download to temporary local storage
and private Drive incoming for CigDet v1 only. This is an explicit transport exception
to the earlier blanket local-copy statement, not agent payload authorization. Remote
CPU processing, private output and current size/extraction limits stay unchanged.
A small stdlib adapter reuses existing scoped preflight and extractor; no dependency
or acquisition service. Exact incoming filename, regular-file/link checks before read,
bounded immutable fresh copy, change detection, ZIP recognition, hash/size receipt;
CRC is checked only in bounded extraction, never an unbounded pre-scan. No overwrite.

ipywidgets8 is an inspection-only Colab host dependency: conditional pinned8.1.9 wheel
install then explicit restart if missing/wrong major. Existing8.x is accepted; not a
backend runtime dependency. Upstream [PyPI](https://pypi.org/project/ipywidgets/8.1.9/)
metadata declares BSD3-Clause; no project dependency/lockfile change required.
Source/contracts cannot certify real Colab frontend behavior; user run remains pending.
