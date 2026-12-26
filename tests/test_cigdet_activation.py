"""Actual recorded manager scope and synthetic negative mutations; no real media/I/O."""

import copy
import json
import subprocess
from pathlib import Path
from typing import Any

import pytest

from scripts.check_dataset_registry import (
    DEFAULT,
    load_registry,
    validate_registry,
    validate_transition,
)
from scripts.cigdet_audit import class_mapping
from scripts.cigdet_pilot import pilot_preflight
from scripts.cigdet_session import PARENTS, InspectionSession
from scripts.dataset_rights import SCOPES, approved_operations
from scripts.ingestion import IngestionError, preflight
from scripts.registry_validation import RegistryError


def current() -> dict[str, Any]:
    return load_registry(DEFAULT)


def test_actual_scope_activates_only_four_cigdet_operations() -> None:
    doc = current()
    prior = json.loads(
        subprocess.check_output(
            [
                "git",
                "show",
                "09c4d57c65c60906b4d30b5aa85a1cea740deb26:datasets/registry/candidates.json",
            ]
        )
    )
    validate_transition(prior, doc)
    gate = pilot_preflight(doc, doc, execution_authorized=True)
    assert gate["candidate_id"] == "cigdet-v1"
    for record in doc["records"]:
        if record["id"] == "cigdet-v1":
            assert approved_operations(record) == SCOPES["private_cloud_pilot"]
            assert (
                record["ethics"]
                == next(r for r in prior["records"] if r["id"] == record["id"])["ethics"]
            )
        else:
            assert record == next(r for r in prior["records"] if r["id"] == record["id"])
            with pytest.raises(IngestionError):
                preflight(doc, record["id"], "private_cloud_pilot")
    with pytest.raises(IngestionError):
        pilot_preflight(doc, doc, execution_authorized=False)


@pytest.mark.parametrize(
    "mutation",
    [
        "dataset",
        "version",
        "scope",
        "basis",
        "manager",
        "owner",
        "assessment",
        "controls",
        "institution",
        "blocked",
        "conditional",
        "reviewer",
        "permission",
        "license-as-manager",
        "duplicate-authority",
    ],
)
def test_narrow_review_cannot_expand_or_manufacture_ethics(mutation: str) -> None:
    doc = current()
    record = next(r for r in doc["records"] if r["id"] == "cigdet-v1")
    entry = record["rights"]["decisions"][-1]
    project = entry["project_review"]
    if mutation == "dataset":
        record["id"] = "another-dataset"
    elif mutation == "version":
        record["version"] = "2"
    elif mutation == "scope":
        entry["scopes"] = ["academic_training_evaluation"]
    elif mutation == "basis":
        entry["review_basis"] = "general-approval"
    elif mutation in {"manager", "owner", "assessment"}:
        project[
            {
                "manager": "manager_authority",
                "owner": "owner_authority",
                "assessment": "assessment",
            }[mutation]
        ] = "unknown-evidence"
    elif mutation == "license-as-manager":
        project["manager_authority"] = "cigdet"
        entry["evidence"].append("cigdet")
    elif mutation == "duplicate-authority":
        project["manager_authority"] = project["owner_authority"]
    elif mutation == "controls":
        project["controls"].pop()
    elif mutation == "institution":
        project["institution_status"] = "APPROVED"
    elif mutation == "blocked":
        project["mandatory_blocks"] = ["cloud_storage"]
    elif mutation == "conditional":
        record["rights"]["condition_checks"][0]["status"] = "pending"
    elif mutation == "reviewer":
        entry["reviewer"] = None
    else:
        record["rights"]["permissions"]["inspection"] = "prohibited"
    with pytest.raises(RegistryError):
        validate_registry(doc)


