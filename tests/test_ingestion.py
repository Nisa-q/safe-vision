"""Offline synthetic ZIP/rights/index regressions; no dataset payloads or cloud access."""

import copy
import hashlib
import json
import os
import stat
import struct
import subprocess
import zipfile
from collections.abc import Sequence
from contextlib import nullcontext
from pathlib import Path
from typing import Any

import pytest

from scripts import ingest_dataset
from scripts.check_data_git import main as check_git
from scripts.check_data_git import prohibited
from scripts.check_dataset_registry import DEFAULT, load_registry
from scripts.dataset_rights import DIMENSIONS, SCOPES, approved_operations
from scripts.ingestion import (
    IngestionError,
    Limits,
    extract_zip,
    preflight,
    stage_dataset,
    synthetic_smoke,
)


@pytest.fixture
def approved_metadata() -> dict[str, Any]:
    # Reuse only the schema shape; all claims/decisions belong to fictitious shapes.
    record = copy.deepcopy(load_registry(DEFAULT)["records"][0])
    record.update(
        id="synthetic-shapes",
        name="Fictitious Shapes",
        status="rights_approved",
        source_ids=["synthetic-doc"],
        citation=None,
    )
    record["scores"] = {
        k: {"value": None, "basis": "Synthetic unknown.", "evidence": []} for k in record["scores"]
    }
    rights = record["rights"]
    rights.update(
        status="limited_approval",
        legacy_permissions=None,
        evidence=[],
        condition_checks=[],
        permissions={key: "unknown" for key in DIMENSIONS},
    )
    rights["permissions"].update(dict.fromkeys(SCOPES["private_cloud_pilot"], "permitted"))
    rights["decisions"] = [
        {
            "id": "synthetic-pilot",
            "status": "approved",
            "purpose": "academic_research",
            "scopes": ["private_cloud_pilot"],
            "reviewer": "fictitious-reviewer",
            "date": "2026-12-11",
            "evidence": ["synthetic-doc"],
            "limitations": "Fictitious test only.",
            "conditions_reviewed": True,
            "supersedes": None,
        }
    ]
    record["ethics"].update(
        status="approved",
        reviewer="fictitious-reviewer",
        date="2026-12-11",
        evidence=["synthetic-doc"],
        operations=sorted(SCOPES["private_cloud_pilot"]),
    )
    return {
        "schema_version": 2,
        "work_package": "M1-WP01",
        "checked_at": "2026-12-11",
        "revisions": [],
        "records": [record],
        "sources": [
            {
                "id": "synthetic-doc",
                "url": "https://example.org/fixture",
                "title": "Synthetic source",
                "kind": "official_docs",
                "published_at": None,
                "checked_at": "2026-12-11",
                "result": "read",
                "supersedes": None,
            }
        ],
    }


def make_zip(
    tmp_path: Path, entries: Sequence[tuple[str | zipfile.ZipInfo, bytes]]
) -> tuple[Path, str]:
    archive = tmp_path / "fixture.zip"
    names = [name.filename if isinstance(name, zipfile.ZipInfo) else name for name, _ in entries]
    expected_warning = (
        pytest.warns(UserWarning, match="Duplicate name")
        if len(names) != len(set(names))
        else nullcontext()
    )
    with expected_warning, zipfile.ZipFile(archive, "w") as writer:
        for name, content in entries:
            writer.writestr(name, content)
    return archive, hashlib.sha256(archive.read_bytes()).hexdigest()


def stage(archive: Path, digest: str, root: Path, limits: Limits | None = None) -> dict[str, Any]:
    return extract_zip(
        archive,
        digest,
        root,
        {"candidate_id": "synthetic-shapes", "scope": "synthetic_only"},
        synthetic=True,
        limits=limits or Limits(),
    )


def test_preflight_scopes_and_real_registry() -> None:
    document = load_registry(DEFAULT)
    for record in document["records"]:
        if SCOPES["private_cloud_pilot"] <= approved_operations(record):
            preflight(document, record["id"], "private_cloud_pilot")
        else:
            with pytest.raises(IngestionError, match="approval"):
                preflight(document, record["id"], "private_cloud_pilot")


