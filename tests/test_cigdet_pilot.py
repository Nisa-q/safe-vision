"""Own tiny images only; no real payload, network, Drive, or human approval fixture."""

import ast
import io
import json
import stat
from pathlib import Path
from typing import Any

import pytest
from PIL import Image

from scripts import cigdet_pilot
from scripts.canonical_data import digest
from scripts.cigdet_audit import (
    inspect_dataset,
    review_sample,
    verified_files,
    write_private,
    yolo_boxes,
)
from scripts.cigdet_pilot import OfficialRedirect, copy_bounded, pilot_preflight, select_archive
from scripts.cigdet_review import preview, record_review
from scripts.ingestion import IngestionError, Limits


def image_bytes(color: str = "blue") -> bytes:
    out = io.BytesIO()
    Image.new("RGB", (40, 30), color).save(out, format="PNG")
    return out.getvalue()


def fixture(tmp_path: Path) -> tuple[Path, dict[str, Any]]:
    files = {
        "train/images/a.png": image_bytes(),
        "train/labels/a.txt": b"0 .5 .5 .2 .2\n",
        "test/images/alias.png": image_bytes(),
        "test/labels/alias.txt": b"",
        "train/images/missing.png": image_bytes("red"),
        "test/images/bad.png": b"not an image",
        "test/labels/bad.txt": b"0 .5 .5 .2 .2",
        "test/images/invalid.png": image_bytes("green"),
        "test/labels/invalid.txt": b"0 .9 .5 .5 .5\n1 .5 .5 .2 .2",
    }
    payload = tmp_path / "payload"
    manifest: dict[str, Any] = {"files": []}
    for name, content in files.items():
        path = payload / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        manifest["files"].append({"path": name, "bytes": len(content), "sha256": digest(content)})
    return payload, manifest


def test_audit_counts_missing_not_negative_and_leak_risks(tmp_path: Path) -> None:
    root, manifest = fixture(tmp_path)
    audit = inspect_dataset(root, manifest, limits=Limits())
    s = audit["summary"]
    assert s["total_images"] == 5 and s["observed_path_splits"] == {"train": 2, "test": 3}
    assert s["valid_labeled_instances"] == 1 and s["positive_labeled_images"] == 1
    assert s["negative_candidates"] == 1 and s["verified_negatives"] == 0
    assert s["missing_labels"] == 1 and s["empty_labels"] == 1
    assert s["invalid_bbox_records"] == 2 and s["corrupt_images"] == 1
    assert s["instances_per_image"] == {"0": 1, "1": 1}
    assert s["instances_per_image_unknown"] == 3
    assert s["exact_duplicate_groups"] == 1 and s["cross_split_exact_pairs"] == 1
    assert s["exact_annotation_conflict_groups"] == 1
    assert s["near_requires_human_review"] is True and s["training_ready"] is False
    assert s["resolution_distribution"] == {"40x30": 4}
    assert len(review_sample(audit)) == 5
    assert review_sample(audit) == review_sample(audit)


@pytest.mark.parametrize(
    "text",
    [
        "0 .5 .5 .2",
        "1 .5 .5 .2 .2",
        "0 nan .5 .2 .2",
        "0 inf .5 .2 .2",
        "0 .5 .5 0 .2",
        "0 .01 .5 .2 .2",
        "0 .5 .5 1e-9999 .2",
        "0 1.00000000000000000001 .5 .01 .2",
    ],
)
def test_bad_yolo_is_observed_not_repaired(text: str) -> None:
    boxes, invalid = yolo_boxes(text, 40, 30)
    assert boxes == [] and invalid == 1


def test_valid_decimal_edge_and_duplicate_box() -> None:
    boxes, invalid = yolo_boxes("0 .95 .5 .1 1\n0 .95 .5 .1 1", 40, 30)
    assert boxes == [[36, 0, 4, 30]] and invalid == 1
    assert yolo_boxes("", 40, 30) == ([], 0)


@pytest.mark.parametrize("kind", ["extra", "tamper", "missing", "special"])
def test_inventory_rejects_before_file_reads(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kind: str
) -> None:
    root, manifest = fixture(tmp_path)
    if kind == "extra":
        (root / "extra.txt").write_bytes(b"extra")
    elif kind == "tamper":
        (root / "train/images/a.png").write_bytes(b"changed")
    elif kind == "missing":
        (root / "train/labels/a.txt").rename(root / "renamed.txt")
    else:
        original = Path.lstat

        def fake(path: Path, *, follow_symlinks: bool = True) -> Any:
            if path.name == "a.png":
                result = original(path)
                values = list(result)
                values[0] = stat.S_IFIFO | 0o600
                import os

                return os.stat_result(values)
            return original(path)

        monkeypatch.setattr(Path, "lstat", fake)
    with pytest.raises(IngestionError):
        verified_files(root, manifest["files"], Limits())


def test_ambiguous_labels_are_not_accepted(tmp_path: Path) -> None:
    root, manifest = fixture(tmp_path)
    path = root / "train/images/a.txt"
    path.write_bytes(b"")
    manifest["files"].append({"path": "train/images/a.txt", "bytes": 0, "sha256": digest(b"")})
    audit = inspect_dataset(root, manifest, limits=Limits())
    assert audit["summary"]["ambiguous_labels"] == 1
    assert audit["summary"]["positive_labeled_images"] == 0