def test_revocation_stops_preflight_and_keeps_history() -> None:
    doc = current()
    record = next(r for r in doc["records"] if r["id"] == "cigdet-v1")
    old = record["rights"]["decisions"][-1]
    revoked = copy.deepcopy(old)
    revoked.update(id="test-revoked", status="revoked", supersedes=old["id"])
    record["rights"]["decisions"].append(revoked)
    record["rights"]["status"] = "restricted"
    record["status"] = "restricted"
    validate_registry(doc)
    with pytest.raises(IngestionError):
        preflight(doc, "cigdet-v1", "private_cloud_pilot")


@pytest.mark.parametrize(
    "step", ["environment", "drive", "folders", "preflight", "download", "audit", "quality"]
)
def test_rerun_failure_invalidates_successful_descendants(step: str) -> None:
    session = InspectionSession()
    for name in PARENTS:
        assert session.run(name, lambda: "old successful fixture")

    def failure() -> None:
        raise ValueError("private diagnostic")

    assert not session.run(step, failure)
    assert session.state["report"] is False and "report" not in session.values
    assert session.state["viewer"] is False and "viewer" not in session.values
    called: list[bool] = []
    assert not session.run("report", lambda: called.append(True))
    assert not called


def test_successful_rerun_also_invalidates_old_output() -> None:
    session = InspectionSession()
    for name in PARENTS:
        assert session.run(name, lambda: object())
    assert session.run("preflight", lambda: "new scope result")
    assert not session.state["download"] and "download" not in session.values
    assert not session.state["report"] and "report" not in session.values


def test_mapping_requires_class_metadata_not_just_zero_labels(tmp_path: Path) -> None:
    p = tmp_path / "label.txt"
    p.write_text("0 .5 .5 .2 .2")
    assert class_mapping([p], tmp_path)["status"] == "UNVERIFIED"
    classes = tmp_path / "classes.txt"
    classes.write_text("cigarette\n")
    assert class_mapping([p, classes], tmp_path)["class0_is_cigarette"] is True
    p.write_text("1 .5 .5 .2 .2")
    assert class_mapping([p, classes], tmp_path)["status"] == "CONFLICT"
    p.write_text("0 .5 .5 .2 .2")
    classes.write_text("person\n")
    assert class_mapping([p, classes], tmp_path)["class0_is_cigarette"] is False


@pytest.mark.parametrize(
    "text", ["names: [cigarette]", "names:\n  0: cigarette", "names: ['cigarette']"]
)
def test_safe_one_class_metadata_subset(tmp_path: Path, text: str) -> None:
    p = tmp_path / "data.yaml"
    p.write_text(text)
    assert class_mapping([p], tmp_path)["status"] == "VERIFIED"


def test_conflicting_nc_does_not_verify_mapping(tmp_path: Path) -> None:
    path = tmp_path / "data.yaml"
    path.write_text("nc: 2\nnames: [cigarette]")
    assert class_mapping([path], tmp_path)["class0_is_cigarette"] is False


@pytest.mark.parametrize("metadata", [None, "cigarette", "person"])
def test_aggregate_cigarette_count_only_when_actual_metadata_confirms(
    tmp_path: Path, metadata: str | None
) -> None:
    from PIL import Image

    from scripts.canonical_data import digest
    from scripts.cigdet_audit import inspect_dataset, safe_summary
    from scripts.ingestion import Limits

    image = tmp_path / "shape.png"
    Image.new("RGB", (20, 20), "blue").save(image)
    (tmp_path / "shape.txt").write_text("0 .5 .5 .2 .2")
    if metadata is not None:
        (tmp_path / "classes.txt").write_text(metadata)
    files = [
        {"path": p.name, "bytes": p.stat().st_size, "sha256": digest(p.read_bytes())}
        for p in tmp_path.iterdir()
    ]
    audit = inspect_dataset(tmp_path, {"files": files}, limits=Limits())
    summary = safe_summary(audit)
    assert summary["valid_labeled_instances"] == 1
    assert summary["cigarette_instances"] == (1 if metadata == "cigarette" else None)
    assert summary["class0_is_cigarette"] is (metadata == "cigarette")
    assert summary["orphan_labels"] == 0
    assert "metadata_evidence" not in summary
