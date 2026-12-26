"""Offline, bounded ZIP staging. No downloader, Drive client or dataset approval."""

from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, BinaryIO

if __package__:
    from .check_dataset_registry import fingerprint, validate_registry
    from .dataset_rights import approved_operations, required_operations
else:
    from check_dataset_registry import fingerprint, validate_registry
    from dataset_rights import approved_operations, required_operations


class IngestionError(ValueError):
    """Safe diagnostic; never echo input paths or media metadata."""


def require(ok: bool, reason: str) -> None:
    if not ok:
        raise IngestionError(reason)


@dataclass(frozen=True)
class Limits:
    archive_bytes: int = 8 * 1024 * 1024
    file_bytes: int = 2 * 1024 * 1024
    total_bytes: int = 20 * 1024 * 1024
    members: int = 256
    compression_ratio: int = 200

    def __post_init__(self) -> None:
        require(
            all(type(v) is int and v > 0 for v in vars(self).values()),
            "Limits must be positive integers.",
        )


def preflight(document: Any, candidate_id: str, scope: str) -> dict[str, str]:
    """Evaluate existing scoped human decisions; cannot create a grant or perform I/O."""
    validate_registry(document)
    require(
        scope in {"retrieval_inspection", "private_cloud_pilot"}, "Unsupported ingestion scope."
    )
    records = [r for r in document["records"] if r["id"] == candidate_id]
    require(len(records) == 1, "Candidate not registered.")
    require(
        required_operations([scope]) <= approved_operations(records[0]),
        "Required scoped rights/ethics approval is missing.",
    )
    return {"candidate_id": candidate_id, "scope": scope, "registry_sha256": fingerprint(document)}


def sha256_file(stream: BinaryIO, limit: int) -> str:
    digest = hashlib.sha256()
    total = 0
    while chunk := stream.read(65536):
        total += len(chunk)
        require(total <= limit, "Archive exceeds byte budget.")
        digest.update(chunk)
    return digest.hexdigest()


def _no_links(path: Path) -> None:
    require(
        not any(p.is_symlink() or p.is_junction() for p in (path, *path.parents)),
        "Symlink/junction path is forbidden.",
    )


def _inside_git(path: Path) -> bool:
    return any((parent / ".git").exists() for parent in (path, *path.parents))


def _member_path(info: zipfile.ZipInfo) -> str:
    raw = info.orig_filename
    name = raw[:-1] if info.is_dir() else raw
    parts = name.split("/")
    reserved = {
        "con",
        "prn",
        "aux",
        "nul",
        *(f"com{i}" for i in range(1, 10)),
        *(f"lpt{i}" for i in range(1, 10)),
    }
    require(
        0 < len(name) <= 200
        and "\\" not in name
        and "\x00" not in raw
        and all(
            re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,99}", p)
            and not p.endswith(".")
            and p.split(".")[0].lower() not in reserved
            for p in parts
        ),
        "Unsafe or nonportable archive member path.",
    )
    mode = info.external_attr >> 16
    kind = stat.S_IFMT(mode)
    require(kind in {0, stat.S_IFREG, stat.S_IFDIR}, "Archive links/special files are forbidden.")
    require(not (info.external_attr & 0x400), "Archive reparse points are forbidden.")
    require(kind != stat.S_IFDIR or info.is_dir(), "Inconsistent archive directory type.")
    require(not info.flag_bits & 1, "Encrypted archives are unsupported.")
    require(
        info.compress_type in {zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED},
        "Unsupported ZIP compression.",
    )
    return name


