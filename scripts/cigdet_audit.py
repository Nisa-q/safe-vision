"""Private observation-only image/YOLO audit; never promotes canonical/training state."""

from __future__ import annotations

import hashlib
import json
import math
import stat
import statistics
import warnings
from collections import Counter
from decimal import Decimal, InvalidOperation, localcontext
from pathlib import Path
from typing import Any, cast

from PIL import Image, UnidentifiedImageError

from scripts.canonical_data import digest, encoded
from scripts.ingestion import IngestionError, Limits, require

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
PIXEL_LIMIT = 20_000_000


def no_links(path: Path) -> None:
    require(
        not any(p.is_symlink() or p.is_junction() for p in (path, *path.parents)),
        "Linked private path forbidden.",
    )


def verified_files(payload: Path, files: list[dict[str, Any]], limits: Limits) -> list[Path]:
    """Inventory types before reading; require exact manifest coverage and hashes."""
    no_links(payload)
    pending: list[Path] = [payload]
    found: list[Path] = []
    count = 0
    while pending:
        current = pending.pop()
        no_links(current)
        mode = current.lstat().st_mode
        require(stat.S_ISDIR(mode) or stat.S_ISREG(mode), "Special file forbidden.")
        count += 1
        require(count <= limits.members * 10, "Private inventory exceeds budget.")
        if stat.S_ISDIR(mode):
            pending.extend(current.iterdir())
        else:
            found.append(current)
    expected = {f["path"]: f for f in files}
    require(len(expected) == len(files) and len(files) <= limits.members, "Bad file inventory.")
    require(
        {p.relative_to(payload).as_posix() for p in found} == set(expected),
        "Manifest coverage mismatch.",
    )
    total = 0
    for path in found:
        item = expected[path.relative_to(payload).as_posix()]
        size = path.stat().st_size
        require(size == item["bytes"] and size <= limits.file_bytes, "File size mismatch.")
        total += size
        require(total <= limits.total_bytes, "Audit byte budget exceeded.")
        with path.open("rb") as stream:
            h = hashlib.file_digest(stream, "sha256").hexdigest()
        require(h == item["sha256"], "File checksum mismatch.")
    return sorted(found)


def yolo_boxes(text: str, width: int, height: int) -> tuple[list[list[float]], int]:
    """Observe bad lines separately; missing/invalid labels never become negatives."""
    require(len(text) <= 262144, "Label exceeds inspection budget.")
    boxes: list[list[float]] = []
    invalid = 0
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            parts = line.split()
            require(len(parts) == 5 and parts[0] == "0", "Bad annotation class/columns.")
            require(all(len(p) <= 64 for p in parts[1:]), "Oversized coordinate.")
            with localcontext() as context:
                context.prec = 256
                cx, cy, w, h = [Decimal(p) for p in parts[1:]]
                require(
                    all(v.is_finite() and abs(v.adjusted()) <= 100 for v in (cx, cy, w, h)),
                    "Bad coordinate.",
                )
                x, y = cx - w / 2, cy - h / 2
                require(
                    w > 0 and h > 0 and x >= 0 and y >= 0 and x + w <= 1 and y + h <= 1,
                    "Out-of-image box.",
                )
                box = [float(x * width), float(y * height), float(w * width), float(h * height)]
                require(
                    all(math.isfinite(v) for v in box) and box[2] > 0 and box[3] > 0,
                    "Unrepresentable box.",
                )
            require(box not in boxes, "Repeated box.")
            boxes.append(box)
        except (ValueError, InvalidOperation, OverflowError):
            invalid += 1
    return boxes, invalid


def _split(path: Path) -> str:
    names = set(p.lower() for p in path.parts[:-1])
    matches = names & {"train", "test", "valid", "validation"}
    return next(iter(matches)) if len(matches) == 1 else "unknown"


def _label(image: Path, files: set[Path]) -> tuple[Path | None, bool]:
    choices = {image.with_suffix(".txt")}
    parts = list(image.parts)
    for i, part in enumerate(parts[:-1]):
        if part.lower() in {"images", "image"}:
            alternate = parts.copy()
            alternate[i] = "labels" if part.lower() == "images" else "label"
            choices.add(Path(*alternate).with_suffix(".txt"))
    hits = sorted(choices & files)
    return (hits[0] if len(hits) == 1 else None), len(hits) > 1


