"""Canonical contract, conflict, transitive leakage and repeatable synthetic tests."""

import ast
import copy
import json
from pathlib import Path
from typing import Any

import pytest

from scripts.canonical_data import (
    CanonicalError,
    assert_no_leakage,
    canonical,
    convert_yolo,
    deduplicate,
    encoded,
    make_split,
    validate_canonical,
)
from scripts.ingestion import IngestionError
from scripts.prepare_synthetic_data import fixture_image, synthetic_smoke


def sample(
    sid: str = "a",
    group: str = "family",
    index: int = 0,
    label: str | None = "0 0.5 0.5 0.5 0.5",
    completeness: str = "complete",
) -> dict[str, Any]:
    return convert_yolo(sid, group, fixture_image(index, True), label, completeness=completeness)


def dataset() -> dict[str, Any]:
    return canonical([sample(f"s{i:02d}", f"family-{i:02d}", i) for i in range(20)])


def test_pixel_xywh_conversion_and_boundary() -> None:
    assert sample()["boxes"] == [{"class_id": 0, "bbox_xywh": [2.0, 2.0, 4.0, 4.0]}]
    assert sample(label="0 .95 .5 .1 1")["boxes"][0]["bbox_xywh"] == [7.2, 0, 0.8, 8]
    assert sample(label="0 .5 .5 1 1")["boxes"][0]["bbox_xywh"] == [0, 0, 8, 8]


@pytest.mark.parametrize(
    "label",
    [
        None,
        "0 .5 .5 .5",
        "1 .5 .5 .5 .5",
        "0 nan .5 .5 .5",
        "0 inf .5 .5 .5",
        "0 -.1 .5 .5 .5",
        "0 .9 .5 .5 .5",
        "0 .5 .5 0 .5",
        "0 .5 .5 -1 .5",
        "0 .5 .5 1e-9999 .5",
        "0 .5 .5 .5 .5\n0 .5 .5 .5 .5",
    ],
)
def test_invalid_yolo_rejected(label: str | None) -> None:
    with pytest.raises(CanonicalError):
        sample(label=label)


@pytest.mark.parametrize("completeness", ["partial", "unknown"])
def test_incomplete_never_becomes_negative(completeness: str) -> None:
    s = sample(label="", completeness=completeness)
    assert s["kind"] == "unknown"
    with pytest.raises(CanonicalError, match="Incomplete"):
        make_split(canonical([s]))
    assert sample(label="")["kind"] == "negative"


@pytest.mark.parametrize(
    "media",
    [
        b"",
        b"P3 0 8 255",
        b"P3 8 8 255 0",
        b"P3 1 1 255 256 0 0",
        b"P3 1 1 255 0 0 x",
        b"P6 1 1 255 0 0 0",
    ],
)
def test_corrupt_images_rejected(media: bytes) -> None:
    with pytest.raises(CanonicalError):
        convert_yolo("a", "g", media, "")


@pytest.mark.parametrize(
    "field,value",
    [
        ("width", True),
        ("height", "8"),
        ("width", 0),
        ("media_sha256", "bad"),
        ("image_ref", "../private.ppm"),
        ("kind", "negative"),
        ("completeness", "missing"),
        ("source_group_id", "../../secret"),
    ],
)
def test_sample_contract_rejects_mutations(field: str, value: Any) -> None:
    s = sample()
    s[field] = value
    with pytest.raises(CanonicalError):
        canonical([s])


@pytest.mark.parametrize(
    "field,value",
    [
        ("synthetic", False),
        ("training_ready", True),
        ("schema_version", True),
        ("schema_version", 2),
        ("class_map", {"1": "cigarette"}),
        ("extra", True),
    ],
)
def test_version_and_synthetic_boundary(field: str, value: Any) -> None:
    document = canonical([sample()])
    document[field] = value
    with pytest.raises(CanonicalError):
        validate_canonical(document)


@pytest.mark.parametrize(
    "coords",
    [[True, 0, 1, 1], [float("nan"), 0, 1, 1], [0, 0, float("inf"), 1], [0, 0, 9, 1], [0, 0, 0, 1]],
)
def test_invalid_canonical_box(coords: list[Any]) -> None:
    s = sample()
    s["boxes"][0]["bbox_xywh"] = coords
    with pytest.raises(CanonicalError):
        canonical([s])


def test_duplicate_id_and_unknown_fields() -> None:
    with pytest.raises(CanonicalError):
        canonical([sample(), sample()])
    s = sample()
    s["undocumented"] = 1
    with pytest.raises(CanonicalError):
        canonical([s])


def test_exact_duplicate_preserves_alias_and_blocks_conflict() -> None:
    document = canonical([sample("b", "g2"), sample("a", "g1")])
    result = deduplicate(document)
    assert result["aliases"] == {"a": "a", "b": "a"}
    assert len(document["samples"]) == 2
    document["samples"][1] = sample("b", "g2", label="")
    with pytest.raises(CanonicalError, match="conflict"):
        deduplicate(document)


def test_label_order_and_whitespace_do_not_create_conflicts() -> None:
    label = "0 .25 .25 .1 .1\n0 .75 .75 .1 .1"
    a = sample("a", label=label)
    b = sample("b", label="\n" + "\n".join(reversed(label.splitlines())) + "\n")
    assert a["label_sha256"] != b["label_sha256"]
    assert deduplicate(canonical([a, b]))["unique_media"] == 1


