"""Validate metadata-only candidate records; never fetch data or grant rights."""

from __future__ import annotations

import argparse
import json
import re
from datetime import date
from pathlib import Path
from typing import Any, cast
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "datasets/registry/candidates.json"
WEIGHTS = {"annotation": 30, "suitability": 30, "diversity": 20, "quantity": 10, "practicality": 10}
DIMENSIONS = {
    "download",
    "cloud_storage",
    "training",
    "derived_model",
    "publication",
    "redistribution",
}
STATES = {"registered", "rights_approved", "restricted", "blocked", "rejected"}
TRANSITIONS = {
    "registered": STATES,
    "rights_approved": {"rights_approved", "restricted", "blocked", "rejected"},
    "restricted": {"restricted", "registered", "blocked", "rejected", "rights_approved"},
    "blocked": STATES,
    "rejected": {"rejected"},
}


class RegistryError(ValueError):
    """A safe field-level diagnostic without echoing arbitrary input values."""


def require(condition: bool, path: str, reason: str) -> None:
    if not condition:
        raise RegistryError(f"{path}: {reason}")


def fields(value: Any, names: set[str], path: str) -> None:
    require(
        isinstance(value, dict) and set(cast(dict[str, Any], value)) == names,
        path,
        "missing/unknown fields",
    )


def text(value: Any, path: str, nullable: bool = False) -> None:
    require(
        (nullable and value is None) or (isinstance(value, str) and 0 < len(value) <= 3000),
        path,
        "expected nonempty bounded text or explicit null where allowed",
    )


def strings(value: Any, path: str, nonempty: bool = True) -> None:
    require(isinstance(value, list), path, "expected text list")
    require(not nonempty or bool(value), path, "empty list")
    for entry in value:
        text(entry, path)
    require(len(value) == len(set(value)), path, "duplicate entries")


def iso_date(value: Any, path: str) -> None:
    require(isinstance(value, str), path, "expected ISO date")
    try:
        require(date.fromisoformat(value).isoformat() == value, path, "expected ISO date")
    except ValueError as error:
        raise RegistryError(f"{path}: invalid ISO date") from error


def score_total(scores: dict[str, Any]) -> float | None:
    """Do not substitute zero for unobserved evidence or normalize partial scores."""
    if any(scores[key]["value"] is None for key in WEIGHTS):
        return None
    return sum(scores[key]["value"] * weight / 5 for key, weight in WEIGHTS.items())


