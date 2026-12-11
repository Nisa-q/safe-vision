"""Synthetic metadata invariants, rights gates and snapshot history; no media/network."""

import copy
import json
from pathlib import Path
from typing import Any

import pytest

from scripts.check_dataset_registry import (
    DEFAULT,
    DIMENSIONS,
    WEIGHTS,
    RegistryError,
    load_registry,
    main,
    score_total,
    validate_registry,
    validate_transition,
)


@pytest.fixture
def registry() -> dict[str, Any]:
    """Independent fictitious candidate, no real sample or private identifiers."""
    return {
        "schema_version": 1,
        "work_package": "M1-WP01",
        "checked_at": "2026-12-11",
        "sources": [
            {
                "id": "synthetic-doc",
                "url": "https://example.org/dataset",
                "title": "Synthetic provider",
                "kind": "official_docs",
                "published_at": None,
                "checked_at": "2026-12-11",
                "result": "read",
            }
        ],
        "records": [
            {
                "id": "synthetic-shapes",
                "evidence_level": "primary_metadata_only",
                "name": "Synthetic Shapes",
                "version": "1",
                "status": "registered",
                "tasks": ["object_detection"],
                "citation": None,
                "source_ids": ["synthetic-doc"],
                "taxonomy_mappings": [
                    {"source_label": "shape", "proposal_id": "object.neutral", "relation": "direct"}
                ],
                "counts": {
                    "unit": "images",
                    "reported": 10,
                    "verified": None,
                    "unique": None,
                    "notes": "Fictitious provider count.",
                },
                "annotation": {
                    "format": "COCO",
                    "granularity": ["object"],
                    "bbox": True,
                    "mask": False,
                    "frame": False,
                    "interval": False,
                    "notes": "Synthetic documentation, not file inspection.",
                },
                "quality": {
                    "negatives": "Unknown.",
                    "imbalance": "Unknown.",
                    "grouping_leakage": "Check source groups.",
                    "unknowns": ["Quality unknown."],
                },
                "access": {
                    "status": "landing_page_only",
                    "method": "Metadata only.",
                    "restrictions": "No retrieval.",
                },
                "storage": {
                    "archive_bytes": None,
                    "extracted_bytes": None,
                    "estimate_note": "Unmeasured.",
                },
                "rights": {
                    "status": "pending",
                    "layers": {
                        "media": None,
                        "annotation": None,
                        "code": None,
                        "weights": None,
                        "trained_model": None,
                    },
                    "permissions": {key: "unknown" for key in DIMENSIONS},
                    "conditions": "Review needed.",
                    "evidence": [],
                    "approval": {"reviewer": None, "date": None, "evidence": []},
                },
                "ethics": {
                    "status": "pending",
                    "reviewer": None,
                    "date": None,
                    "reason": "Consent review pending.",
                },
                "lifecycle": {
                    "download": "not_downloaded",
                    "technical_validation": "not_run",
                    "canonical": False,
                    "frozen": False,
                    "training_ready": False,
                },
                "scores": {
                    key: {"value": None, "basis": "Unknown.", "evidence": []} for key in WEIGHTS
                },
                "disposition": {"bucket": "fallback", "reason": "Synthetic candidate."},
            }
        ],
    }


def test_committed_registry_contract() -> None:
    data = load_registry(DEFAULT)
    validate_registry(data)
    assert all(entry["lifecycle"]["training_ready"] is False for entry in data["records"])
    assert all(entry["rights"]["approval"]["reviewer"] is None for entry in data["records"])


def test_synthetic_valid_and_unknown_scores(registry: dict[str, Any]) -> None:
    validate_registry(registry)
    assert score_total(registry["records"][0]["scores"]) is None
    scores = {key: {"value": 5} for key in WEIGHTS}
    assert score_total(scores) == 100
    scores["annotation"]["value"] = 0
    assert score_total(scores) == 70


@pytest.mark.parametrize(
    ("section", "field", "value"),
    [
        ("counts", "reported", -1),
        ("counts", "reported", True),
        ("counts", "verified", 1),
        ("counts", "unique", 1),
        ("access", "status", "verified_download"),
        ("annotation", "bbox", "yes"),
        ("annotation", "granularity", ["precise"]),
        ("storage", "archive_bytes", 100),
        ("storage", "extracted_bytes", 100),
        ("lifecycle", "training_ready", True),
        ("lifecycle", "frozen", True),
        ("lifecycle", "download", "downloaded"),
        ("lifecycle", "canonical", True),
        ("lifecycle", "technical_validation", "passed"),
        ("ethics", "status", "invented"),
        ("rights", "permissions", []),
    ],
)
def test_inconsistent_metadata_rejected(
    registry: dict[str, Any], section: str, field: str, value: Any
) -> None:
    registry["records"][0][section][field] = value
    with pytest.raises(RegistryError):
        validate_registry(registry)


def test_missing_duplicate_unknown_source(registry: dict[str, Any]) -> None:
    broken = copy.deepcopy(registry)
    del broken["records"][0]["rights"]
    with pytest.raises(RegistryError, match="fields"):
        validate_registry(broken)
    broken = copy.deepcopy(registry)
    broken["records"].append(copy.deepcopy(broken["records"][0]))
    with pytest.raises(RegistryError, match="duplicate dataset"):
        validate_registry(broken)
    registry["records"][0]["source_ids"] = ["unrecorded-source"]
    with pytest.raises(RegistryError, match="source reference"):
        validate_registry(registry)


