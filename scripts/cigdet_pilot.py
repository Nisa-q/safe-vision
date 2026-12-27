"""Remote-only, gated CigDet inspection orchestration. No model/training operations."""

from __future__ import annotations

import importlib.util
import json
import os
import platform
import re
import shutil
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, BinaryIO

from scripts.canonical_data import digest, encoded
from scripts.check_dataset_registry import fingerprint, validate_registry, validate_transition
from scripts.cigdet_audit import no_links
from scripts.ingestion import IngestionError, Limits, extract_zip, preflight, require, sha256_file

DATASET_URL = "https://data.mendeley.com/datasets/6hyrr8typ7/1"
METADATA_URL = "https://data.mendeley.com/public-api/datasets/6hyrr8typ7?version=1"
MIB = 1024 * 1024
# Explicit pilot ceilings, NOT measured dataset sizes; original ingestion defaults unchanged.
PILOT_LIMITS = Limits(
    archive_bytes=256 * MIB,
    file_bytes=16 * MIB,
    total_bytes=512 * MIB,
    members=2500,
    compression_ratio=100,
)
FOLDERS = (
    "incoming",
    "datasets/raw",
    "datasets/interim",
    "datasets/processed",
    "datasets/annotations",
    "datasets/masks",
    "datasets/splits",
    "models/pretrained",
    "models/checkpoints",
    "models/exported",
    "experiments/object_detection",
    "experiments/scene_detection",
    "experiments/inpainting",
    "reports/dataset_audits",
    "reports/benchmarks",
)
REDIRECT_HOSTS = {
    "data.mendeley.com",
    "prod-dcd-datasets-public-files-eu-west-1.s3.eu-west-1.amazonaws.com",
    "prod-dcd-datasets-cache-zipfiles.s3.eu-west-1.amazonaws.com",
}


def remote_environment() -> None:
    try:
        is_colab = importlib.util.find_spec("google.colab") is not None
    except ModuleNotFoundError:
        is_colab = False
    require(
        platform.system() == "Linux" and is_colab and Path("/content").is_dir(),
        "Real payload operations require the user's remote Colab runtime.",
    )


def initialize_drive(root: Path) -> None:
    remote_environment()
    no_links(root)
    require(os.path.ismount(root.parent.parent), "Mount Drive through the user consent cell first.")
    for folder in FOLDERS:
        path = root / folder
        no_links(path)
        path.mkdir(parents=True, exist_ok=True)
        require(path.is_dir(), "Drive folder collision.")


def pilot_preflight(
    base: Any, reviewed: Any, *, execution_authorized: bool = False
) -> dict[str, str]:
    require(execution_authorized, "Explicit owner execution authority missing.")
    validate_registry(base)
    validate_registry(reviewed)
    validate_transition(base, reviewed)
    # Full registry validation enforces the recorded narrow manager risk review,
    # or the existing ordinary scoped ethics route; this bool alone grants nothing.
    try:
        return preflight(reviewed, "cigdet-v1", "private_cloud_pilot")
    except IngestionError:
        raise IngestionError(
            "No current reviewed CigDet scope; blocked/revoked/required barriers stop I/O. "
            "The manager risk review is distinct from institutional ethics approval."
        ) from None


def _allowed(url: str) -> bool:
    p = urllib.parse.urlsplit(url)
    return (
        p.scheme == "https"
        and p.hostname in REDIRECT_HOSTS
        and p.port in (None, 443)
        and not p.username
        and not p.password
        and not p.fragment
    )


class OfficialRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(
        self, req: Any, fp: Any, code: int, msg: str, headers: Any, newurl: str
    ) -> urllib.request.Request | None:
        require(_allowed(newurl), "Unexpected download redirect; stop without bypass.")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def source_metadata(
    base: Any, reviewed: Any, *, execution_authorized: bool = False
) -> dict[str, Any]:
    pilot_preflight(base, reviewed, execution_authorized=execution_authorized)
    remote_environment()
    try:
        with urllib.request.build_opener(OfficialRedirect()).open(METADATA_URL, timeout=30) as r:
            require(r.headers.get_content_type() == "application/json", "Metadata is not JSON.")
            raw = r.read(MIB + 1)
            require(len(raw) <= MIB, "Metadata budget exceeded.")
        metadata: Any = json.loads(raw)
        require(isinstance(metadata, dict), "Invalid source metadata.")
        require(
            metadata.get("id") == "6hyrr8typ7"
            and type(metadata.get("version")) is int
            and metadata["version"] == 1,
            "Dataset/version mismatch.",
        )
        return metadata
    except (OSError, ValueError):
        raise IngestionError(
            "Official metadata unavailable; no alternate source or bypass."
        ) from None


def select_archive(metadata: dict[str, Any]) -> dict[str, Any]:
    """Fail on unknown API shape, multiple files or unsupported archive, not guess URLs."""
    files: Any = metadata.get("files")
    require(
        type(files) is list and len(files) == 1,
        "Expected one official archive; review file layout.",
    )
    entry: Any = files[0]
    require(
        type(entry) is dict and str(entry.get("filename", "")).lower().endswith(".zip"),
        "Only ZIP is supported; do not rename RAR/TAR or relax extraction.",
    )
    details: Any = entry.get("content_details")
    require(type(details) is dict, "Missing official file metadata.")
    url = details.get("download_url")
    require(isinstance(url, str) and _allowed(url), "Unapproved official file URL.")
    require(
        urllib.parse.urlsplit(url).hostname == "data.mendeley.com"
        and urllib.parse.urlsplit(url).path.startswith("/public-files/datasets/6hyrr8typ7/"),
        "Archive must originate from the official CigDet record.",
    )
    size = details.get("size")
    require(
        type(size) is int and 0 < size <= PILOT_LIMITS.archive_bytes,
        "Official archive size missing or outside explicit pilot budget.",
    )
    expected = details.get("sha256_hash")
    require(
        expected is None
        or (isinstance(expected, str) and re.fullmatch(r"[0-9a-f]{64}", expected) is not None),
        "Invalid publisher checksum.",
    )
    return {"url": url, "bytes": size, "publisher_sha256": expected}


def download_archive(
    base: Any,
    reviewed: Any,
    metadata: dict[str, Any],
    scratch: Path,
    *,
    execution_authorized: bool = False,
) -> tuple[Path, dict[str, Any]]:
    provenance = pilot_preflight(base, reviewed, execution_authorized=execution_authorized)
    remote_scratch(scratch)
    archive = select_archive(metadata)
    scratch.mkdir(parents=True, exist_ok=True)
    # Fresh run path, never overwrite an existing archive.
    target = scratch / "cigdet-v1.zip"
    count = 0
    try:
        with target.open("xb") as writer:
            with urllib.request.build_opener(OfficialRedirect()).open(
                archive["url"], timeout=60
            ) as r:
                require(_allowed(r.geturl()), "Unexpected final download host.")
                count = copy_bounded(r, writer, archive["bytes"], PILOT_LIMITS.archive_bytes)
        require(count == archive["bytes"], "Incomplete archive download.")
        with target.open("rb") as stream:
            sha = sha256_file(stream, PILOT_LIMITS.archive_bytes)
        if archive["publisher_sha256"] is not None:
            require(sha == archive["publisher_sha256"], "Publisher SHA256 mismatch.")
        return target, {
            "archive_sha256": sha,
            "archive_bytes": count,
            "publisher_sha256_available": archive["publisher_sha256"] is not None,
            "integrity_claim": "publisher_sha256_match"
            if archive["publisher_sha256"]
            else "locally_recorded_sha256_not_independent_authenticity",
            "registry_sha256": fingerprint(reviewed),
            "provenance": provenance,
            "metadata_sha256": digest(encoded(metadata)),
            "training_ready": False,
        }
    except (OSError, ValueError):
        # Keep failed fresh run quarantined; do not overwrite or resume uncertain bytes.
        raise IngestionError(
            "Download failed; fresh run quarantined, raw diagnostics omitted."
        ) from None