def _validate_registry(document: Any) -> None:
    fields(
        document, {"schema_version", "work_package", "checked_at", "sources", "records"}, "registry"
    )
    require(
        type(document["schema_version"]) is int and document["schema_version"] == 1,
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
        fields(source, {"id", "url", "title", "kind", "published_at", "checked_at", "result"}, path)
        text(source["id"], path)
        require(
            bool(re.fullmatch(r"[a-z][a-z0-9-]{1,63}", source["id"]))
            and source["id"] not in source_ids,
            path,
            "invalid/duplicate source ID",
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
            source["kind"] in {"paper", "official_docs", "official_terms"},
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
        fields(record["access"], {"status", "method", "restrictions"}, path)
        require(
            record["access"]["status"] in {"landing_page_only", "unavailable", "request_required"},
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
        rights = record["rights"]
        fields(
            rights, {"status", "layers", "permissions", "conditions", "evidence", "approval"}, path
        )
        require(
            rights["status"] in {"pending", "approved", "restricted", "rejected"},
            path,
            "invalid rights status",
        )
        fields(rights["layers"], {"media", "annotation", "code", "weights", "trained_model"}, path)
        for value in rights["layers"].values():
            text(value, path, nullable=True)
        fields(rights["permissions"], DIMENSIONS, path)
        require(
            all(
                value in {"unknown", "conditional", "permitted", "prohibited"}
                for value in rights["permissions"].values()
            ),
            path,
            "invalid permission",
        )
        text(rights["conditions"], path)
        refs(rights["evidence"], path, nonempty=False)
        fields(rights["approval"], {"reviewer", "date", "evidence"}, path)
        text(rights["approval"]["reviewer"], path, nullable=True)
        refs(rights["approval"]["evidence"], path, nonempty=False)
        if rights["approval"]["date"] is not None:
            iso_date(rights["approval"]["date"], path)
            require(
                rights["approval"]["date"] <= document["checked_at"], path, "future rights decision"
            )
        fields(record["ethics"], {"status", "reviewer", "date", "reason"}, path)
        ethics = record["ethics"]
        require(
            ethics["status"] in {"pending", "approved", "excluded"}, path, "invalid ethics status"
        )
        text(ethics["reviewer"], path, nullable=True)
        text(ethics["reason"], path)
        if ethics["date"] is not None:
            iso_date(ethics["date"], path)
            require(ethics["date"] <= document["checked_at"], path, "future ethics decision")
        if rights["status"] == "approved" or record["status"] == "rights_approved":
            require(
                rights["status"] == "approved" and record["status"] == "rights_approved",
                path,
                "rights/status mismatch",
            )
            require(
                all(value == "permitted" for value in rights["permissions"].values()),
                path,
                "unresolved rights hard gate",
            )
            require(
                bool(rights["evidence"])
                and all(
                    document["sources"][i]["result"] == "read"
                    for i in range(len(document["sources"]))
                    if document["sources"][i]["id"]
                    in rights["evidence"] + rights["approval"]["evidence"]
                ),
                path,
                "rights evidence unavailable",
            )
            require(
                bool(rights["approval"]["reviewer"])
                and bool(rights["approval"]["date"])
                and bool(rights["approval"]["evidence"]),
                path,
                "missing human rights decision",
            )
            require(
                ethics["status"] == "approved"
                and bool(ethics["reviewer"])
                and bool(ethics["date"]),
                path,
                "missing human ethics decision",
            )
        require(
            rights["status"] != "restricted"
            or record["status"] in {"restricted", "blocked", "rejected"},
            path,
            "restriction/status mismatch",
        )
        require(
            rights["status"] != "rejected" or record["status"] == "rejected",
            path,
            "rejection/status mismatch",
        )
        require(
            not any(value == "prohibited" for value in rights["permissions"].values())
            or record["status"] in {"restricted", "blocked", "rejected"},
            path,
            "prohibited right requires a blocked/restricted disposition",
        )
        require(
            ethics["status"] != "excluded" or record["status"] in {"blocked", "rejected"},
            path,
            "excluded ethics cannot be promoted",
        )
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


def validate_transition(previous: Any, current: Any) -> None:
    """Compare snapshots: IDs/history retained; no skipped or terminal promotions."""
    validate_registry(previous)
    validate_registry(current)
    before = {entry["id"]: entry for entry in previous["records"]}
    after = {entry["id"]: entry for entry in current["records"]}
    require(before.keys() <= after.keys(), "history", "removed records lose audit history")
    for key, old in before.items():
        new = after[key]
        require(
            new["version"] == old["version"], "history", "new release needs a distinct record ID"
        )
        require(new["status"] in TRANSITIONS[old["status"]], "history", "invalid status transition")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=DEFAULT)
    parser.add_argument("--previous", type=Path)
    args = parser.parse_args()
    try:
        document = load_registry(args.path)
        validate_registry(document)
        if args.previous:
            validate_transition(load_registry(args.previous), document)
        scored = sum(score_total(entry["scores"]) is not None for entry in document["records"])
        print(
            f"Registry valid: {len(document['records'])} candidates; "
            f"{scored} complete technical scores; no training-ready data."
        )
        return 0
    except (OSError, UnicodeError, ValueError, TypeError, KeyError) as error:
        print(
            str(error)
            if isinstance(error, RegistryError)
            else "Registry unreadable or malformed; raw content omitted."
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