def class_mapping(files: list[Path], payload: Path) -> dict[str, Any]:
    """Require real class-name metadata AND consistent observed annotation IDs."""
    import re

    declarations: list[list[str]] = []
    evidence: list[dict[str, str]] = []
    observed: set[int] = set()
    for path in files:
        name = path.name.lower()
        if name not in {
            "classes.txt",
            "obj.names",
            "classes.names",
            "data.yaml",
            "data.yml",
            "dataset.yaml",
        }:
            if path.suffix.lower() == ".txt":
                for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
                    parts = line.split()
                    if len(parts) == 5 and parts[0].isdigit():
                        observed.add(int(parts[0]))
            continue
        require(path.stat().st_size <= 65536, "Class metadata exceeds budget.")
        text = path.read_text(encoding="utf-8", errors="replace")
        if path.suffix.lower() in {".yaml", ".yml"}:
            match = re.search(r"(?m)^names:\s*\[([^]\n]+)\]\s*(?:#.*)?$", text)
            if match:
                names = [v.strip().strip("\"'").lower() for v in match[1].split(",")]
            else:
                match = re.search(r"(?m)^names:\s*\n[ \t]+0:\s*([A-Za-z]+)[ \t]*$", text)
                other = re.search(r"(?m)^[ \t]+[1-9][0-9]*:", text)
                names = [match[1].lower()] if match and not other else []
        else:
            names = [
                line.strip().lower()
                for line in text.splitlines()
                if line.strip() and not line.lstrip().startswith("#")
            ]
        if path.suffix.lower() in {".yaml", ".yml"}:
            count = re.search(r"(?m)^nc:\s*([0-9]+)\s*$", text)
            if count and int(count[1]) != 1:
                names = []
        declarations.append(names)
        evidence.append(
            {"path": path.relative_to(payload).as_posix(), "sha256": digest(path.read_bytes())}
        )
    target = {"cigarette", "cigarettes", "sigara"}
    verified = bool(declarations) and all(
        len(names) == 1 and names[0] in target for names in declarations
    )
    status = (
        "VERIFIED" if verified and observed <= {0} else "CONFLICT" if declarations else "UNVERIFIED"
    )
    return {
        "status": status,
        "class0_is_cigarette": status == "VERIFIED",
        "observed_class_ids": sorted(observed),
        "metadata_evidence": evidence,
    }