def test_deterministic_split_and_transitive_components() -> None:
    document = dataset()
    # Same media bridges family-00 to family-01; a second duplicate bridges family-01 to 02.
    document["samples"] += [sample("bridge-a", "family-01", 0), sample("bridge-b", "family-02", 1)]
    split = make_split(document)
    assignments = split["assignments"]
    assert len({assignments[s] for s in ("s00", "s01", "s02", "bridge-a", "bridge-b")}) == 1
    assert_no_leakage(document, split)
    assert encoded(make_split(canonical(list(reversed(document["samples"]))))) == encoded(split)
    assert make_split(document, seed=43)["assignments"] != assignments
    assert sum(split["group_counts"].values()) == 18
    assert split["class_balance_claimed"] is False


def test_default_group_ratios_and_reported_counts() -> None:
    split = make_split(dataset())
    assert split["group_counts"] == {"train": 14, "validation": 3, "test": 3}
    assert split["unique_sample_counts"] == split["group_counts"]
    assert split["training_ready"] is False


@pytest.mark.parametrize("count", [1, 2, 3])
def test_insufficient_groups_fail_instead_of_inventing_balance(count: int) -> None:
    with pytest.raises(CanonicalError, match="Insufficient"):
        make_split(canonical(dataset()["samples"][:count]))


@pytest.mark.parametrize(
    "seed,ratios",
    [
        (True, (70, 15, 15)),
        (-1, (70, 15, 15)),
        (42, (70, 15, 14)),
        (42, (100, 0, 0)),
        (42, (True, 49, 50)),
    ],
)
def test_invalid_split_config(seed: int, ratios: tuple[int, int, int]) -> None:
    with pytest.raises(CanonicalError):
        make_split(dataset(), seed=seed, ratios=ratios)


@pytest.mark.parametrize(
    "mutation", ["missing", "extra", "representative", "count", "provenance", "duplicate", "source"]
)
def test_leakage_and_manifest_tampering(mutation: str) -> None:
    document = dataset()
    document["samples"].extend(
        [sample("alias", "alias-family", 0), sample("sibling", "family-00", 30)]
    )
    split = make_split(document)
    tampered = copy.deepcopy(split)
    if mutation == "missing":
        del tampered["assignments"]["alias"]
    elif mutation == "extra":
        tampered["assignments"]["unknown"] = "train"
    elif mutation == "representative":
        tampered["folds"]["train"].append("alias")
    elif mutation == "count":
        tampered["unique_sample_counts"]["train"] += 1
    elif mutation == "provenance":
        tampered["canonical_sha256"] = "0" * 64
    else:
        sid = "alias" if mutation == "duplicate" else "sibling"
        old = tampered["assignments"]["s00"]
        tampered["assignments"][sid] = "test" if old != "test" else "train"
    with pytest.raises(CanonicalError):
        assert_no_leakage(document, tampered)


def test_end_to_end_repeatable_and_tamper_fail_closed(tmp_path: Path) -> None:
    a = synthetic_smoke(tmp_path / "first")
    assert a == synthetic_smoke(tmp_path / "second") == synthetic_smoke(tmp_path / "first")
    assert a["original_samples"] == 42 and a["unique_samples"] == 40
    assert a["duplicate_aliases"] == 2
    assert a["unique_sample_counts"] == {"train": 28, "validation": 6, "test": 6}
    assert not any(
        a[k] for k in ("training_ready", "real_data_access", "drive_access", "training_access")
    )
    payload = tmp_path / "first" / a["artifact_sha256"] / "payload"
    document = json.loads((payload / "canonical.json").read_bytes())
    assert_no_leakage(document, json.loads((payload / "splits.json").read_bytes()))
    (payload / "canonical.json").write_bytes(b"tampered")
    with pytest.raises(IngestionError):
        synthetic_smoke(tmp_path / "first")
    assert (payload / "canonical.json").read_bytes() == b"tampered"


def test_git_output_boundary_and_python313_syntax(tmp_path: Path) -> None:
    (tmp_path / ".git").mkdir()
    with pytest.raises(CanonicalError, match="ignored"):
        synthetic_smoke(tmp_path / "data")
    assert not (tmp_path / "data").exists()
    for name in ("canonical_data.py", "prepare_synthetic_data.py"):
        ast.parse(
            (Path(__file__).parents[1] / "scripts" / name).read_text(), feature_version=(3, 13)
        )


@pytest.mark.parametrize("mutation", ["groups", "seed", "ratios", "schema", "extra"])
def test_split_configuration_tampering(mutation: str) -> None:
    document = dataset()
    split = make_split(document)
    if mutation == "groups":
        split["group_counts"]["train"] += 1
    elif mutation == "seed":
        split["seed"] = True
    elif mutation == "ratios":
        split["ratios"] = [100, 0, 0]
    elif mutation == "schema":
        split["schema_version"] = 2
    else:
        split["extra"] = "unreviewed"
    with pytest.raises(CanonicalError):
        assert_no_leakage(document, split)


@pytest.mark.parametrize("mutation", ["missing_id", "mixed_id", "seed", "ratios", "synthetic"])
def test_contract_and_config_binding(mutation: str) -> None:
    document = dataset()
    if mutation == "missing_id":
        del document["samples"][0]["sample_id"]
    elif mutation == "mixed_id":
        document["samples"][0]["sample_id"] = 12
    if mutation in {"missing_id", "mixed_id"}:
        with pytest.raises(CanonicalError):
            canonical(document["samples"])
        return
    split = make_split(document)
    if mutation == "seed":
        split["seed"] = 43
    elif mutation == "ratios":
        split["ratios"] = [60, 20, 20]
    else:
        split["synthetic"] = False
    with pytest.raises(CanonicalError):
        assert_no_leakage(document, split)