def test_preview_and_review_do_not_modify_source(tmp_path: Path) -> None:
    root, manifest = fixture(tmp_path)
    audit = inspect_dataset(root, manifest, limits=Limits())
    row = next(r for r in audit["rows"] if r["kind"] == "positive_labeled")
    before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    assert preview(root, row) != preview(root, row, False)
    a = record_review(tmp_path / "reviews", row, "suspicious", "0" * 64)
    b = record_review(tmp_path / "reviews", row, "correct", "0" * 64)
    assert a != b and json.loads(a.read_bytes())["verdict"] == "suspicious"
    assert before == {p: p.read_bytes() for p in before}
    with pytest.raises(IngestionError):
        record_review(tmp_path, row, "approved", "0" * 64)
    with pytest.raises(FileExistsError):
        write_private(a, {})
    (root / row["image_ref"]).write_bytes(b"tampered")
    with pytest.raises(IngestionError):
        preview(root, row)


def test_real_registry_gate_precedes_network_and_payload(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import subprocess

    doc = json.loads(
        subprocess.check_output(
            [
                "git",
                "show",
                "09c4d57c65c60906b4d30b5aa85a1cea740deb26:datasets/registry/candidates.json",
            ]
        )
    )

    def forbidden(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("No network or real path access allowed")

    monkeypatch.setattr(cigdet_pilot.urllib.request, "build_opener", forbidden)
    for authority in (False, True):
        with pytest.raises(IngestionError):
            pilot_preflight(doc, doc, execution_authorized=authority)
        with pytest.raises(IngestionError):
            cigdet_pilot.source_metadata(doc, doc, execution_authorized=authority)
        with pytest.raises(IngestionError):
            cigdet_pilot.download_archive(
                doc, doc, {}, tmp_path / "untouched", execution_authorized=authority
            )
    assert not (tmp_path / "untouched").exists()


def metadata() -> dict[str, Any]:
    return {
        "files": [
            {
                "filename": "dataset.zip",
                "content_details": {
                    "download_url": "https://data.mendeley.com/public-files/datasets/6hyrr8typ7/files/fixture/file_downloaded",
                    "size": 20,
                },
            }
        ]
    }


@pytest.mark.parametrize("mutation", ["rar", "host", "dataset", "size", "checksum", "multiple"])
def test_archive_metadata_fails_closed(mutation: str) -> None:
    m = metadata()
    entry = m["files"][0]
    d = entry["content_details"]
    if mutation == "rar":
        entry["filename"] = "dataset.rar"
    elif mutation == "host":
        d["download_url"] = "https://example.org/file.zip"
    elif mutation == "dataset":
        d["download_url"] = d["download_url"].replace("6hyrr8typ7", "other")
    elif mutation == "size":
        d["size"] = True
    elif mutation == "checksum":
        d["sha256_hash"] = "bad"
    else:
        m["files"].append(entry)
    with pytest.raises(IngestionError):
        select_archive(m)


def test_valid_metadata_distinguishes_unpublished_checksum() -> None:
    selected = select_archive(metadata())
    assert selected["publisher_sha256"] is None and selected["bytes"] == 20


@pytest.mark.parametrize(
    "url",
    [
        "http://data.mendeley.com/",
        "https://example.org/file",
        "https://user:pass@data.mendeley.com/",
        "https://data.mendeley.com:444/x",
    ],
)
def test_unexpected_redirect_rejected(url: str) -> None:
    with pytest.raises(IngestionError):
        OfficialRedirect().redirect_request(None, None, 302, "", None, url)


@pytest.mark.parametrize("data,expected,limit", [(b"123", 2, 4), (b"1", 2, 4), (b"123", 3, 2)])
def test_stream_size_negative(data: bytes, expected: int, limit: int) -> None:
    with pytest.raises(IngestionError):
        copy_bounded(io.BytesIO(data), io.BytesIO(), expected, limit)


def test_stream_exact_size_and_python313_syntax() -> None:
    out = io.BytesIO()
    assert copy_bounded(io.BytesIO(b"123"), out, 3, 3) == 3 and out.getvalue() == b"123"
    for name in ("cigdet_audit.py", "cigdet_pilot.py", "cigdet_review.py"):
        ast.parse(
            (Path(__file__).parents[1] / "scripts" / name).read_text(encoding="utf-8"),
            feature_version=(3, 13),
        )


def test_safe_summary_rejects_private_fields_and_values(tmp_path: Path) -> None:
    from scripts.cigdet_audit import safe_summary

    root, manifest = fixture(tmp_path)
    audit = inspect_dataset(root, manifest, limits=Limits())
    public = safe_summary(audit)
    assert "rows" not in public and "image_ref" not in json.dumps(public)
    audit["summary"]["private_path"] = "private"
    with pytest.raises(IngestionError):
        safe_summary(audit)
    del audit["summary"]["private_path"]
    audit["summary"]["total_images"] = "private"
    with pytest.raises(IngestionError):
        safe_summary(audit)


def test_diverse30_selection_is_deterministic_and_unique(tmp_path: Path) -> None:
    import copy

    root, manifest = fixture(tmp_path)
    audit = inspect_dataset(root, manifest, limits=Limits())
    original = copy.deepcopy(audit["rows"])
    new_rows: list[dict[str, Any]] = []
    for index in range(40):
        row = copy.deepcopy(original[index % len(original)])
        row["sample_id"] = f"synthetic-{index}"
        new_rows.append(row)
    audit["rows"] = new_rows
    selected = review_sample(audit)
    assert len(selected) == len(set(selected)) == 30
    audit["rows"].reverse()
    assert selected == review_sample(audit)


def test_payload_remote_environment_rejects_local_computer() -> None:
    with pytest.raises(IngestionError):
        cigdet_pilot.remote_environment()