def inspect_dataset(
    payload: Path,
    manifest: dict[str, Any],
    *,
    limits: Limits,
    small_area_fraction: float = 0.01,
    near_distance: int = 4,
) -> dict[str, Any]:
    require(
        0 < small_area_fraction < 1 and type(near_distance) is int and 0 <= near_distance <= 8,
        "Invalid audit configuration.",
    )
    files = verified_files(payload, manifest["files"], limits)
    images = [p for p in files if p.suffix.lower() in IMAGE_SUFFIXES]
    require(0 < len(images) <= 1500, "Image count outside CPU audit budget.")
    inventory = set(files)
    mapping = class_mapping(files, payload)
    rows: list[dict[str, Any]] = []
    used_labels: set[Path] = set()
    for image in images:
        relative = image.relative_to(payload)
        label, ambiguous = _label(image, inventory)
        row: dict[str, Any] = {
            "sample_id": digest(relative.as_posix().encode())[:24],
            "image_ref": relative.as_posix(),
            "split": _split(relative),
            "image_sha256": digest(image.read_bytes()),
            "width": None,
            "height": None,
            "corrupt": False,
            "orientation_warning": False,
            "boxes": [],
            "invalid_boxes": 0,
            "label_state": "ambiguous" if ambiguous else "missing",
            "label_ref": None,
            "kind": "unknown",
            "small_boxes": 0,
            "average_hash": None,
        }
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                with Image.open(image) as im:
                    require(im.format in {"JPEG", "PNG", "BMP", "WEBP"}, "Unsupported image.")
                    width, height = im.size
                    require(
                        width * height <= PIXEL_LIMIT,
                        "Image pixel/frame budget exceeded.",
                    )
                    im.verify()
                with Image.open(image) as im:
                    require(getattr(im, "n_frames", 1) == 1, "Animated image forbidden.")
                    im.load()
                    row["orientation_warning"] = im.getexif().get(274, 1) != 1
                    row["width"], row["height"] = im.size
                    gray: Any = im.convert("L")
                    pixels: bytes = gray.resize((8, 8), Image.Resampling.BILINEAR).tobytes()
                    mean = sum(pixels) / 64
                    row["average_hash"] = sum((v >= mean) << i for i, v in enumerate(pixels))
        except (
            OSError,
            ValueError,
            UnidentifiedImageError,
            Image.DecompressionBombError,
            Image.DecompressionBombWarning,
        ):
            row["corrupt"] = True
        if label is not None:
            used_labels.add(label)
            row["label_ref"] = label.relative_to(payload).as_posix()
            try:
                text = label.read_text(encoding="utf-8")
                row["label_state"] = "empty" if not text.strip() else "present"
                if not row["corrupt"]:
                    boxes, invalid = yolo_boxes(text, row["width"], row["height"])
                    row["boxes"], row["invalid_boxes"] = boxes, invalid
                    if invalid:
                        row["label_state"] = "invalid"
                    elif boxes:
                        row["kind"] = "positive_labeled"
                    else:
                        row["kind"] = "negative_candidate"
                    row["small_boxes"] = sum(
                        b[2] * b[3] / (row["width"] * row["height"]) < small_area_fraction
                        for b in boxes
                    )
            except (UnicodeError, IngestionError):
                row["label_state"] = "invalid"
                row["invalid_boxes"] += 1
        rows.append(row)
    exact: dict[str, list[str]] = {}
    for row in rows:
        exact.setdefault(row["image_sha256"], []).append(row["sample_id"])
    duplicates = [v for v in exact.values() if len(v) > 1]
    near: list[list[str]] = []
    near_total = 0
    cross_exact = 0
    cross_near = 0
    for i, a in enumerate(rows):
        for b in rows[i + 1 :]:
            cross = a["split"] != b["split"] and "unknown" not in {a["split"], b["split"]}
            if a["image_sha256"] == b["image_sha256"]:
                cross_exact += int(cross)
            elif (
                a["average_hash"] is not None
                and b["average_hash"] is not None
                and (a["average_hash"] ^ b["average_hash"]).bit_count() <= near_distance
            ):
                near_total += 1
                cross_near += int(cross)
                if len(near) < 500:
                    near.append([a["sample_id"], b["sample_id"]])
    exact_conflicts = sum(
        len({encoded(r["boxes"]) for r in rows if r["sample_id"] in members}) > 1
        for members in duplicates
    )
    eligible = [r for r in rows if r["kind"] in {"positive_labeled", "negative_candidate"}]
    boxes = [b for r in rows for b in r["boxes"]]
    areas = [b[2] * b[3] / (r["width"] * r["height"]) for r in rows for b in r["boxes"]]
    summary = {
        "schema_version": 2,
        "dataset": "cigdet-v1",
        "class_mapping_status": mapping["status"],
        "class0_is_cigarette": mapping["class0_is_cigarette"],
        "cigarette_instances": len(boxes) if mapping["class0_is_cigarette"] else None,
        "training_ready": False,
        "inspection_only": True,
        "total_images": len(rows),
        "observed_path_splits": dict(sorted(Counter(r["split"] for r in rows).items())),
        "valid_labeled_instances": len(boxes),
        "instances_per_image_unknown": len(rows) - len(eligible),
        "exact_annotation_conflict_groups": exact_conflicts,
        "instances_per_image": dict(
            sorted(Counter(str(len(r["boxes"])) for r in eligible).items())
        ),
        "positive_labeled_images": sum(r["kind"] == "positive_labeled" for r in rows),
        "negative_candidates": sum(r["kind"] == "negative_candidate" for r in rows),
        "verified_negatives": 0,
        "empty_labels": sum(r["label_state"] == "empty" for r in rows),
        "missing_labels": sum(r["label_state"] == "missing" for r in rows),
        "ambiguous_labels": sum(r["label_state"] == "ambiguous" for r in rows),
        "invalid_label_images": sum(r["label_state"] == "invalid" for r in rows),
        "invalid_bbox_records": sum(r["invalid_boxes"] for r in rows),
        "corrupt_images": sum(r["corrupt"] for r in rows),
        "orientation_warnings": sum(r["orientation_warning"] for r in rows),
        "resolution_distribution": dict(
            sorted(Counter(f"{r['width']}x{r['height']}" for r in rows if not r["corrupt"]).items())
        ),
        "bbox_width_px": distribution([b[2] for b in boxes]),
        "bbox_height_px": distribution([b[3] for b in boxes]),
        "bbox_area_fraction": distribution(areas),
        "small_area_threshold": small_area_fraction,
        "small_object_ratio": sum(a < small_area_fraction for a in areas) / len(areas)
        if areas
        else None,
        "exact_duplicate_groups": len(duplicates),
        "exact_duplicate_aliases": sum(len(v) - 1 for v in duplicates),
        "cross_split_exact_pairs": cross_exact,
        "near_candidate_pairs": near_total,
        "cross_split_near_pairs": cross_near,
        "near_method": "average_hash_8x8_hamming",
        "near_distance": near_distance,
        "near_requires_human_review": True,
        "orphan_labels": sum(
            p.suffix.lower() == ".txt"
            and p not in used_labels
            and p.relative_to(payload).as_posix()
            not in {e["path"] for e in mapping["metadata_evidence"]}
            for p in files
        ),
        "all_annotations_manually_verified": False,
    }
    return {
        "summary": summary,
        "rows": rows,
        "duplicate_groups": duplicates,
        "near_candidates": near,
        "near_list_truncated": near_total > len(near),
        "class_mapping": mapping,
    }