def test_preflight_valid_scope_is_not_execution_authority(
    approved_metadata: dict[str, Any], tmp_path: Path
) -> None:
    result = preflight(approved_metadata, "synthetic-shapes", "private_cloud_pilot")
    assert len(result["registry_sha256"]) == 64
    missing = tmp_path / "no-payload.zip"
    with pytest.raises(IngestionError, match="Separate user authorization"):
        stage_dataset(missing, "0" * 64, tmp_path / "out", approved_metadata, "synthetic-shapes")
    with pytest.raises(IngestionError, match="Unsupported"):
        preflight(approved_metadata, "synthetic-shapes", "metrics_publication")
    with pytest.raises(IngestionError, match="not registered"):
        preflight(approved_metadata, "unknown", "retrieval_inspection")


def test_wrong_rights_block_before_payload_io(
    approved_metadata: dict[str, Any], tmp_path: Path
) -> None:
    doc = approved_metadata
    doc["records"][0]["rights"]["decisions"][0]["scopes"] = ["retrieval_inspection"]
    preflight(doc, "synthetic-shapes", "retrieval_inspection")
    with pytest.raises(IngestionError, match="approval"):
        stage_dataset(
            tmp_path / "missing.zip",
            "0" * 64,
            tmp_path / "out",
            doc,
            "synthetic-shapes",
            execution_authorized=True,
        )
    assert not (tmp_path / "out").exists()


def test_offline_stage_with_fictitious_gate(
    approved_metadata: dict[str, Any], tmp_path: Path
) -> None:
    archive, digest = make_zip(tmp_path, [("shapes.txt", b"synthetic geometry")])
    manifest = stage_dataset(
        archive,
        digest,
        tmp_path / "out",
        approved_metadata,
        "synthetic-shapes",
        execution_authorized=True,
    )
    assert not manifest["synthetic"] and not manifest["training_ready"]
    assert manifest["status"] == "staged_not_validated"
    assert approved_metadata["records"][0]["lifecycle"]["download"] == "not_downloaded"
    checkout = tmp_path / "checkout"
    (checkout / ".git").mkdir(parents=True)
    with pytest.raises(IngestionError, match="Git checkout"):
        stage_dataset(
            archive,
            digest,
            checkout / "data",
            approved_metadata,
            "synthetic-shapes",
            execution_authorized=True,
        )
    archive, _ = make_zip(tmp_path, [("SYNTHETIC_PRIVATE_SENTINEL", b"payload")])
    archive.write_bytes(archive.read_bytes().replace(b"payload", b"corrupt"))
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    with pytest.raises(IngestionError, match="raw input and paths omitted") as error:
        stage_dataset(
            archive,
            digest,
            tmp_path / "corrupt",
            approved_metadata,
            "synthetic-shapes",
            execution_authorized=True,
        )
    import traceback

    assert "SYNTHETIC_PRIVATE_SENTINEL" not in "".join(traceback.format_exception(error.value))


def test_smoke_reproducible_manifest_and_tamper_detection(tmp_path: Path) -> None:
    first = synthetic_smoke(tmp_path / "first")
    second = synthetic_smoke(tmp_path / "second")
    assert first == second and len(first["files"]) == 2
    assert first["synthetic"] and not first["training_ready"]
    destination = tmp_path / "first" / first["archive_sha256"]
    manifest_bytes = (destination / "manifest.json").read_bytes()
    assert synthetic_smoke(tmp_path / "first") == first
    assert (destination / "manifest.json").read_bytes() == manifest_bytes
    sample = destination / "payload/images/shape.ppm"
    sample.write_bytes(b"tampered")
    with pytest.raises(IngestionError, match="size mismatch"):
        synthetic_smoke(tmp_path / "first")
    assert sample.read_bytes() == b"tampered"  # No overwriting someone else's files.
    assert not list((tmp_path / "first").glob(".pending-*"))