def test_rights_hard_gate_cannot_be_scored_away(registry: dict[str, Any]) -> None:
    entry = registry["records"][0]
    entry["scores"] = {
        key: {"value": 5, "basis": "Fictitious.", "evidence": ["synthetic-doc"]} for key in WEIGHTS
    }
    entry["status"] = "rights_approved"
    entry["rights"]["status"] = "approved"
    with pytest.raises(RegistryError, match="rights hard gate"):
        validate_registry(registry)
    entry["rights"]["permissions"] = dict.fromkeys(DIMENSIONS, "permitted")
    entry["rights"]["evidence"] = ["synthetic-doc"]
    with pytest.raises(RegistryError, match="human rights"):
        validate_registry(registry)
    entry["rights"]["approval"] = {
        "reviewer": "synthetic-reviewer",
        "date": "2026-12-11",
        "evidence": ["synthetic-doc"],
    }
    with pytest.raises(RegistryError, match="ethics"):
        validate_registry(registry)
    entry["ethics"] = {
        "status": "approved",
        "reviewer": "synthetic-advisor",
        "date": "2026-12-11",
        "reason": "Synthetic fixture only.",
    }
    validate_registry(registry)
    assert entry["lifecycle"]["training_ready"] is False
    registry["sources"][0]["result"] = "unavailable"
    with pytest.raises(RegistryError, match="unavailable"):
        validate_registry(registry)


def test_restricted_and_excluded_statuses(registry: dict[str, Any]) -> None:
    entry = registry["records"][0]
    entry["rights"]["permissions"]["redistribution"] = "prohibited"
    with pytest.raises(RegistryError, match="prohibited"):
        validate_registry(registry)
    entry["status"] = "restricted"
    entry["rights"]["status"] = "restricted"
    validate_registry(registry)
    entry["ethics"]["status"] = "excluded"
    with pytest.raises(RegistryError, match="excluded"):
        validate_registry(registry)
    entry["status"] = "blocked"
    validate_registry(registry)


def test_snapshot_transition_and_history(registry: dict[str, Any]) -> None:
    current = copy.deepcopy(registry)
    current["records"][0]["status"] = "rejected"
    validate_transition(registry, current)
    with pytest.raises(RegistryError, match="transition"):
        validate_transition(current, registry)
    current = copy.deepcopy(registry)
    current["records"][0]["version"] = "2"
    with pytest.raises(RegistryError, match="distinct record"):
        validate_transition(registry, current)
    current["records"][0]["id"] = "other-candidate"
    with pytest.raises(RegistryError, match="removed"):
        validate_transition(registry, current)


def test_boolean_and_future_evidence(registry: dict[str, Any]) -> None:
    broken = copy.deepcopy(registry)
    broken["records"][0]["lifecycle"]["canonical"] = 0
    with pytest.raises(RegistryError, match="booleans"):
        validate_registry(broken)
    broken = copy.deepcopy(registry)
    broken["records"][0]["ethics"]["date"] = "2027-01-01"
    with pytest.raises(RegistryError, match="future ethics"):
        validate_registry(broken)
    broken = copy.deepcopy(registry)
    broken["records"][0]["rights"]["approval"]["date"] = "2027-01-01"
    with pytest.raises(RegistryError, match="future rights"):
        validate_registry(broken)
    broken = copy.deepcopy(registry)
    broken["records"][0]["scores"]["annotation"] = {
        "value": 5,
        "basis": "Unsupported.",
        "evidence": ["synthetic-doc"],
    }
    broken["sources"][0]["result"] = "unavailable"
    with pytest.raises(RegistryError, match="score evidence unavailable"):
        validate_registry(broken)


def test_bad_score_dates_urls_and_cli(
    registry: dict[str, Any],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    path = tmp_path / "candidate.json"
    path.write_text(json.dumps(registry), encoding="utf-8")
    monkeypatch.setattr("sys.argv", ["registry", str(path), "--previous", str(path)])
    assert main() == 0
    broken = copy.deepcopy(registry)
    broken["sources"][0]["url"] = "file:///private"
    with pytest.raises(RegistryError, match="HTTPS"):
        validate_registry(broken)
    broken = copy.deepcopy(registry)
    broken["checked_at"] = "not-a-date"
    with pytest.raises(RegistryError, match="date"):
        validate_registry(broken)
    registry["records"][0]["scores"]["annotation"]["value"] = 6
    with pytest.raises(RegistryError, match="score"):
        validate_registry(registry)
    path.write_text('{"secret":"SYNTHETIC_PRIVATE_SENTINEL",', encoding="utf-8")
    assert main() == 1
    assert "SYNTHETIC_PRIVATE_SENTINEL" not in capsys.readouterr().out
    path.write_text('{"schema_version":1,"schema_version":2}', encoding="utf-8")
    with pytest.raises(RegistryError, match="duplicate JSON"):
        load_registry(path)