def _members(archive: zipfile.ZipFile, limits: Limits) -> list[tuple[zipfile.ZipInfo, str]]:
    entries = archive.infolist()
    require(0 < len(entries) <= limits.members, "Archive member count outside budget.")
    result: list[tuple[zipfile.ZipInfo, str]] = []
    names: set[str] = set()
    files: set[str] = set()
    spellings: dict[str, str] = {}
    total = 0
    for info in entries:
        name = _member_path(info)
        key = name.casefold()
        require(key not in names, "Duplicate/case-colliding archive member.")
        names.add(key)
        for i in range(1, len(name.split("/")) + 1):
            prefix = "/".join(name.split("/")[:i])
            require(
                spellings.get(prefix.casefold(), prefix) == prefix,
                "Case-colliding archive directory.",
            )
            spellings[prefix.casefold()] = prefix
        require(0 <= info.file_size <= limits.file_bytes, "Archive member exceeds byte budget.")
        total += info.file_size
        require(total <= limits.total_bytes, "Archive exceeds expanded byte budget.")
        require(
            info.file_size <= max(1, info.compress_size) * limits.compression_ratio,
            "Archive compression ratio exceeds budget.",
        )
        if info.is_dir():
            require(info.file_size == 0, "Directory contains unexpected payload.")
        else:
            files.add(key)
        result.append((info, name))
    require(bool(files), "Archive has no regular files.")
    for name in names:
        require(
            not any(p.as_posix() in files for p in Path(name).parents if str(p) != "."),
            "File/directory archive collision.",
        )
    return result


def _json_bytes(value: Any) -> bytes:
    return (
        json.dumps(
            value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False
        ).encode("utf-8")
        + b"\n"
    )


def _verify_existing(destination: Path, expected: dict[str, Any]) -> None:
    _no_links(destination)
    require(stat.S_ISDIR(destination.lstat().st_mode), "Staging destination collision.")
    # Inventory metadata without following links or opening any file. Even an
    # unrelated FIFO/socket must be rejected before the manifest is read.
    pending = [destination]
    files: list[str] = []
    count = 0
    while pending:
        directory = pending.pop()
        for path in directory.iterdir():
            count += 1
            require(
                count <= expected["limits"]["members"] * 201 + 2,
                "Existing stage inventory exceeds budget.",
            )
            _no_links(path)
            mode = path.lstat().st_mode
            require(
                stat.S_ISDIR(mode) or stat.S_ISREG(mode),
                "Existing stage special file is forbidden.",
            )
            if stat.S_ISDIR(mode):
                pending.append(path)
            else:
                files.append(path.relative_to(destination).as_posix())
    require(
        sorted(files)
        == sorted(["manifest.json", *("payload/" + f["path"] for f in expected["files"])]),
        "Unexpected files in existing stage.",
    )
    require(
        (destination / "manifest.json").read_bytes() == _json_bytes(expected),
        "Existing manifest differs; refusing overwrite.",
    )
    data = destination / "payload"
    for entry in expected["files"]:
        path = data / entry["path"]
        require(path.stat().st_size == entry["bytes"], "Existing stage size mismatch.")
        with path.open("rb") as stream:
            require(
                sha256_file(stream, entry["bytes"]) == entry["sha256"],
                "Existing stage checksum mismatch.",
            )