@pytest.mark.parametrize(
    "name",
    [
        "../escape",
        "/absolute",
        "C:/drive",
        "a\\evil",
        "a/../evil",
        "a//b",
        "./evil",
        "CON.txt",
        "a/aux",
        "a/trailing.",
        "a:ads",
        ".git/config",
    ],
)
def test_zip_unsafe_paths_fail_without_publishing(tmp_path: Path, name: str) -> None:
    archive, digest = make_zip(tmp_path, [(name, b"synthetic")])
    if "\\" in name:
        # Windows' ZIP writer normalizes its separator: inject the unsafe header
        # bytes in both central/local records so this is the intended hostile ZIP.
        archive.write_bytes(
            archive.read_bytes().replace(name.replace("\\", "/").encode(), name.encode())
        )
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    root = tmp_path / "out"
    with pytest.raises(IngestionError, match="Unsafe"):
        stage(archive, digest, root)
    assert not root.exists()


@pytest.mark.parametrize("kind", [stat.S_IFLNK, stat.S_IFIFO, stat.S_IFCHR, stat.S_IFSOCK])
def test_zip_links_and_special_files_rejected(tmp_path: Path, kind: int) -> None:
    info = zipfile.ZipInfo("link")
    info.create_system = 3
    info.external_attr = (kind | 0o777) << 16
    archive, digest = make_zip(tmp_path, [(info, b"../outside")])
    with pytest.raises(IngestionError, match="links/special"):
        stage(archive, digest, tmp_path / "out")


@pytest.mark.parametrize(
    "names", [["same", "same"], ["same", "SAME"], ["a", "a/b"], ["a/b", "a"], ["A/x", "a/y"]]
)
def test_archive_collisions_rejected(tmp_path: Path, names: list[str]) -> None:
    archive, digest = make_zip(tmp_path, [(n, b"fixture") for n in names])
    with pytest.raises(IngestionError, match="[Cc]olli|Duplicate"):
        stage(archive, digest, tmp_path / "out")


@pytest.mark.parametrize(
    "limits",
    [Limits(archive_bytes=1), Limits(file_bytes=1), Limits(total_bytes=5), Limits(members=1)],
)
def test_declared_size_count_budgets(tmp_path: Path, limits: Limits) -> None:
    archive, digest = make_zip(tmp_path, [("a", b"1234"), ("b", b"5678")])
    with pytest.raises(IngestionError, match="budget"):
        stage(archive, digest, tmp_path / "out", limits)
    assert not (tmp_path / "out").exists()


def test_compression_bomb_crc_corruption_and_sha_mismatch(tmp_path: Path) -> None:
    info = zipfile.ZipInfo("zeros")
    info.compress_type = zipfile.ZIP_DEFLATED
    archive, digest = make_zip(tmp_path, [(info, b"0" * 10000)])
    with pytest.raises(IngestionError, match="ratio"):
        stage(archive, digest, tmp_path / "out", Limits(compression_ratio=2))
    archive, digest = make_zip(tmp_path, [("a", b"SYNTHETIC_PAYLOAD")])
    with pytest.raises(IngestionError, match="SHA256"):
        stage(archive, "0" * 64, tmp_path / "out")
    archive.write_bytes(archive.read_bytes().replace(b"SYNTHETIC_PAYLOAD", b"CORRUPTED_PAYLOD!"))
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    with pytest.raises(zipfile.BadZipFile):
        stage(archive, digest, tmp_path / "out")
    assert not (tmp_path / "out" / digest).exists()
    assert not list((tmp_path / "out").glob(".pending-*"))


@pytest.mark.parametrize("content", [b"not a zip", b"PK\x03\x04truncated", b"tar unsupported"])
def test_bad_or_unsupported_archive(tmp_path: Path, content: bytes) -> None:
    archive = tmp_path / "bad.zip"
    archive.write_bytes(content)
    with pytest.raises(zipfile.BadZipFile):
        stage(archive, hashlib.sha256(content).hexdigest(), tmp_path / "out")


