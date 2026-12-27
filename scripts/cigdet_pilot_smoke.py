"""Offline CI decoder/audit smoke on tiny self-generated images, never CigDet."""

import io
import json
import sys
import tempfile
import zipfile
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PIL import Image

from scripts.canonical_data import digest
from scripts.check_dataset_registry import DEFAULT, load_registry
from scripts.cigdet_audit import inspect_dataset, safe_summary
from scripts.cigdet_manual import copy_manual_zip, manual_authority
from scripts.cigdet_pilot import pilot_preflight
from scripts.ingestion import Limits, extract_zip


def main() -> int:
    registry = load_registry(DEFAULT)
    pilot_preflight(registry, registry, execution_authorized=True)
    manual_authority(registry, registry, execution_authorized=True)
    with tempfile.TemporaryDirectory(prefix="inspection-unit-fixture-") as temporary:
        root = Path(temporary)
        output = io.BytesIO()
        Image.new("RGB", (20, 20), "blue").save(output, format="PNG")
        archive = root / "fixture.zip"
        with zipfile.ZipFile(archive, "w") as writer:
            writer.writestr("train/images/shape.png", output.getvalue())
            writer.writestr("train/labels/shape.txt", "0 .5 .5 .2 .2")
        sha = digest(archive.read_bytes())
        copied, copied_sha, copied_bytes = copy_manual_zip(archive, root / "manual")
        assert copied_sha == sha and copied_bytes == archive.stat().st_size
        assert copied.read_bytes() == archive.read_bytes()
        manifest = extract_zip(
            archive,
            sha,
            root / "stage",
            {"candidate_id": "synthetic-shapes", "scope": "synthetic_only"},
            synthetic=True,
            limits=Limits(),
        )
        audit = inspect_dataset(root / "stage" / sha / "payload", manifest, limits=Limits())
        summary = safe_summary(audit)
        assert summary["total_images"] == summary["valid_labeled_instances"] == 1
        assert summary["training_ready"] is False
        print(
            json.dumps(
                {
                    "synthetic_fixture": True,
                    "real_data_accessed": False,
                    "python": sys.version.split()[0],
                    "decoder_audit": "PASS",
                    "manual_copy": "PASS",
                    "recorded_scope_preflight": "PASS",
                }
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
