"""Version 1 canonical preparation for our neutral synthetic fixtures only."""

from __future__ import annotations

import hashlib
import json
import math
import re
from decimal import Decimal, InvalidOperation
from typing import Any

FOLDS = ("train", "validation", "test")
CLASS_MAP = {"0": "synthetic_red_square"}


class CanonicalError(ValueError):
    """Fixed diagnostics, without input paths or media contents."""


def require(ok: bool, reason: str) -> None:
    if not ok:
        raise CanonicalError(reason)


def encoded(value: Any) -> bytes:
    return (
        json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
    ).encode("ascii")


def digest(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _object(value: Any) -> bool:
    return isinstance(value, dict)


def _array(value: Any) -> bool:
    return isinstance(value, list)


def _identifier(value: Any) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", value) is not None


def _hash(value: Any) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def _dimensions(media: bytes) -> tuple[int, int]:
    require(len(media) <= 65536, "Synthetic image exceeds budget.")
    try:
        parts = media.decode("ascii").split()
        require(
            len(parts) >= 4 and parts[0] == "P3" and parts[3] == "255",
            "Invalid synthetic PPM header.",
        )
        width, height = int(parts[1]), int(parts[2])
        require(0 < width <= 64 and 0 < height <= 64, "Invalid image dimensions.")
        require(len(parts) == 4 + width * height * 3, "Invalid pixel count.")
        require(all(0 <= int(p) <= 255 for p in parts[4:]), "Invalid pixel value.")
    except (UnicodeError, ValueError, IndexError):
        raise CanonicalError("Invalid synthetic image.") from None
    return width, height


def convert_yolo(
    sample_id: str,
    source_group_id: str,
    media: bytes,
    label: str | None,
    *,
    completeness: str = "complete",
) -> dict[str, Any]:
    """Convert normalized YOLO center boxes to absolute pixel xywh, without clipping."""
    require(_identifier(sample_id) and _identifier(source_group_id), "Invalid identity.")
    require(completeness in {"complete", "partial", "unknown"}, "Invalid completeness.")
    require(label is not None, "Missing label is not a verified negative.")
    assert label is not None
    require(len(label) <= 8192, "Synthetic label exceeds budget.")
    width, height = _dimensions(media)
    boxes: list[dict[str, Any]] = []
    try:
        for line in label.splitlines():
            if not line.strip():
                continue
            parts = line.split()
            require(len(parts) == 5 and parts[0] == "0", "Invalid YOLO class or columns.")
            cx, cy, w, h = [Decimal(v) for v in parts[1:]]
            require(all(v.is_finite() for v in (cx, cy, w, h)), "Non-finite YOLO box.")
            x, y = cx - w / 2, cy - h / 2
            require(
                w > 0 and h > 0 and x >= 0 and y >= 0 and x + w <= 1 and y + h <= 1,
                "YOLO box outside image.",
            )
            coords = [float(x * width), float(y * height), float(w * width), float(h * height)]
            require(coords[2] > 0 and coords[3] > 0, "Unrepresentable box area.")
            boxes.append({"class_id": 0, "bbox_xywh": coords})
    except (InvalidOperation, OverflowError, ValueError):
        raise CanonicalError("Invalid YOLO annotation.") from None
    boxes.sort(key=encoded)
    require(len({encoded(b) for b in boxes}) == len(boxes), "Repeated annotation box.")
    kind = ("positive" if boxes else "negative") if completeness == "complete" else "unknown"
    return {
        "sample_id": sample_id,
        "source_group_id": source_group_id,
        "media_sha256": digest(media),
        "label_sha256": digest(label.encode("utf-8")),
        "width": width,
        "height": height,
        "completeness": completeness,
        "kind": kind,
        "boxes": boxes,
        "image_ref": f"images/{sample_id}.ppm",
        "label_ref": f"labels/{sample_id}.txt",
    }


def canonical(samples: list[dict[str, Any]]) -> dict[str, Any]:
    result = {
        "schema_version": 1,
        "work_package": "M1-WP03",
        "synthetic": True,
        "origin": "self_generated_neutral_fixture",
        "training_ready": False,
        "class_map_version": "synthetic-v1",
        "class_map": dict(CLASS_MAP),
        "coordinate_format": "absolute_pixel_xywh",
        "samples": samples,
    }
    validate_canonical(result)
    result["samples"] = sorted(samples, key=lambda s: s["sample_id"])
    return result


def validate_canonical(document: Any) -> None:
    require(_object(document), "Canonical document must be an object.")
    require(
        set(document)
        == {
            "schema_version",
            "work_package",
            "synthetic",
            "origin",
            "training_ready",
            "class_map_version",
            "class_map",
            "coordinate_format",
            "samples",
        },
        "Invalid canonical fields.",
    )
    require(
        type(document["schema_version"]) is int
        and document["schema_version"] == 1
        and document["work_package"] == "M1-WP03"
        and document["synthetic"] is True
        and document["origin"] == "self_generated_neutral_fixture"
        and document["training_ready"] is False
        and document["class_map"] == CLASS_MAP
        and document["class_map_version"] == "synthetic-v1"
        and document["coordinate_format"] == "absolute_pixel_xywh",
        "Invalid canonical contract.",
    )
    samples: Any = document["samples"]
    require(_array(samples) and 0 < len(samples) <= 100, "Invalid sample budget.")
    seen: set[str] = set()
    for sample in samples:
        require(
            _object(sample)
            and set(sample)
            == {
                "sample_id",
                "source_group_id",
                "media_sha256",
                "label_sha256",
                "width",
                "height",
                "completeness",
                "kind",
                "boxes",
                "image_ref",
                "label_ref",
            },
            "Invalid sample fields.",
        )
        sid = sample["sample_id"]
        require(_identifier(sid) and _identifier(sample["source_group_id"]), "Invalid identity.")
        require(sid not in seen, "Repeated sample identity.")
        seen.add(sid)
        require(
            sample["image_ref"] == f"images/{sid}.ppm"
            and sample["label_ref"] == f"labels/{sid}.txt",
            "Invalid payload references.",
        )
        require(_hash(sample["media_sha256"]) and _hash(sample["label_sha256"]), "Invalid hash.")
        width, height = sample["width"], sample["height"]
        require(
            type(width) is int and type(height) is int and 0 < width <= 64 and 0 < height <= 64,
            "Invalid image dimensions.",
        )
        coverage = sample["completeness"]
        require(
            isinstance(coverage, str) and coverage in {"complete", "partial", "unknown"},
            "Invalid completeness.",
        )
        boxes = sample["boxes"]
        require(_array(boxes) and len(boxes) <= 100, "Invalid boxes.")
        for box in boxes:
            require(
                _object(box)
                and set(box) == {"class_id", "bbox_xywh"}
                and type(box["class_id"]) is int
                and box["class_id"] == 0,
                "Invalid canonical class.",
            )
            coords = box["bbox_xywh"]
            require(
                _array(coords)
                and len(coords) == 4
                and all(type(v) in (int, float) and math.isfinite(v) for v in coords),
                "Invalid box coordinates.",
            )
            x, y, w, h = coords
            require(
                x >= 0 and y >= 0 and w > 0 and h > 0 and x + w <= width and y + h <= height,
                "Canonical box outside image.",
            )
        require(
            boxes == sorted(boxes, key=encoded) and len({encoded(b) for b in boxes}) == len(boxes),
            "Non-canonical box ordering.",
        )
        kind = ("positive" if boxes else "negative") if coverage == "complete" else "unknown"
        require(sample["kind"] == kind, "Annotation completeness contradicts kind.")


def deduplicate(document: dict[str, Any]) -> dict[str, Any]:
    validate_canonical(document)
    groups: dict[str, list[dict[str, Any]]] = {}
    for sample in document["samples"]:
        groups.setdefault(sample["media_sha256"], []).append(sample)
    aliases: dict[str, str] = {}
    for members in groups.values():
        signatures = {
            encoded({k: s[k] for k in ("width", "height", "completeness", "boxes")})
            for s in members
        }
        require(len(signatures) == 1, "Exact duplicate annotation conflict.")
        representative = min(s["sample_id"] for s in members)
        aliases.update({s["sample_id"]: representative for s in members})
    return {
        "schema_version": 1,
        "algorithm": "exact_sha256",
        "synthetic": True,
        "aliases": dict(sorted(aliases.items())),
        "unique_media": len(groups),
        "training_ready": False,
    }


def _components(document: dict[str, Any]) -> list[list[str]]:
    # Union both relations; duplicate bridges can merge otherwise distinct source families.
    parent = {s["sample_id"]: s["sample_id"] for s in document["samples"]}

    def root(sid: str) -> str:
        while parent[sid] != sid:
            sid = parent[sid]
        return sid

    for key in ("source_group_id", "media_sha256"):
        first: dict[str, str] = {}
        for sample in document["samples"]:
            sid = sample["sample_id"]
            other = first.setdefault(sample[key], sid)
            a, b = sorted((root(sid), root(other)))
            parent[b] = a
    groups: dict[str, list[str]] = {}
    for sid in sorted(parent):
        groups.setdefault(root(sid), []).append(sid)
    return sorted(groups.values())


def make_split(
    document: dict[str, Any], *, seed: int = 42, ratios: tuple[int, int, int] = (70, 15, 15)
) -> dict[str, Any]:
    dedup = deduplicate(document)
    require(type(seed) is int and 0 <= seed <= 2**32 - 1, "Invalid split seed.")
    require(
        len(ratios) == 3 and all(type(r) is int and r > 0 for r in ratios) and sum(ratios) == 100,
        "Invalid split ratios.",
    )
    require(
        all(s["completeness"] == "complete" for s in document["samples"]),
        "Incomplete annotation cannot enter split.",
    )
    groups = _components(document)
    counts = [len(groups) * r // 100 for r in ratios]
    remaining = len(groups) - sum(counts)
    order = sorted(range(3), key=lambda i: (-(len(groups) * ratios[i] % 100), i))
    for i in order[:remaining]:
        counts[i] += 1
    require(all(n > 0 for n in counts), "Insufficient independent groups for requested folds.")
    groups.sort(key=lambda g: digest(encoded([seed, g])))
    assignments: dict[str, str] = {}
    start = 0
    for fold, count in zip(FOLDS, counts, strict=True):
        for members in groups[start : start + count]:
            assignments.update({sid: fold for sid in members})
        start += count
    aliases: dict[str, str] = dedup["aliases"]
    folds = {
        f: sorted(sid for sid, rep in aliases.items() if sid == rep and assignments[sid] == f)
        for f in FOLDS
    }
    result = {
        "schema_version": 1,
        "canonical_sha256": digest(encoded(canonical(document["samples"]))),
        "synthetic": True,
        "seed": seed,
        "ratios": list(ratios),
        "ratio_unit": "connected_source_duplicate_group",
        "group_counts": dict(zip(FOLDS, counts, strict=True)),
        "assignments": dict(sorted(assignments.items())),
        "folds": folds,
        "unique_sample_counts": {f: len(v) for f, v in folds.items()},
        "class_balance_claimed": False,
        "training_ready": False,
    }
    assert_no_leakage(document, result)
    return result


def assert_no_leakage(document: dict[str, Any], split: dict[str, Any]) -> None:
    dedup = deduplicate(document)
    require(
        set(split)
        == {
            "schema_version",
            "synthetic",
            "canonical_sha256",
            "seed",
            "ratios",
            "ratio_unit",
            "group_counts",
            "assignments",
            "folds",
            "unique_sample_counts",
            "class_balance_claimed",
            "training_ready",
        },
        "Invalid split fields.",
    )
    require(
        type(split["schema_version"]) is int
        and split["schema_version"] == 1
        and type(split["seed"]) is int
        and 0 <= split["seed"] <= 2**32 - 1
        and _array(split["ratios"])
        and len(split["ratios"]) == 3
        and all(type(r) is int and r > 0 for r in split["ratios"])
        and sum(split["ratios"]) == 100
        and split["ratio_unit"] == "connected_source_duplicate_group"
        and split["class_balance_claimed"] is False
        and split["synthetic"] is True,
        "Invalid split configuration.",
    )
    require(
        all(s["completeness"] == "complete" for s in document["samples"]),
        "Incomplete annotation cannot enter split.",
    )
    assignments: Any = split.get("assignments")
    require(
        _object(assignments) and set(assignments) == set(dedup["aliases"]),
        "Split sample coverage mismatch.",
    )
    require(
        all(isinstance(f, str) and f in FOLDS for f in assignments.values()),
        "Invalid fold assignment.",
    )
    require(
        split.get("training_ready") is False
        and split.get("canonical_sha256") == digest(encoded(canonical(document["samples"]))),
        "Split provenance mismatch.",
    )
    for key in ("source_group_id", "media_sha256"):
        seen: dict[str, str] = {}
        for sample in document["samples"]:
            fold = assignments[sample["sample_id"]]
            require(
                seen.setdefault(sample[key], fold) == fold, "Cross-fold source/duplicate leakage."
            )
    group_counts = {f: 0 for f in FOLDS}
    for members in _components(document):
        group_counts[assignments[members[0]]] += 1
    require(split.get("group_counts") == group_counts, "Split group counts mismatch.")
    groups = _components(document)
    ratios = split["ratios"]
    counts = [len(groups) * r // 100 for r in ratios]
    order = sorted(range(3), key=lambda i: (-(len(groups) * ratios[i] % 100), i))
    for i in order[: len(groups) - sum(counts)]:
        counts[i] += 1
    groups.sort(key=lambda g: digest(encoded([split["seed"], g])))
    expected_assignments: dict[str, str] = {}
    start = 0
    for fold, count in zip(FOLDS, counts, strict=True):
        for members in groups[start : start + count]:
            expected_assignments.update({sid: fold for sid in members})
        start += count
    require(assignments == expected_assignments, "Split assignments do not match configuration.")

    expected = {
        f: sorted(
            sid for sid, rep in dedup["aliases"].items() if sid == rep and assignments[sid] == f
        )
        for f in FOLDS
    }
    require(
        split.get("folds") == expected and all(expected.values()),
        "Representative coverage mismatch.",
    )
    require(
        split.get("unique_sample_counts") == {f: len(v) for f, v in expected.items()},
        "Split counts mismatch.",
    )
