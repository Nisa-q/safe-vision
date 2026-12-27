"""Owner-authorized manual CigDet transport; payload operations remain Colab-only."""

from __future__ import annotations

import hashlib
import os
import shutil
import stat
import tempfile
import zipfile
from pathlib import Path
from typing import Any

from scripts.canonical_data import digest, encoded
from scripts.check_dataset_registry import fingerprint
from scripts.cigdet_audit import no_links
from scripts.cigdet_pilot import DATASET_URL, PILOT_LIMITS, pilot_preflight, remote_scratch
from scripts.cigdet_session import InspectionStop
from scripts.dataset_rights import active_entries

MANUAL_AUTHORITY = "cigdet-manual-intake-owner-authority"


def manual_authority(base: Any, reviewed: Any, *, execution_authorized: bool = False) -> Any:
    gate = pilot_preflight(base, reviewed, execution_authorized=execution_authorized)
    record = next(r for r in reviewed["records"] if r["id"] == "cigdet-v1")
    sources = {s["id"]: s for s in reviewed["sources"]}
    source = sources.get(MANUAL_AUTHORITY, {})
    if not (
        source.get("kind") == "decision_record"
        and source.get("result") == "read"
        and any(
            e["status"] == "approved"
            and e["scopes"] == ["private_cloud_pilot"]
            and MANUAL_AUTHORITY in e["evidence"]
            for e in active_entries(record["rights"]["decisions"])
        )
    ):
        raise InspectionStop("SCOPE_REVIEW")
    return gate


def _identity(info: os.stat_result) -> tuple[int, int, int, int]:
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns


def copy_manual_zip(source: Path, scratch: Path) -> tuple[Path, str, int]:
    """Bounded transport primitive. Caller enforces scope and remote Drive boundary."""
    no_links(source)
    info = source.lstat()
    if not stat.S_ISREG(info.st_mode):
        raise InspectionStop("INPUT_TYPE")
    if not 0 < info.st_size <= PILOT_LIMITS.archive_bytes:
        raise InspectionStop("SIZE_LIMIT")
    no_links(scratch)
    scratch.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(scratch).free < info.st_size + PILOT_LIMITS.total_bytes:
        raise InspectionStop("FILESYSTEM_IO")
    target = Path(tempfile.mkdtemp(prefix="manual-", dir=scratch)) / "cigdet-v1.zip"
    sha = hashlib.sha256()
    count = 0
    # O_NOFOLLOW where available, plus lstat/fstat identity checks before any read.
    flags = (
        os.O_RDONLY
        | getattr(os, "O_BINARY", 0)
        | getattr(os, "O_NOFOLLOW", 0)
        | getattr(os, "O_NONBLOCK", 0)
    )
    with os.fdopen(os.open(source, flags), "rb") as reader, target.open("xb") as writer:
        opened = os.fstat(reader.fileno())
        if not stat.S_ISREG(opened.st_mode) or _identity(opened) != _identity(info):
            raise InspectionStop("SOURCE_CHANGED")
        while chunk := reader.read(65536):
            count += len(chunk)
            if count > info.st_size or count > PILOT_LIMITS.archive_bytes:
                raise InspectionStop("SOURCE_CHANGED")
            writer.write(chunk)
            sha.update(chunk)
        if _identity(os.fstat(reader.fileno())) != _identity(info):
            raise InspectionStop("SOURCE_CHANGED")
    no_links(source)
    if count != info.st_size or _identity(source.lstat()) != _identity(info):
        raise InspectionStop("SOURCE_CHANGED")
    with target.open("rb") as reader:
        if reader.read(4) != b"PK\x03\x04" or not zipfile.is_zipfile(reader):
            raise InspectionStop("ARCHIVE_INVALID")
    # CRC/decompression checks occur in the existing bounded extract_zip stage.
    return target, sha.hexdigest(), count


def manual_archive_intake(
    base: Any,
    reviewed: Any,
    drive_root: Path,
    scratch: Path,
    *,
    execution_authorized: bool = False,
) -> tuple[Path, dict[str, Any]]:
    provenance = manual_authority(base, reviewed, execution_authorized=execution_authorized)
    remote_scratch(scratch)
    no_links(drive_root)
    mount = Path("/content") / "drive"
    if drive_root != mount / "MyDrive" / "SafeVision" or not os.path.ismount(mount):
        raise InspectionStop("ACCESS_DENIED")
    archive, sha, size = copy_manual_zip(drive_root / "incoming" / "CigDet_dataset.zip", scratch)
    source_claim = {
        "source_page": DATASET_URL,
        "dataset_id": "6hyrr8typ7",
        "version": 1,
        "filename": "CigDet_dataset.zip",
        "publisher_display_size": "33.1 MB (rounded)",
        "publisher_exact_bytes": None,
        "acquisition_method": "owner_official_browser_to_private_drive",
        "transfer_reference": "SafeVision/incoming/CigDet_dataset.zip",
        "source_attestation": "owner_reported_official_browser_download_not_independently_verified",
        "authority_reference": MANUAL_AUTHORITY,
    }
    return archive, {
        "archive_sha256": sha,
        "archive_bytes": size,
        "publisher_sha256_available": False,
        "integrity_claim": "locally_recorded_sha256_not_independent_authenticity",
        "registry_sha256": fingerprint(reviewed),
        "provenance": provenance,
        "metadata_sha256": digest(encoded(source_claim)),
        "manual_transfer": source_claim,
        "training_ready": False,
    }
