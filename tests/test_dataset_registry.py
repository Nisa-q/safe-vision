"""Synthetic metadata invariants, rights gates and snapshot history; no media/network."""

import copy
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

from scripts.check_dataset_registry import (
    BOOTSTRAP_DIGEST,
    BOOTSTRAP_PATH,
    DEFAULT,
    WEIGHTS,
    RegistryError,
    baseline_from_git,
    fingerprint,
    load_registry,
    main,
    score_total,
    validate_registry,
    validate_transition,
)
from scripts.dataset_rights import DIMENSIONS, SCOPES, approved_operations, required_operations


@pytest.fixture
def registry() -> dict[str, Any]:
    """Independent fictitious candidate, no real sample or private identifiers."""
    return {
        "schema_version": 2,
        "work_package": "M1-WP01",
        "revisions": [],
        "checked_at": "2026-12-11",
        "sources": [
            {
                "id": "synthetic-doc",
                "supersedes": None,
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
                "purpose": "academic_research",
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
                    "provider_page": "read",
                    "payload": "not_attempted",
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
                    "legacy_permissions": None,
                    "decisions": [],
                    "condition_checks": [],
                },
                "ethics": {
                    "status": "pending",
                    "reviewer": None,
                    "date": None,
                    "reason": "Consent review pending.",
                    "evidence": [],
                    "operations": [],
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
    for entry in data["records"]:
        approved = approved_operations(entry)
        project = [
            d
            for d in entry["rights"]["decisions"]
            if d.get("review_basis") == "cigdet-private-inspection-v1" and d["status"] == "approved"
        ]
        if project:
            assert entry["id"] == "cigdet-v1" and approved == SCOPES["private_cloud_pilot"]
            assert entry["ethics"]["status"] == "pending"
            assert project[-1]["project_review"]["institution_status"] == "UNDETERMINED"
        else:
            assert approved <= set(entry["ethics"]["operations"])
        assert bool(approved) == (entry["rights"]["status"] == "limited_approval")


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
        ("access", "payload", "verified_download"),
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


def approve_fixture(registry: dict[str, Any], scope: str = "private_cloud_pilot") -> dict[str, Any]:
    entry = registry["records"][0]
    operations = required_operations([scope])
    entry["status"] = "rights_approved"
    entry["rights"]["status"] = "limited_approval"
    entry["rights"]["permissions"].update(dict.fromkeys(operations, "permitted"))
    entry["rights"]["permissions"]["raw_media_redistribution"] = "prohibited"
    entry["rights"]["decisions"] = [
        {
            "id": "synthetic-pilot",
            "status": "approved",
            "purpose": "academic_research",
            "scopes": [scope],
            "reviewer": "synthetic-reviewer",
            "date": "2026-12-11",
            "evidence": ["synthetic-doc"],
            "limitations": "Fictitious limited pilot; no other grant.",
            "conditions_reviewed": True,
            "supersedes": None,
        }
    ]
    entry["ethics"].update(
        status="approved",
        reviewer="synthetic-advisor",
        date="2026-12-11",
        evidence=["synthetic-doc"],
        operations=sorted(operations),
    )
    return entry


def test_limited_approval_does_not_require_optional_redistribution(
    registry: dict[str, Any],
) -> None:
    entry = approve_fixture(registry)
    validate_registry(registry)
    assert approved_operations(entry) == SCOPES["private_cloud_pilot"]
    assert not approved_operations(entry) & {
        "training",
        "media_publication",
        "raw_media_redistribution",
        "derived_model_distribution",
    }
    assert entry["lifecycle"]["training_ready"] is False
    entry["lifecycle"]["training_ready"] = True
    with pytest.raises(RegistryError, match="WP01 cannot promote"):
        validate_registry(registry)


@pytest.mark.parametrize(
    "operation", ["retrieval", "inspection", "cloud_storage", "cloud_processing"]
)
@pytest.mark.parametrize("permission", ["unknown", "prohibited"])
def test_required_scope_permissions_block(
    registry: dict[str, Any], operation: str, permission: str
) -> None:
    entry = approve_fixture(registry)
    entry["rights"]["permissions"][operation] = permission
    with pytest.raises(RegistryError, match="required operation permission"):
        validate_registry(registry)


def test_unfulfilled_conditions_and_human_evidence(registry: dict[str, Any]) -> None:
    entry = approve_fixture(registry)
    entry["rights"]["permissions"]["retrieval"] = "conditional"
    with pytest.raises(RegistryError, match="lacks condition evidence"):
        validate_registry(registry)
    check = {
        "id": "attribution-pending",
        "operations": ["retrieval"],
        "requirement": "Synthetic attribution check.",
        "status": "pending",
        "reviewer": None,
        "date": "2026-12-11",
        "evidence": [],
        "supersedes": None,
    }
    entry["rights"]["condition_checks"] = [check]
    with pytest.raises(RegistryError, match="unfulfilled"):
        validate_registry(registry)
    satisfied = {
        **check,
        "id": "attribution-satisfied",
        "status": "satisfied",
        "reviewer": "synthetic-reviewer",
        "evidence": ["synthetic-doc"],
        "supersedes": check["id"],
    }
    entry["rights"]["condition_checks"].append(satisfied)
    validate_registry(registry)
    satisfied["evidence"] = []
    with pytest.raises(RegistryError, match="human reviewer/date/evidence"):
        validate_registry(registry)


@pytest.mark.parametrize(
    "field,value",
    [
        ("reviewer", None),
        ("evidence", []),
        ("date", None),
        ("purpose", "commercial_use"),
        ("conditions_reviewed", False),
    ],
)
def test_missing_decision_or_wrong_purpose(
    registry: dict[str, Any], field: str, value: Any
) -> None:
    entry = approve_fixture(registry)
    entry["rights"]["decisions"][0][field] = value
    with pytest.raises(RegistryError):
        validate_registry(registry)


@pytest.mark.parametrize("status", ["revoked", "restricted"])
def test_superseded_approval_cannot_authorize(registry: dict[str, Any], status: str) -> None:
    entry = approve_fixture(registry)
    previous = entry["rights"]["decisions"][0]
    entry["rights"]["decisions"].append(
        {
            **previous,
            "id": "synthetic-revocation",
            "status": status,
            "conditions_reviewed": False,
            "supersedes": previous["id"],
        }
    )
    entry["status"] = "restricted"
    entry["rights"]["status"] = "restricted"
    validate_registry(registry)
    assert approved_operations(entry) == set()
    entry["status"] = "rights_approved"
    with pytest.raises(RegistryError, match="no active approval"):
        validate_registry(registry)


def test_metrics_not_media_and_ethical_scope(registry: dict[str, Any]) -> None:
    entry = approve_fixture(registry, "metrics_publication")
    validate_registry(registry)
    assert approved_operations(entry) == {"metrics_publication"}
    entry["rights"]["decisions"][0]["scopes"].append("media_publication")
    with pytest.raises(RegistryError, match="ethical approval"):
        validate_registry(registry)
    entry["ethics"]["operations"].append("media_publication")
    with pytest.raises(RegistryError, match="required operation permission"):
        validate_registry(registry)


def revision(previous: dict[str, Any], current: dict[str, Any]) -> None:
    from scripts.check_dataset_registry import fingerprint

    current["revisions"].append(
        {
            "id": "synthetic-revision-" + str(len(current["revisions"])),
            "previous_digest": fingerprint(previous),
            "reviewer": "synthetic-reviewer",
            "date": "2026-12-11",
            "reason": "Fictitious assessment update.",
            "evidence": ["synthetic-doc"],
        }
    )


def test_snapshot_transition_and_history(registry: dict[str, Any]) -> None:
    current = copy.deepcopy(registry)
    current["records"][0]["status"] = "rejected"
    revision(registry, current)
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
    with pytest.raises(RegistryError, match="future rights/ethics"):
        validate_registry(broken)
    broken = copy.deepcopy(registry)
    approve_fixture(broken)["rights"]["decisions"][0]["date"] = "2027-01-01"
    with pytest.raises(RegistryError, match="future rights/ethics"):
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


def test_history_sources_associations_and_revision_note(registry: dict[str, Any]) -> None:
    current = copy.deepcopy(registry)
    current["records"][0]["counts"]["reported"] = 20
    with pytest.raises(RegistryError, match="base-linked revision"):
        validate_transition(registry, current)
    revision(registry, current)
    validate_transition(registry, current)
    current["sources"][0]["title"] = "Silently rewritten provider evidence"
    with pytest.raises(RegistryError, match="source edit"):
        validate_transition(registry, current)
    current = copy.deepcopy(registry)
    newer = {
        **current["sources"][0],
        "id": "synthetic-correction",
        "supersedes": "synthetic-doc",
        "title": "Explicit correction",
    }
    current["sources"].append(newer)
    current["records"][0]["source_ids"].append(newer["id"])
    revision(registry, current)
    validate_transition(registry, current)
    current["records"][0]["source_ids"] = [newer["id"]]
    with pytest.raises(RegistryError, match="associations"):
        validate_transition(registry, current)
    current["sources"] = [newer]
    with pytest.raises(RegistryError):
        validate_transition(registry, current)


def test_history_decisions_cannot_disappear_or_mutate(registry: dict[str, Any]) -> None:
    approve_fixture(registry)
    current = copy.deepcopy(registry)
    entry = current["records"][0]
    old = entry["rights"]["decisions"][0]
    entry["rights"]["decisions"].append(
        {**old, "id": "superseding-revoke", "status": "revoked", "supersedes": old["id"]}
    )
    entry["rights"]["status"] = "restricted"
    entry["status"] = "restricted"
    revision(registry, current)
    validate_transition(registry, current)
    current["records"][0]["rights"]["decisions"][0]["limitations"] = "Edited historic grant"
    with pytest.raises(RegistryError, match="history cannot be edited"):
        validate_transition(registry, current)
    current = copy.deepcopy(registry)
    current["records"][0]["rights"]["decisions"] = []
    current["records"][0]["rights"]["status"] = "restricted"
    current["records"][0]["status"] = "restricted"
    revision(registry, current)
    with pytest.raises(RegistryError, match="history cannot be edited"):
        validate_transition(registry, current)


def test_history_conditions_and_revisions_are_append_only(registry: dict[str, Any]) -> None:
    registry["records"][0]["rights"]["condition_checks"] = [
        {
            "id": "draft-condition",
            "status": "pending",
            "reviewer": None,
            "date": "2026-12-11",
            "evidence": [],
            "supersedes": None,
            "operations": ["retrieval"],
            "requirement": "Synthetic unknown consent.",
        }
    ]
    current = copy.deepcopy(registry)
    current["records"][0]["rights"]["condition_checks"][0]["requirement"] = (
        "Silently erase condition"
    )
    revision(registry, current)
    with pytest.raises(RegistryError, match="condition history"):
        validate_transition(registry, current)
    current = copy.deepcopy(registry)
    revision(registry, current)
    newer = copy.deepcopy(current)
    newer["revisions"] = []
    with pytest.raises(RegistryError, match="revision history"):
        validate_transition(current, newer)
    with pytest.raises(RegistryError, match="legacy bootstrap"):
        validate_transition({"schema_version": 1}, current)


def test_git_trusted_base_and_bootstrap_data_only(
    registry: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from scripts import check_dataset_registry as checker

    def git(*args: str) -> str:
        return subprocess.check_output(
            ["git", *args], cwd=tmp_path, text=True, encoding="utf-8"
        ).strip()

    git("init", "--quiet")
    (tmp_path / "note.txt").write_text("Fictitious history, no media.")
    git("add", "note.txt")
    git(
        "-c",
        "user.name=Synthetic",
        "-c",
        "user.email=synthetic@example.invalid",
        "commit",
        "--quiet",
        "-m",
        "base without registry",
    )
    empty_base = git("rev-parse", "HEAD")
    destination = tmp_path / "datasets/registry/candidates.json"
    destination.parent.mkdir(parents=True)
    destination.write_text(json.dumps(registry), encoding="utf-8")
    git("add", "datasets")
    git(
        "-c",
        "user.name=Synthetic",
        "-c",
        "user.email=synthetic@example.invalid",
        "commit",
        "--quiet",
        "-m",
        "synthetic registry",
    )
    seeded = git("rev-parse", "HEAD")
    previous, selected = baseline_from_git(seeded, repo=tmp_path)
    assert previous == registry and selected == seeded
    seed = tmp_path / BOOTSTRAP_PATH
    seed.parent.mkdir(parents=True)
    seed.write_text(json.dumps(registry), encoding="utf-8")
    monkeypatch.setattr(checker, "BOOTSTRAP_DIGEST", fingerprint(registry))
    previous, selected = baseline_from_git(empty_base, repo=tmp_path)
    assert previous == registry and selected == BOOTSTRAP_PATH
    seed.write_text("{}", encoding="utf-8")
    with pytest.raises(RegistryError, match="identity mismatch"):
        baseline_from_git(empty_base, repo=tmp_path)
    seed.unlink()
    with pytest.raises(FileNotFoundError):
        baseline_from_git(empty_base, repo=tmp_path)
    with pytest.raises(RegistryError, match="full trusted"):
        baseline_from_git("HEAD;unsafe", repo=tmp_path)
    with pytest.raises(RegistryError, match="unavailable"):
        baseline_from_git("0" * 40, repo=tmp_path)


def pending_condition() -> dict[str, Any]:
    return {
        "id": "synthetic-pending",
        "status": "pending",
        "reviewer": None,
        "date": None,
        "evidence": [],
        "supersedes": None,
        "operations": ["retrieval"],
        "requirement": "Fictitious consent condition; no human decision yet.",
    }


@pytest.mark.parametrize("status", ["satisfied", "revoked"])
def test_undated_pending_can_be_superseded_without_rewriting_history(
    registry: dict[str, Any], status: str
) -> None:
    registry["records"][0]["rights"]["condition_checks"] = [pending_condition()]
    validate_registry(registry)
    current = copy.deepcopy(registry)
    entry = current["records"][0]
    check = {
        **pending_condition(),
        "id": "synthetic-human-decision",
        "status": status,
        "reviewer": "synthetic-reviewer",
        "date": "2026-12-11",
        "evidence": ["synthetic-doc"],
        "supersedes": "synthetic-pending",
    }
    entry["rights"]["condition_checks"].append(check)
    if status == "satisfied":
        approve_fixture(current)
        entry["rights"]["permissions"]["retrieval"] = "conditional"
    revision(registry, current)
    validate_transition(registry, current)
    assert entry["rights"]["condition_checks"][0] == pending_condition()
    if status == "satisfied":
        assert approved_operations(entry) == SCOPES["private_cloud_pilot"]
        entry["ethics"]["status"] = "pending"
        with pytest.raises(RegistryError, match="ethical approval"):
            validate_registry(current)
    else:
        assert approved_operations(entry) == set()
        approve_fixture(current)
        with pytest.raises(RegistryError, match="unfulfilled"):
            validate_registry(current)


@pytest.mark.parametrize("status", ["satisfied", "revoked"])
@pytest.mark.parametrize(
    "field,value",
    [
        ("date", None),
        ("date", "2026-12-12"),
        ("reviewer", None),
        ("evidence", []),
        ("evidence", ["unrecognized-source"]),
    ],
)
def test_undated_pending_successor_requires_valid_human_evidence(
    registry: dict[str, Any], status: str, field: str, value: Any
) -> None:
    successor = {
        **pending_condition(),
        "id": "synthetic-successor",
        "status": status,
        "reviewer": "synthetic-reviewer",
        "date": "2026-12-11",
        "evidence": ["synthetic-doc"],
        "supersedes": "synthetic-pending",
    }
    successor[field] = value
    registry["records"][0]["rights"]["condition_checks"] = [pending_condition(), successor]
    with pytest.raises(RegistryError):
        validate_registry(registry)


def test_condition_supersession_preserves_known_dates_and_operations(
    registry: dict[str, Any],
) -> None:
    pending = pending_condition()
    successor = {**pending, "id": "dated-pending", "supersedes": pending["id"]}
    checks = [pending, successor]
    registry["records"][0]["rights"]["condition_checks"] = checks
    with pytest.raises(RegistryError, match="chronological"):
        validate_registry(registry)
    successor["date"] = "2026-12-11"
    validate_registry(registry)
    last = {**successor, "id": "last", "supersedes": successor["id"], "date": "2026-12-10"}
    checks.append(last)
    with pytest.raises(RegistryError, match="chronological"):
        validate_registry(registry)
    last["date"] = "2026-12-11"
    last["operations"] = ["inspection"]
    with pytest.raises(RegistryError, match="cannot drop operations"):
        validate_registry(registry)


def test_clean_clone_squash_deleted_branch_history_gate(tmp_path: Path) -> None:
    """Exercise the actual CLI with no feature commits/refs available in the clone."""
    origin = tmp_path / "origin"
    origin.mkdir()

    def git(*args: str, repo: Path = origin) -> str:
        result = subprocess.run(
            ["git", *args], cwd=repo, text=True, encoding="utf-8", capture_output=True, check=False
        )
        assert result.returncode == 0, result.stdout + result.stderr
        return result.stdout.strip()

    def commit(message: str) -> None:
        git(
            "-c",
            "user.name=Synthetic",
            "-c",
            "user.email=synthetic@example.invalid",
            "commit",
            "--quiet",
            "-m",
            message,
        )

    git("init", "--quiet", "--initial-branch=main")
    (origin / "note.txt").write_text("Synthetic Git lifecycle; metadata only.")
    git("add", ".")
    commit("base without registry")
    base = git("rev-parse", "HEAD")
    git("checkout", "--quiet", "-b", "feature")
    root = DEFAULT.parents[2]
    paths = [
        "datasets/registry/candidates.json",
        BOOTSTRAP_PATH,
        "scripts/check_dataset_registry.py",
        "scripts/dataset_rights.py",
        "scripts/registry_validation.py",
    ]
    for name in paths:
        destination = origin / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / name, destination)
    git("add", ".")
    commit("feature registry and durable seed")
    feature = git("rev-parse", "HEAD")
    # PR CI before squash: trusted main base contains no registry.
    previous, selected = baseline_from_git(base, repo=origin)
    assert selected == BOOTSTRAP_PATH and fingerprint(previous) == BOOTSTRAP_DIGEST
    validate_transition(previous, load_registry(origin / paths[0]))
    git("checkout", "--quiet", "main")
    git("merge", "--squash", "feature")
    commit("squashed registry")
    git("branch", "-D", "feature")
    clone = tmp_path / "clean-clone"
    git(
        "clone",
        "--quiet",
        "--no-local",
        "--single-branch",
        "--branch",
        "main",
        str(origin),
        str(clone),
    )
    for unavailable in (feature, "9fab1490ed07b454965afcbc07cca2f25ae32f5e"):
        assert (
            subprocess.run(
                ["git", "cat-file", "-e", unavailable + "^{commit}"],
                cwd=clone,
                capture_output=True,
                check=False,
            ).returncode
            != 0
        )
    assert "feature" not in git("branch", "-a", repo=clone)

    def cli(ref: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "scripts/check_dataset_registry.py", "--base-ref", ref],
            cwd=clone,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )

    # First main push uses pre-squash event.before; next pushes use the v2 Git snapshot.
    for ref in (base, git("rev-parse", "HEAD", repo=clone)):
        result = cli(ref)
        assert result.returncode == 0, result.stdout + result.stderr
        assert "Base-relative history PASS" in result.stdout
    seed = clone / BOOTSTRAP_PATH
    seed.write_text("{}", encoding="utf-8")
    result = cli(base)
    assert result.returncode == 1 and "identity mismatch" in result.stdout
    seed.write_text('{"malformed":', encoding="utf-8")
    result = cli(base)
    assert result.returncode == 1 and "history PASS" not in result.stdout
    assert not result.stderr
    seed.unlink()
    result = cli(base)
    assert result.returncode == 1 and "history PASS" not in result.stdout
    assert not result.stderr  # Safe CLI failure; no raw metadata/traceback.
