"""Operation-specific metadata gates, not a downloader or source of legal approval."""

from __future__ import annotations

from typing import Any

if __package__:
    from .registry_validation import fields, iso_date, require, strings, text
else:
    from registry_validation import fields, iso_date, require, strings, text

SCOPES = {
    "retrieval_inspection": {"retrieval", "inspection"},
    "private_cloud_pilot": {"retrieval", "inspection", "cloud_storage", "cloud_processing"},
    "academic_training_evaluation": {
        "retrieval",
        "inspection",
        "cloud_storage",
        "cloud_processing",
        "training",
        "evaluation",
    },
    "metrics_publication": {"metrics_publication"},
    "media_publication": {"media_publication"},
    "derived_model_use": {"derived_model_use"},
    "derived_model_distribution": {"derived_model_use", "derived_model_distribution"},
    "raw_media_redistribution": {"raw_media_redistribution"},
}
CIGDET_REVIEW_BASIS = "cigdet-private-inspection-v1"
CIGDET_CONTROLS = {
    "remote_cpu_only",
    "private_personal_drive",
    "no_reidentification",
    "no_training",
    "no_publication",
    "no_shared_outputs",
    "stop_concrete_external_barrier",
    "minimize_identifiable_content",
    "pilot_only_retention",
}
DIMENSIONS = set[str]().union(*SCOPES.values())
LEGACY_DIMENSIONS = {
    "download",
    "cloud_storage",
    "training",
    "derived_model",
    "publication",
    "redistribution",
}