def stage_archive(
    base: Any,
    reviewed: Any,
    archive: Path,
    record: dict[str, Any],
    scratch: Path,
    *,
    execution_authorized: bool = False,
) -> dict[str, Any]:
    provenance = pilot_preflight(base, reviewed, execution_authorized=execution_authorized)
    remote_scratch(scratch)
    require(
        record["registry_sha256"] == provenance["registry_sha256"], "Registry revision changed."
    )
    return extract_zip(
        archive, record["archive_sha256"], scratch, provenance, synthetic=False, limits=PILOT_LIMITS
    )


def persist_archive(
    base: Any,
    reviewed: Any,
    source: Path,
    raw_root: Path,
    record: dict[str, Any],
    *,
    execution_authorized: bool = False,
) -> Path:
    provenance = pilot_preflight(base, reviewed, execution_authorized=execution_authorized)
    require(
        record["registry_sha256"] == provenance["registry_sha256"], "Registry revision changed."
    )
    remote_environment()
    no_links(source)
    no_links(raw_root)
    mount = Path("/content") / "drive"
    require(
        os.path.ismount(mount) and raw_root.resolve().is_relative_to(mount),
        "Persistent payload only in mounted private Drive.",
    )
    destination = raw_root / record["archive_sha256"]
    destination.mkdir(parents=True, exist_ok=True)
    target = destination / "cigdet-v1.zip"
    no_links(target)
    require(
        shutil.disk_usage(raw_root).free >= record["archive_bytes"], "Drive quota insufficient."
    )
    with source.open("rb") as reader, target.open("xb") as writer:
        shutil.copyfileobj(reader, writer, length=65536)
    with target.open("rb") as reader:
        require(
            sha256_file(reader, PILOT_LIMITS.archive_bytes) == record["archive_sha256"],
            "Private Drive copy checksum mismatch.",
        )
    return target


def source_check(checkout: Path, revision: str) -> dict[str, Any]:
    import subprocess

    actual = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=checkout, text=True).strip()
    changed = subprocess.check_output(
        ["git", "status", "--porcelain", "--untracked-files=no"], cwd=checkout
    ).strip()
    require(actual == revision and not changed, "Pinned source revision/cleanliness mismatch.")
    names = (
        "cigdet_pilot.py",
        "cigdet_manual.py",
        "cigdet_audit.py",
        "cigdet_review.py",
        "cigdet_session.py",
        "ingestion.py",
        "check_dataset_registry.py",
        "dataset_rights.py",
        "registry_validation.py",
        "canonical_data.py",
    )
    return {
        "commit": actual,
        "tracked_changes": False,
        "implementation_sha256": {
            n: digest((checkout / "scripts" / n).read_bytes()) for n in names
        },
        "python": sys.version.split()[0],
    }


def copy_bounded(reader: BinaryIO, writer: BinaryIO, expected: int, limit: int) -> int:
    require(type(expected) is int and 0 < expected <= limit, "Invalid transfer budget.")
    count = 0
    while chunk := reader.read(65536):
        count += len(chunk)
        require(count <= expected and count <= limit, "Transfer byte budget exceeded.")
        writer.write(chunk)
    require(count == expected, "Truncated transfer.")
    return count


def remote_scratch(scratch: Path) -> None:
    remote_environment()
    no_links(scratch)
    resolved = scratch.resolve()
    require(
        resolved.is_relative_to(Path("/content"))
        and not any(
            p.name == "drive" or (p / ".git").exists() for p in (resolved, *resolved.parents)
        ),
        "Real staging only in remote ephemeral scratch outside Drive/Git.",
    )