def distribution(values: list[float]) -> dict[str, float | int | None]:
    ordered = sorted(values)
    return {
        "count": len(values),
        "min": min(values) if values else None,
        "median": statistics.median(ordered) if values else None,
        "p95": ordered[max(0, math.ceil(len(values) * 0.95) - 1)] if values else None,
        "max": max(values) if values else None,
    }


def review_sample(audit: dict[str, Any], count: int = 30) -> list[str]:
    """Round-robin strata then stable hash ordering; fewer than30 is reported honestly."""
    rows = sorted(audit["rows"], key=lambda r: digest(encoded([42, r["sample_id"]])))
    strata: dict[str, list[str]] = {}
    duplicate_ids = {sid for group in audit["duplicate_groups"] for sid in group}
    for row in rows:
        tag = (
            "suspect"
            if row["corrupt"] or row["label_state"] in {"missing", "invalid", "ambiguous"}
            else "small"
            if row["small_boxes"]
            else "duplicate"
            if row["sample_id"] in duplicate_ids
            else row["kind"]
        )
        strata.setdefault(row["split"] + ":" + tag, []).append(row["sample_id"])
    selected: list[str] = []
    while any(strata.values()) and len(selected) < count:
        for key in sorted(strata):
            if strata[key] and len(selected) < count:
                selected.append(strata[key].pop(0))
    return selected


def write_private(path: Path, value: Any) -> None:
    no_links(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as writer:
        writer.write(encoded(value))


SAFE_FIELDS = frozenset(
    """schema_version dataset training_ready inspection_only total_images
class_mapping_status class0_is_cigarette cigarette_instances
observed_path_splits valid_labeled_instances instances_per_image_unknown
exact_annotation_conflict_groups
instances_per_image positive_labeled_images negative_candidates verified_negatives empty_labels
missing_labels ambiguous_labels invalid_label_images invalid_bbox_records corrupt_images
orientation_warnings resolution_distribution bbox_width_px bbox_height_px bbox_area_fraction
small_area_threshold small_object_ratio exact_duplicate_groups exact_duplicate_aliases
cross_split_exact_pairs near_candidate_pairs cross_split_near_pairs near_method near_distance
near_requires_human_review orphan_labels all_annotations_manually_verified""".split()
)


def safe_summary(audit: dict[str, Any]) -> dict[str, Any]:
    """Strict aggregate-only export; no rows, filenames, image hashes, paths or manual notes."""
    import re

    summary = audit["summary"]
    require(set(summary) == set(SAFE_FIELDS), "Aggregate schema changed; privacy review needed.")
    flags = {
        "training_ready": False,
        "inspection_only": True,
        "near_requires_human_review": True,
        "all_annotations_manually_verified": False,
    }
    strings = {"dataset": "cigdet-v1", "near_method": "average_hash_8x8_hamming"}

    def numbers(value: Any) -> None:
        if type(value) is dict:
            for key, child in cast(dict[Any, Any], value).items():
                require(
                    isinstance(key, str)
                    and re.fullmatch(
                        r"(?:[0-9]+(?:x[0-9]+)?|train|test|valid|validation|unknown|min|median|p95|max|count)",
                        key,
                    )
                    is not None,
                    "Private or unknown histogram key.",
                )
                numbers(child)
        else:
            require(
                value is None
                or (type(value) in (int, float) and math.isfinite(value) and value >= 0),
                "Non-numeric aggregate value.",
            )

    require(
        summary["class_mapping_status"] in {"VERIFIED", "UNVERIFIED", "CONFLICT"},
        "Invalid mapping status.",
    )
    require(
        summary["class0_is_cigarette"] is (summary["class_mapping_status"] == "VERIFIED"),
        "Mapping claim mismatch.",
    )
    require(
        summary["cigarette_instances"]
        == (summary["valid_labeled_instances"] if summary["class0_is_cigarette"] else None),
        "Unverified cigarette count.",
    )
    for key, value in summary.items():
        if key in {"class_mapping_status", "class0_is_cigarette"}:
            continue
        if key in flags:
            require(value is flags[key], "Aggregate readiness/review flag mismatch.")
        elif key in strings:
            require(value == strings[key], "Unexpected aggregate label.")
        else:
            numbers(value)
    return json.loads(encoded(summary))
