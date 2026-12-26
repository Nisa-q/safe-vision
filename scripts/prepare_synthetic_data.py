"""Offline self-generated WP03 smoke. No external input or real data entry point."""

from __future__ import annotations

import argparse
import json
import stat
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.canonical_data import (
    CanonicalError,
    canonical,
    convert_yolo,
    deduplicate,
    digest,
    encoded,
    make_split,
    require,
)
from scripts.ingestion import IngestionError, Limits, extract_zip


def fixture_image(group: int, positive: bool) -> bytes:
    """Neutral red square or blue lookalike on a group-specific background."""
    values: list[str] = []
    for y in range(8):
        for x in range(8):
            pixel = (
                ((255, 0, 0) if positive else (0, 0, 255))
                if (2 <= x < 6 and 2 <= y < 6)
                else (group + 1, group + 2, group + 3)
            )
            values.extend(str(v) for v in pixel)
    return ("P3\n8 8\n255\n" + " ".join(values) + "\n").encode("ascii")


def _zip(path: Path, files: dict[str, bytes]) -> None:
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_STORED) as archive:
        for name, content in sorted(files.items()):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | 0o600) << 16
            archive.writestr(info, content)


def synthetic_smoke(
    output: Path, *, seed: int = 42, ratios: tuple[int, int, int] = (70, 15, 15)
) -> dict[str, Any]:
    output = output.absolute()
    require(
        not any(p.is_symlink() or p.is_junction() for p in (output, *output.parents)),
        "Linked output path forbidden.",
    )
    git_roots = [p for p in (output, *output.parents) if (p / ".git").exists()]
    if git_roots:
        relative = output.relative_to(git_roots[0])
        require(
            bool(relative.parts) and relative.parts[0] in {"ingestion-runs", ".tools"},
            "Use an ignored synthetic output directory.",
        )
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".wp03-", dir=output) as temp:
        root = Path(temp)
        files: dict[str, bytes] = {}
        groups: dict[str, str] = {}
        for group in range(20):
            for positive in (True, False):
                sid = f"g{group:02d}-{'positive' if positive else 'negative'}"
                files[f"images/{sid}.ppm"] = fixture_image(group, positive)
                files[f"labels/{sid}.txt"] = b"0 0.5 0.5 0.5 0.5\n" if positive else b""
                groups[sid] = f"family-{group:02d}"
        for group in range(2):
            original, alias = f"g{group:02d}-positive", f"alias-{group:02d}"
            files[f"images/{alias}.ppm"] = files[f"images/{original}.ppm"]
            files[f"labels/{alias}.txt"] = files[f"labels/{original}.txt"]
            groups[alias] = f"alias-source-{group:02d}"
        source = root / "source.zip"
        _zip(source, files)
        source_hash = digest(source.read_bytes())
        provenance = {"candidate_id": "synthetic-shapes-wp03", "scope": "synthetic_only"}
        source_manifest = extract_zip(
            source,
            source_hash,
            root / "source-staging",
            provenance,
            synthetic=True,
            limits=Limits(),
        )
        staged = root / "source-staging" / source_hash / "payload"
        samples = [
            convert_yolo(
                sid,
                group,
                (staged / f"images/{sid}.ppm").read_bytes(),
                (staged / f"labels/{sid}.txt").read_text(encoding="ascii"),
            )
            for sid, group in sorted(groups.items())
        ]
        document = canonical(samples)
        dedup = deduplicate(document)
        split = make_split(document, seed=seed, ratios=ratios)
        summary = {
            "schema_version": 1,
            "work_package": "M1-WP03",
            "synthetic": True,
            "real_data_access": False,
            "drive_access": False,
            "training_access": False,
            "training_ready": False,
            "source_sha256": source_hash,
            "implementation_sha256_lf": {
                name: digest(
                    (Path(__file__).parent / name).read_text(encoding="utf-8").encode("utf-8")
                )
                for name in ("canonical_data.py", "prepare_synthetic_data.py", "ingestion.py")
            },
            "canonical_sha256": digest(encoded(document)),
            "split_sha256": digest(encoded(split)),
            "original_samples": len(samples),
            "unique_samples": dedup["unique_media"],
            "duplicate_aliases": len(samples) - dedup["unique_media"],
            "positive_originals": sum(s["kind"] == "positive" for s in samples),
            "negative_originals": sum(s["kind"] == "negative" for s in samples),
            "group_counts": split["group_counts"],
            "unique_sample_counts": split["unique_sample_counts"],
            "leakage_check": "PASS",
            "seed": seed,
            "ratios": list(ratios),
        }
        files.update(
            {
                "canonical.json": encoded(document),
                "dedup.json": encoded(dedup),
                "splits.json": encoded(split),
                "summary.json": encoded(summary),
                "source-manifest.json": encoded(source_manifest),
            }
        )
        archive = root / "prepared.zip"
        _zip(archive, files)
        archive_hash = digest(archive.read_bytes())
        extract_zip(archive, archive_hash, output, provenance, synthetic=True, limits=Limits())
        return {**summary, "artifact_sha256": archive_hash}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--ratios", type=int, nargs=3, default=(70, 15, 15))
    parser.add_argument("--require-python-313", action="store_true")
    args = parser.parse_args()
    if args.require_python_313 and sys.version_info[:2] != (3, 13):
        print("NOT RUN: Python 3.13 required.")
        return 2
    try:
        result = synthetic_smoke(args.output, seed=args.seed, ratios=tuple(args.ratios))
        print(json.dumps(result, sort_keys=True))
    except (CanonicalError, IngestionError, OSError, ValueError):
        print("FAIL: synthetic preparation rejected; raw input and paths omitted.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