def extract_zip(
    archive_path: Path,
    expected_sha256: str,
    staging_root: Path,
    provenance: dict[str, str],
    *,
    synthetic: bool,
    limits: Limits,
) -> dict[str, Any]:
    """Low-level parser safety only; real orchestration must use stage_dataset."""
    require(bool(re.fullmatch(r"[0-9a-f]{64}", expected_sha256)), "Expected SHA256 is required.")
    _no_links(archive_path)
    _no_links(staging_root)
    require(stat.S_ISREG(archive_path.stat().st_mode), "Archive must be a regular file.")
    with archive_path.open("rb") as source:
        require(stat.S_ISREG(os.fstat(source.fileno()).st_mode), "Archive must be a regular file.")
        require(
            sha256_file(source, limits.archive_bytes) == expected_sha256, "Archive SHA256 mismatch."
        )
        source.seek(0)
        with zipfile.ZipFile(source) as archive:
            members = _members(archive, limits)
            staging_root.mkdir(parents=True, exist_ok=True)
            destination = staging_root / expected_sha256
            # Only this newly owned temporary directory is cleaned on failure.
            with tempfile.TemporaryDirectory(prefix=".pending-", dir=staging_root) as scratch:
                temporary = Path(scratch) / "stage"
                payload = temporary / "payload"
                payload.mkdir(parents=True)
                files: list[dict[str, Any]] = []
                total = 0
                for info, name in sorted(members, key=lambda item: item[1]):
                    target = payload / name
                    if info.is_dir():
                        target.mkdir(parents=True, exist_ok=True)
                        continue
                    target.parent.mkdir(parents=True, exist_ok=True)
                    digest = hashlib.sha256()
                    size = 0
                    with archive.open(info) as reader, target.open("xb") as writer:
                        while chunk := reader.read(65536):
                            size += len(chunk)
                            total += len(chunk)
                            require(
                                size <= limits.file_bytes and total <= limits.total_bytes,
                                "Streamed payload exceeds byte budget.",
                            )
                            writer.write(chunk)
                            digest.update(chunk)
                    require(size == info.file_size, "Expanded file size mismatch.")
                    files.append({"path": name, "bytes": size, "sha256": digest.hexdigest()})
                manifest: dict[str, Any] = {
                    "schema_version": 1,
                    "work_package": "M1-WP02",
                    "synthetic": synthetic,
                    "archive_sha256": expected_sha256,
                    "provenance": provenance,
                    "status": "staged_not_validated",
                    "training_ready": False,
                    "limits": vars(limits),
                    "files": files,
                    "total_bytes": total,
                }
                (temporary / "manifest.json").write_bytes(_json_bytes(manifest))
                if destination.exists() or destination.is_symlink():
                    _verify_existing(destination, manifest)
                else:
                    temporary.rename(destination)
                return manifest


def stage_dataset(
    archive: Path,
    expected_sha256: str,
    staging_root: Path,
    document: Any,
    candidate_id: str,
    *,
    execution_authorized: bool = False,
    limits: Limits = Limits(),
) -> dict[str, Any]:
    """Offline future entry point. Gate before any payload I/O; no registry promotion."""
    require(execution_authorized, "Separate user authorization to execute ingestion is required.")
    provenance = preflight(document, candidate_id, "private_cloud_pilot")
    try:
        require(
            not _inside_git(staging_root.resolve()),
            "Real staging inside a Git checkout is forbidden.",
        )
        return extract_zip(
            archive, expected_sha256, staging_root, provenance, synthetic=False, limits=limits
        )
    except IngestionError:
        raise
    except (OSError, ValueError, RuntimeError, EOFError, zipfile.BadZipFile):
        raise IngestionError("Staging failed; raw input and paths omitted.") from None


def synthetic_smoke(staging_root: Path) -> dict[str, Any]:
    """Generate our own tiny geometric fixture; never accepts external payload input."""
    _no_links(staging_root)
    if _inside_git(staging_root.resolve()):
        require(
            any(
                p.name in {".tools", "ingestion-runs"}
                for p in (staging_root, *staging_root.parents)
            ),
            "Use an ignored synthetic output directory.",
        )
    staging_root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".fixture-", dir=staging_root) as fixture:
        archive = Path(fixture) / "shapes.zip"
        samples = {
            "images/shape.ppm": b"P3\n2 2\n255\n255 0 0 255 0 0\n0 0 0 0 0 0\n",
            "labels/shapes.json": b'{"synthetic":true,"shape_box_xywh":[0,0,2,1]}\n',
        }
        with zipfile.ZipFile(archive, "w") as writer:
            for name, content in sorted(samples.items()):
                info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                info.external_attr = (stat.S_IFREG | 0o600) << 16
                writer.writestr(info, content)
        with archive.open("rb") as stream:
            digest = sha256_file(stream, Limits().archive_bytes)
        return extract_zip(
            archive,
            digest,
            staging_root,
            {"candidate_id": "synthetic-shapes", "scope": "synthetic_only"},
            synthetic=True,
            limits=Limits(),
        )
