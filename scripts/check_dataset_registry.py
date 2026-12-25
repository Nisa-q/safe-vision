"""Validate metadata-only candidate records; never fetch data or grant rights."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from typing import Any, cast
from urllib.parse import urlsplit

if __package__:
    from .dataset_rights import validate_rights
    from .registry_validation import RegistryError, fields, iso_date, require, strings, text
else:
    from dataset_rights import validate_rights
    from registry_validation import RegistryError, fields, iso_date, require, strings, text

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "datasets/registry/candidates.json"

# Provisional manager proposal; never substitutes for independent rights/ethical gates.
WEIGHTS = {"annotation": 30, "suitability": 30, "diversity": 20, "quantity": 10, "practicality": 10}
STATES = {"registered", "rights_approved", "restricted", "blocked", "rejected"}
TRANSITIONS = {
    "registered": STATES,
    "rights_approved": {"rights_approved", "restricted", "blocked", "rejected"},
    "restricted": {"restricted", "registered", "blocked", "rejected", "rights_approved"},
    "blocked": STATES,
    "rejected": {"rejected"},
}


def score_total(scores: dict[str, Any]) -> float | None:
    """Do not substitute zero for unobserved evidence or normalize partial scores."""
    if any(scores[key]["value"] is None for key in WEIGHTS):
        return None
    return sum(scores[key]["value"] * weight / 5 for key, weight in WEIGHTS.items())


def _validate_registry(document: Any) -> None:
    fields(
        document,
        {"schema_version", "work_package", "checked_at", "sources", "records", "revisions"},
        "registry",
    )
    require(
        type(document["schema_version"]) is int and document["schema_version"] == 2,
        "registry",
        "unsupported schema",
    )
    require(
        document["work_package"] == "M1-WP01",
        "registry",
        "this validator enforces metadata-only WP01 scope",
    )
    iso_date(document["checked_at"], "checked_at")
    require(
        isinstance(document["sources"], list) and bool(document["sources"]),
        "sources",
        "expected sources",
    )
    source_ids: set[str] = set()
    for index, source in enumerate(document["sources"]):
        path = f"sources[{index}]"
        fields(
            source,
            {"id", "url", "title", "kind", "published_at", "checked_at", "result", "supersedes"},
            path,
        )
        text(source["id"], path)
        require(
            bool(re.fullmatch(r"[a-z][a-z0-9-]{1,63}", source["id"]))
            and source["id"] not in source_ids,
            path,
            "invalid/duplicate source ID",
        )
        require(
            source["supersedes"] is None or source["supersedes"] in source_ids,
            path,
            "source supersession must retain a prior source",
        )
        source_ids.add(source["id"])
        for key in ("url", "title"):
            text(source[key], path)
        url = urlsplit(cast(str, source["url"]))
        require(
            url.scheme == "https" and bool(url.hostname) and not url.username and not url.password,
            path,
            "expected public HTTPS source",
        )
        require(
            source["kind"] in {"paper", "official_docs", "official_terms", "decision_record"},
            path,
            "non-primary source type",
        )
        require(source["result"] in {"read", "unavailable"}, path, "invalid access evidence")
        text(source["published_at"], path, nullable=True)
        iso_date(source["checked_at"], path)
        require(
            source["checked_at"] <= document["checked_at"],
            path,
            "source date exceeds registry review",
        )

    def refs(value: Any, path: str, nonempty: bool = True) -> None:
        strings(value, path, nonempty)
        require(set(value) <= source_ids, path, "unknown source reference")

    require(isinstance(document["revisions"], list), "revisions", "expected revision notes")
    revision_ids: set[str] = set()
    for revision in document["revisions"]:
        fields(
            revision,
            {"id", "previous_digest", "reviewer", "date", "reason", "evidence"},
            "revisions",
        )
        for key in ("id", "reviewer", "reason"):
            text(revision[key], "revisions")
        require(revision["id"] not in revision_ids, "revisions", "duplicate revision note")
        revision_ids.add(revision["id"])
        require(
            bool(re.fullmatch(r"[0-9a-f]{64}", revision["previous_digest"])),
            "revisions",
            "invalid prior snapshot digest",
        )
        iso_date(revision["date"], "revisions")
        require(revision["date"] <= document["checked_at"], "revisions", "future revision note")
        refs(revision["evidence"], "revisions")

    require(
        isinstance(document["records"], list) and bool(document["records"]),
        "records",
        "expected records",
    )
    seen: set[str] = set()
    for index, record in enumerate(document["records"]):
        path = f"records[{index}]"
        fields(
            record,
            {
                "id",
                "name",
                "version",
                "status",
                "tasks",
                "citation",
                "source_ids",
                "taxonomy_mappings",
                "counts",
                "annotation",
                "quality",
                "access",
                "storage",
                "rights",
                "ethics",
                "lifecycle",
                "scores",
                "disposition",
                "evidence_level",
                "purpose",
            },
            path,
        )
        for key in ("id", "name", "version"):
            text(record[key], path)
        require(
            bool(re.fullmatch(r"[a-z][a-z0-9-]{1,63}", record["id"])) and record["id"] not in seen,
            path,
            "invalid/duplicate dataset ID",
        )
        seen.add(record["id"])
        require(record["status"] in STATES, path, "invalid status")
        require(record["purpose"] == "academic_research", path, "unauthorized record purpose")
        require(
            record["evidence_level"] == "primary_metadata_only",
            path,
            "WP01 evidence must remain metadata-only",
        )
        strings(record["tasks"], path)
        require(
            set(record["tasks"])
            <= {
                "object_detection",
                "segmentation",
                "scene_classification",
                "temporal_localization",
            },
            path,
            "invalid task",
        )
        text(record["citation"], path, nullable=True)
        refs(record["source_ids"], path)
        require(isinstance(record["taxonomy_mappings"], list), path, "invalid mapping list")
        for mapping in record["taxonomy_mappings"]:
            fields(mapping, {"source_label", "proposal_id", "relation"}, path)
            text(mapping["source_label"], path)
            require(
                mapping["proposal_id"]
                in {
                    "object.tobacco",
                    "object.alcohol_container",
                    "object.neutral",
                    "scene.violence",
                    "scene.fear",
                    "scene.harm_unspecified",
                },
                path,
                "unknown draft taxonomy ID",
            )
            require(
                mapping["relation"] in {"direct", "context", "proxy"},
                path,
                "invalid mapping relation",
            )
        counts = record["counts"]
        fields(counts, {"unit", "reported", "verified", "unique", "notes"}, path)
        require(
            counts["unit"] in {"images", "videos", "clips", "sequences"}, path, "invalid count unit"
        )
        for key in ("reported", "verified", "unique"):
            require(
                counts[key] is None or (type(counts[key]) is int and counts[key] >= 0),
                path,
                "invalid count",
            )
        require(
            counts["verified"] is None and counts["unique"] is None,
            path,
            "WP01 cannot claim file inspection",
        )
        text(counts["notes"], path)
        annotation = record["annotation"]
        fields(
            annotation,
            {"format", "granularity", "bbox", "mask", "frame", "interval", "notes"},
            path,
        )
        text(annotation["format"], path, nullable=True)
        strings(annotation["granularity"], path)
        require(
            set(annotation["granularity"])
            <= {"object", "pixel", "clip", "video", "frame", "interval", "unknown"},
            path,
            "invalid granularity",
        )
        for key in ("bbox", "mask", "frame", "interval"):
            require(
                annotation[key] is None or type(annotation[key]) is bool,
                path,
                "annotation flag must be bool/null",
            )
        text(annotation["notes"], path)
        fields(record["quality"], {"negatives", "imbalance", "grouping_leakage", "unknowns"}, path)
        for key in ("negatives", "imbalance", "grouping_leakage"):
            text(record["quality"][key], path)
        strings(record["quality"]["unknowns"], path)
        fields(record["access"], {"provider_page", "payload", "method", "restrictions"}, path)
        require(
            record["access"]["provider_page"] in {"read", "indexed_only", "unavailable"}
            and record["access"]["payload"]
            in {"not_attempted", "request_required", "provider_withdrawn"},
            path,
            "actual file access not verified in WP01",
        )
        text(record["access"]["method"], path)
        text(record["access"]["restrictions"], path)
        fields(record["storage"], {"archive_bytes", "extracted_bytes", "estimate_note"}, path)
        require(
            record["storage"]["archive_bytes"] is None
            and record["storage"]["extracted_bytes"] is None,
            path,
            "unmeasured sizes must remain null",
        )
        text(record["storage"]["estimate_note"], path)
        validate_rights(record, document, path)
        fields(
            record["lifecycle"],
            {"download", "technical_validation", "canonical", "frozen", "training_ready"},
            path,
        )
        require(
            all(
                type(record["lifecycle"][key]) is bool
                for key in ("canonical", "frozen", "training_ready")
            ),
            path,
            "lifecycle flags must be booleans",
        )
        require(
            record["lifecycle"]
            == {
                "download": "not_downloaded",
                "technical_validation": "not_run",
                "canonical": False,
                "frozen": False,
                "training_ready": False,
            },
            path,
            "WP01 cannot promote/download/validate/freeze data",
        )
        fields(record["scores"], set(WEIGHTS), path)
        for score in record["scores"].values():
            fields(score, {"value", "basis", "evidence"}, path)
            require(
                score["value"] is None
                or (type(score["value"]) is int and 0 <= score["value"] <= 5),
                path,
                "score outside 0..5 or null",
            )
            text(score["basis"], path)
            refs(score["evidence"], path, nonempty=score["value"] is not None)
            if score["value"] is not None:
                require(
                    all(
                        source["result"] == "read"
                        for source in document["sources"]
                        if source["id"] in score["evidence"]
                    ),
                    path,
                    "score evidence unavailable",
                )
        fields(record["disposition"], {"bucket", "reason"}, path)
        require(
            record["disposition"]["bucket"]
            in {"object_shortlist", "scene_shortlist", "fallback", "deferred", "rejected"},
            path,
            "invalid shortlist bucket",
        )
        text(record["disposition"]["reason"], path)
    json.dumps(document, allow_nan=False)


def validate_registry(document: Any) -> None:
    """Convert malformed nested types into safe validation failures, never a traceback."""
    try:
        _validate_registry(document)
    except RegistryError:
        raise
    except (KeyError, TypeError, ValueError, AttributeError) as error:
        raise RegistryError("registry: malformed nested metadata; content omitted") from error


def load_registry(path: Path) -> Any:
    def unique_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            require(key not in result, "registry", "duplicate JSON keys")
            result[key] = value
        return result

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_pairs)


BOOTSTRAP_PATH = "datasets/registry/history/reviewed-v1.json"
BOOTSTRAP_DIGEST = "cc049f61fb372018fa7da2bc55b75e1ddcb057146c7f6fee927689f7242cbcf0"
REGISTRY_PATH = "datasets/registry/candidates.json"


def fingerprint(document: Any) -> str:
    return hashlib.sha256(
        json.dumps(
            document, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
        ).encode()
    ).hexdigest()


def validate_transition(previous: Any, current: Any) -> None:
    """Enforce base-relative retained sources/decisions, plus explicit assessment revisions."""
    legacy = previous.get("schema_version") == 1
    if legacy:
        require(
            fingerprint(previous) == BOOTSTRAP_DIGEST, "history", "unrecognized legacy bootstrap"
        )
    else:
        validate_registry(previous)
    validate_registry(current)
    require(
        current["checked_at"] >= previous["checked_at"], "history", "review date cannot regress"
    )
    old_sources = {entry["id"]: entry for entry in previous["sources"]}
    new_sources = {entry["id"]: entry for entry in current["sources"]}
    require(old_sources.keys() <= new_sources.keys(), "history", "removed source evidence")
    for key, source in old_sources.items():
        expected = {**source, "supersedes": source.get("supersedes")}
        require(
            expected == new_sources[key],
            "history",
            "source edit needs retained entry and new superseding ID",
        )
    before = {entry["id"]: entry for entry in previous["records"]}
    after = {entry["id"]: entry for entry in current["records"]}
    require(before.keys() <= after.keys(), "history", "removed records lose audit history")
    for key, old in before.items():
        new = after[key]
        require(
            set(old["source_ids"]) <= set(new["source_ids"]),
            "history",
            "record source associations must be retained; append superseding observations",
        )
        require(
            new["version"] == old["version"], "history", "new release needs a distinct record ID"
        )
        require(new["status"] in TRANSITIONS[old["status"]], "history", "invalid status transition")
        if legacy:
            require(
                old["rights"]["approval"] == {"reviewer": None, "date": None, "evidence": []},
                "history",
                "legacy approved decisions require explicit migration",
            )
            require(
                new["rights"]["legacy_permissions"] == old["rights"]["permissions"],
                "history",
                "legacy declarations must be retained",
            )
        else:
            for field in ("condition_checks", "decisions"):
                entries = old["rights"][field]
                require(
                    new["rights"][field][: len(entries)] == entries,
                    "history",
                    "decision/condition history cannot be edited or removed; supersede",
                )
            require(
                new["rights"]["legacy_permissions"] == old["rights"]["legacy_permissions"],
                "history",
                "legacy declarations changed",
            )
    revisions = previous.get("revisions", [])
    require(
        current["revisions"][: len(revisions)] == revisions,
        "history",
        "revision history removed/edited",
    )
    if previous != current:
        require(
            any(
                note["previous_digest"] == fingerprint(previous)
                for note in current["revisions"][len(revisions) :]
            ),
            "history",
            "changed snapshot needs explicit base-linked revision note",
        )


def baseline_from_git(ref: str, repo: Path = ROOT) -> tuple[Any, str]:
    """Read data only; never execute base code. Base SHA comes from trusted event env."""
    require(bool(re.fullmatch(r"[0-9a-f]{40}", ref)), "history", "expected full trusted commit SHA")

    def git(*args: str) -> str:
        result = subprocess.run(
            ["git", *args],
            cwd=repo,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=20,
            check=False,
        )
        require(
            result.returncode == 0, "history", "trusted Git snapshot unavailable; fetch history"
        )
        return result.stdout

    git("cat-file", "-e", ref + "^{commit}")
    if not git("ls-tree", "--name-only", ref, "--", REGISTRY_PATH).strip():
        # Durable reviewed metadata, independent of deleted/squashed feature history.
        # The pinned canonical digest still rejects any altered or substituted seed.
        document = load_registry(repo / BOOTSTRAP_PATH)
        require(fingerprint(document) == BOOTSTRAP_DIGEST, "history", "bootstrap identity mismatch")
        return document, BOOTSTRAP_PATH
    return json.loads(git("show", ref + ":" + REGISTRY_PATH)), ref


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=DEFAULT)
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--base-ref", help="Trusted PR base/main-before SHA; local Git data only")
    args = parser.parse_args()
    try:
        document = load_registry(args.path)
        validate_registry(document)
        if args.previous:
            validate_transition(load_registry(args.previous), document)
        if args.base_ref:
            previous, selected = baseline_from_git(args.base_ref)
            validate_transition(previous, document)
            print(f"Base-relative history PASS; snapshot {selected}")
        scored = sum(score_total(entry["scores"]) is not None for entry in document["records"])
        print(
            f"Registry valid: {len(document['records'])} candidates; "
            f"{scored} complete technical scores; no training-ready data."
        )
        return 0
    except (
        OSError,
        UnicodeError,
        ValueError,
        TypeError,
        KeyError,
        subprocess.SubprocessError,
    ) as error:
        print(
            str(error)
            if isinstance(error, RegistryError)
            else "Registry unreadable or malformed; raw content omitted."
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