def test_limits_and_existing_stage_collisions(tmp_path: Path) -> None:
    with pytest.raises(IngestionError):
        Limits(members=0)
    archive, digest = make_zip(tmp_path, [("a", b"fixture")])
    stage(archive, digest, tmp_path / "out")
    destination = tmp_path / "out" / digest
    (destination / "extra.txt").write_text("foreign file")
    with pytest.raises(IngestionError, match="Unexpected"):
        stage(archive, digest, tmp_path / "out")
    assert (destination / "extra.txt").exists()


def test_junction_ancestor_rejected_before_payload_io(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "junction"

    def is_junction(path: Path) -> bool:
        return path == root

    monkeypatch.setattr(Path, "is_junction", is_junction)
    with pytest.raises(IngestionError, match="junction"):
        stage(root / "missing.zip", "0" * 64, tmp_path / "out")
    assert not (tmp_path / "out").exists()


def test_cli_smoke_and_blocked_preflight(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(
        "sys.argv", ["ingest", "synthetic-smoke", "--output", str(tmp_path / "stage")]
    )
    assert ingest_dataset.main() == 0
    document = load_registry(DEFAULT)
    candidate = next(r for r in document["records"] if not approved_operations(r))
    monkeypatch.setattr("sys.argv", ["ingest", "preflight", "--candidate", candidate["id"]])
    assert ingest_dataset.main() == 2
    broken = tmp_path / "metadata.json"
    broken.write_text('{"SYNTHETIC_PRIVATE_SENTINEL":', encoding="utf-8")
    monkeypatch.setattr(
        "sys.argv", ["ingest", "preflight", "--candidate", "unknown", "--registry", str(broken)]
    )
    assert ingest_dataset.main() == 2
    assert "SYNTHETIC_PRIVATE_SENTINEL" not in capsys.readouterr().out


def test_index_guard_force_added_ignored_payload(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def git(*args: str) -> None:
        subprocess.run(["git", *args], cwd=tmp_path, capture_output=True, check=True)

    git("init", "--quiet")
    (tmp_path / ".gitignore").write_text("data/\n*.zip\n")
    (tmp_path / "data").mkdir()
    payload = tmp_path / "data/hidden.json"
    payload.write_text('{"synthetic":true}')
    git("add", ".gitignore")
    monkeypatch.chdir(tmp_path)
    assert check_git() == 0
    git("add", "--force", "data/hidden.json")
    assert check_git() == 1


@pytest.mark.parametrize(
    "path",
    [
        "data/raw/a.json",
        "staging/a.json",
        "INGESTION-RUNS/m.json",
        "datasets/raw/labels.json",
        "anything/photo.JPG",
        "safe.zip",
        "weights.onnx",
    ],
)
def test_git_guard_paths(path: str) -> None:
    assert prohibited(path)


def test_metadata_and_code_are_allowed_by_index_guard() -> None:
    assert prohibited(".tools/raw/labels.json")
    assert prohibited("PROJECT-DEVELOPMENT-METHODOLOGY.md")
    assert not prohibited("datasets/registry/candidates.json")
    assert not prohibited("scripts/ingestion.py")
    assert not prohibited("docs/reports/M1-WP02.md")
    assert json.loads(b'{"synthetic":true}')["synthetic"]


def test_empty_directory_only_and_unsupported_compression(tmp_path: Path) -> None:
    for entries in ([], [("empty/", b"")]):
        archive, digest = make_zip(tmp_path, entries)
        with pytest.raises(IngestionError):
            stage(archive, digest, tmp_path / "out")
    info = zipfile.ZipInfo("a")
    info.compress_type = zipfile.ZIP_BZIP2
    archive, digest = make_zip(tmp_path, [(info, b"synthetic")])
    with pytest.raises(IngestionError, match="compression"):
        stage(archive, digest, tmp_path / "out")


def test_encrypted_and_reparse_headers_rejected(tmp_path: Path) -> None:
    archive, _ = make_zip(tmp_path, [("a", b"fixture")])
    raw = bytearray(archive.read_bytes())
    for signature, offset in ((b"PK\x03\x04", 6), (b"PK\x01\x02", 8)):
        position = raw.index(signature) + offset
        flags = struct.unpack_from("<H", raw, position)[0]
        struct.pack_into("<H", raw, position, flags | 1)
    archive.write_bytes(raw)
    with pytest.raises(IngestionError, match="Encrypted"):
        stage(archive, hashlib.sha256(raw).hexdigest(), tmp_path / "out")
    info = zipfile.ZipInfo("a")
    info.external_attr = ((stat.S_IFREG | 0o600) << 16) | 0x400
    archive, digest = make_zip(tmp_path, [(info, b"fixture")])
    with pytest.raises(IngestionError, match="reparse"):
        stage(archive, digest, tmp_path / "out")


def test_index_guard_unavailable_fails_closed(monkeypatch: pytest.MonkeyPatch) -> None:
    from scripts import check_data_git

    def unavailable(*args: Any, **kwargs: Any) -> subprocess.CompletedProcess[bytes]:
        return subprocess.CompletedProcess(args=[], returncode=1, stdout=b"", stderr=b"private")

    monkeypatch.setattr(check_data_git.subprocess, "run", unavailable)
    assert check_data_git.main() == 1


@pytest.mark.parametrize("location", ["manifest.json", "payload/extra-fifo", "extra-fifo"])
def test_existing_special_file_rejected_before_any_manifest_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, location: str
) -> None:
    root = tmp_path / "stage"
    first = synthetic_smoke(root)
    destination = root / first["archive_sha256"]
    manifest = destination / "manifest.json"
    bad = destination / location
    if bad.exists():
        bad.unlink()
    mkfifo = getattr(os, "mkfifo", None)
    if callable(mkfifo):
        mkfifo(bad)  # Actual FIFO regression on POSIX CI; never open it.
    else:
        bad.touch()
        original_lstat = Path.lstat

        def lstat(path: Path) -> os.stat_result:
            if path == bad:
                return os.stat_result((stat.S_IFIFO | 0o600, 0, 0, 1, 0, 0, 0, 0, 0, 0))
            return original_lstat(path)

        monkeypatch.setattr(Path, "lstat", lstat)
    original_read = Path.read_bytes

    def read_bytes(path: Path) -> bytes:
        assert path != manifest, "Manifest must not be read before the full inventory is safe."
        return original_read(path)

    monkeypatch.setattr(Path, "read_bytes", read_bytes)
    with pytest.raises(IngestionError, match="special file"):
        synthetic_smoke(root)
    assert not list(root.glob(".pending-*"))


@pytest.mark.parametrize("link_kind", ["symlink", "junction"])
def test_manifest_link_rejected_without_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, link_kind: str
) -> None:
    root = tmp_path / "stage"
    first = synthetic_smoke(root)
    manifest = root / first["archive_sha256"] / "manifest.json"
    if link_kind == "symlink" and os.name != "nt":
        outside = tmp_path / "outside.txt"
        outside.write_text("SYNTHETIC_PRIVATE_SENTINEL")
        manifest.unlink()
        manifest.symlink_to(outside)
    else:
        attribute = "is_symlink" if link_kind == "symlink" else "is_junction"
        original_check = getattr(Path, attribute)

        def linked(path: Path) -> bool:
            return path == manifest or original_check(path)

        monkeypatch.setattr(Path, attribute, linked)
    original_read = Path.read_bytes

    def read_bytes(path: Path) -> bytes:
        assert path != manifest, "Do not follow or read linked manifests."
        return original_read(path)

    monkeypatch.setattr(Path, "read_bytes", read_bytes)
    with pytest.raises(IngestionError, match="Symlink/junction"):
        synthetic_smoke(root)