def active_entries(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    superseded = {entry["supersedes"] for entry in entries if entry["supersedes"] is not None}
    return [entry for entry in entries if entry["id"] not in superseded]


def required_operations(scopes: list[str]) -> set[str]:
    return set[str]().union(*(SCOPES[scope] for scope in scopes))


def approved_operations(record: dict[str, Any]) -> set[str]:
    """Call only after full validation; superseded/restricted/revoked grants yield no access."""
    return set[str]().union(
        *(
            required_operations(entry["scopes"])
            for entry in active_entries(record["rights"]["decisions"])
            if entry["status"] == "approved"
        )
    )


def validate_rights(record: dict[str, Any], document: dict[str, Any], path: str) -> None:
    sources = {source["id"]: source for source in document["sources"]}

    def refs(value: Any, nonempty: bool = False, readable: bool = False) -> None:
        strings(value, path, nonempty)
        require(set(value) <= sources.keys(), path, "unknown rights evidence")
        if readable:
            require(
                all(sources[key]["result"] == "read" for key in value),
                path,
                "rights evidence unavailable",
            )

    def dated(value: Any) -> None:
        iso_date(value, path)
        require(value <= document["checked_at"], path, "future rights/ethics decision")

    rights = record["rights"]
    fields(
        rights,
        {
            "status",
            "layers",
            "permissions",
            "legacy_permissions",
            "conditions",
            "evidence",
            "condition_checks",
            "decisions",
        },
        path,
    )
    require(
        rights["status"] in {"pending", "limited_approval", "restricted", "rejected"},
        path,
        "invalid rights status",
    )
    fields(rights["layers"], {"media", "annotation", "code", "weights", "trained_model"}, path)
    for value in rights["layers"].values():
        text(value, path, nullable=True)
    fields(rights["permissions"], DIMENSIONS, path)
    allowed = {"unknown", "conditional", "permitted", "prohibited"}
    require(
        all(value in allowed for value in rights["permissions"].values()),
        path,
        "invalid permission",
    )
    if rights["legacy_permissions"] is not None:
        fields(rights["legacy_permissions"], LEGACY_DIMENSIONS, path)
        require(
            all(value in allowed for value in rights["legacy_permissions"].values()),
            path,
            "invalid legacy permission",
        )
    text(rights["conditions"], path)
    refs(rights["evidence"])
    require(
        isinstance(rights["condition_checks"], list) and isinstance(rights["decisions"], list),
        path,
        "expected condition/decision history",
    )

    def history(entries: list[dict[str, Any]], condition: bool) -> None:
        prior: dict[str, Any] = {}
        superseded: set[str] = set()
        for entry in entries:
            common = {"id", "status", "reviewer", "date", "evidence", "supersedes"}
            extra = (
                {"operations", "requirement"}
                if condition
                else {"purpose", "scopes", "limitations", "conditions_reviewed"}
            )
            project_basis = not condition and ("review_basis" in entry or "project_review" in entry)
            if project_basis:
                extra |= {"review_basis", "project_review"}
            fields(entry, common | extra, path)
            if project_basis:
                require(entry["review_basis"] == CIGDET_REVIEW_BASIS, path, "unknown review basis")
                require(
                    record["id"] == "cigdet-v1"
                    and record["version"] == "1"
                    and entry["scopes"] == ["private_cloud_pilot"],
                    path,
                    "project review is only CigDet v1 private inspection",
                )
                require(
                    rights["layers"]["media"] == "CC-BY-4.0"
                    and rights["layers"]["annotation"] == "CC-BY-4.0",
                    path,
                    "project review requires the verified declared license",
                )
                project = entry["project_review"]
                fields(
                    project,
                    {
                        "institution_status",
                        "owner_authority",
                        "manager_authority",
                        "assessment",
                        "controls",
                        "mandatory_blocks",
                    },
                    path,
                )
                require(
                    project["institution_status"] == "UNDETERMINED",
                    path,
                    "internal review cannot manufacture external ethics status",
                )
                for key in ("owner_authority", "manager_authority", "assessment"):
                    text(project[key], path)
                    refs([project[key]], nonempty=True, readable=True)
                    require(
                        sources[project[key]]["kind"] == "decision_record",
                        path,
                        "license/docs cannot substitute an owner/manager assessment decision",
                    )
                    require(project[key] in entry["evidence"], path, "review evidence omitted")
                require(
                    len(
                        {
                            project["owner_authority"],
                            project["manager_authority"],
                            project["assessment"],
                        }
                    )
                    == 3,
                    path,
                    "review roles need distinct records",
                )
                strings(project["controls"], path)
                require(
                    set(project["controls"]) == CIGDET_CONTROLS,
                    path,
                    "inspection controls cannot be removed or expanded",
                )
                strings(project["mandatory_blocks"], path, nonempty=False)
                require(
                    set(project["mandatory_blocks"]) <= DIMENSIONS, path, "unknown blocker scope"
                )
                require(
                    any(
                        sources[key]["url"] == "https://data.mendeley.com/datasets/6hyrr8typ7/1"
                        and sources[key]["result"] == "read"
                        for key in entry["evidence"]
                    ),
                    path,
                    "missing official CigDet license observation",
                )
            text(entry["id"], path)
            require(entry["id"] not in prior, path, "duplicate decision/condition ID")
            target = entry["supersedes"]
            require(
                target is None or (target in prior and target not in superseded),
                path,
                "invalid/ambiguous supersession",
            )
            refs(entry["evidence"])
            if entry["date"] is not None:
                dated(entry["date"])
            text(entry["reviewer"], path, nullable=True)
            if condition:
                strings(entry["operations"], path)
                require(
                    set(entry["operations"]) <= DIMENSIONS, path, "unknown conditional operation"
                )
                text(entry["requirement"], path)
                require(
                    entry["status"] in {"pending", "satisfied", "revoked"},
                    path,
                    "invalid condition status",
                )
                if target is not None:
                    require(
                        set(entry["operations"]) == set(prior[target]["operations"]),
                        path,
                        "condition supersession cannot drop operations",
                    )
                needs_human = entry["status"] != "pending"
            else:
                strings(entry["scopes"], path)
                require(set(entry["scopes"]) <= SCOPES.keys(), path, "unknown approval scope")
                require(
                    entry["purpose"] == record["purpose"] == "academic_research",
                    path,
                    "approval outside authorized purpose",
                )
                require(
                    entry["status"] in {"approved", "restricted", "revoked"},
                    path,
                    "invalid decision status",
                )
                require(
                    type(entry["conditions_reviewed"]) is bool,
                    path,
                    "expected explicit conditions review",
                )
                text(entry["limitations"], path)
                needs_human = True
            if needs_human:
                require(
                    bool(entry["reviewer"]) and bool(entry["date"]) and bool(entry["evidence"]),
                    path,
                    "missing human reviewer/date/evidence",
                )
                refs(entry["evidence"], nonempty=True, readable=True)
            if target is not None:
                # Only pending conditions may be undated. Their date is unknown,
                # not a lower bound invented for the later human decision.
                prior_date = prior[target]["date"]
                require(
                    entry["date"] is not None
                    and (prior_date is None or entry["date"] >= prior_date),
                    path,
                    "supersession needs chronological decision",
                )
                superseded.add(target)
            prior[entry["id"]] = entry

    history(rights["condition_checks"], True)
    history(rights["decisions"], False)
    ethics = record["ethics"]
    fields(ethics, {"status", "reviewer", "date", "reason", "evidence", "operations"}, path)
    require(ethics["status"] in {"pending", "approved", "excluded"}, path, "invalid ethics status")
    text(ethics["reason"], path)
    text(ethics["reviewer"], path, nullable=True)
    refs(ethics["evidence"])
    strings(ethics["operations"], path, nonempty=False)
    require(set(ethics["operations"]) <= DIMENSIONS, path, "invalid ethics scope")
    if ethics["date"] is not None:
        dated(ethics["date"])
    if ethics["status"] == "approved":
        require(
            bool(ethics["reviewer"])
            and bool(ethics["date"])
            and bool(ethics["evidence"])
            and bool(ethics["operations"]),
            path,
            "missing scoped human ethics decision",
        )
        refs(ethics["evidence"], nonempty=True, readable=True)

    covered: set[str] = set()
    conditions = active_entries(rights["condition_checks"])
    for entry in active_entries(rights["decisions"]):
        operations = required_operations(entry["scopes"])
        require(
            not covered & operations,
            path,
            "overlapping active decisions need explicit supersession",
        )
        covered.update(operations)
        if entry["status"] != "approved":
            continue
        require(entry["conditions_reviewed"], path, "license conditions not reviewed")
        if entry.get("review_basis") == CIGDET_REVIEW_BASIS:
            require(
                ethics["status"] == "pending",
                path,
                "external decision needs its own ordinary reviewed scope",
            )
            require(
                not set(entry["project_review"]["mandatory_blocks"]) & operations,
                path,
                "concrete required external barrier blocks the operation",
            )
        else:
            require(
                ethics["status"] == "approved" and operations <= set(ethics["operations"]),
                path,
                "required operation lacks ethical approval",
            )
        for operation in operations:
            permission = rights["permissions"][operation]
            require(
                permission in {"permitted", "conditional"},
                path,
                "required operation permission unresolved/prohibited",
            )
            checks = [check for check in conditions if operation in check["operations"]]
            require(
                permission != "conditional" or bool(checks),
                path,
                "conditional permission lacks condition evidence",
            )
            require(
                all(check["status"] == "satisfied" for check in checks),
                path,
                "unfulfilled license conditions",
            )
    approved = approved_operations(record)
    if approved:
        require(
            rights["status"] == "limited_approval" and record["status"] == "rights_approved",
            path,
            "scoped approval/status mismatch",
        )
    else:
        require(
            rights["status"] != "limited_approval" and record["status"] != "rights_approved",
            path,
            "no active approval",
        )
    if not approved and (
        rights["status"] == "restricted"
        or any(
            entry["status"] in {"restricted", "revoked"}
            for entry in active_entries(rights["decisions"])
        )
    ):
        require(
            rights["status"] in {"restricted", "rejected"}
            and record["status"] in {"restricted", "blocked", "rejected"},
            path,
            "restricted/revoked decision status mismatch",
        )
    require(
        rights["status"] != "rejected" or record["status"] == "rejected",
        path,
        "rejected rights/status mismatch",
    )
    require(
        ethics["status"] != "excluded" or record["status"] in {"blocked", "rejected"},
        path,
        "excluded ethics cannot be promoted",
    )
