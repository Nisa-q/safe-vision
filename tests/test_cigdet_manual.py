"""Manual transport regressions use only own tiny ZIPs, never actual CigDet media."""

import ast
import json
import os
import subprocess
import zipfile
from pathlib import Path
from typing import Any, NamedTuple

import pytest

from scripts import cigdet_manual as manual
from scripts.canonical_data import digest
from scripts.check_dataset_registry import DEFAULT, load_registry
from scripts.cigdet_pilot import PILOT_LIMITS
from scripts.cigdet_session import ERROR_HELP, InspectionSession, InspectionStop, stop_category
from scripts.ingestion import IngestionError, extract_zip


def own_zip(path: Path) -> bytes:
    with zipfile.ZipFile(path, "w") as writer:
        writer.writestr("own-shape.txt", b"neutral own fixture")
    return path.read_bytes()


def test_actual_owner_route_and_old_grant_cannot_enable_manual_io(tmp_path: Path) -> None:
    current = load_registry(DEFAULT)
    assert manual.manual_authority(current, current, execution_authorized=True)
    old: Any = json.loads(
        subprocess.check_output(
            [
                "git",
                "show",
                "51ff15b873d4c5833f2eb867c81f4db09011913e:datasets/registry/candidates.json",
            ]
        )
    )
    with pytest.raises(IngestionError, match="authority"):
        manual.manual_archive_intake(old, old, tmp_path, tmp_path)
    with pytest.raises(InspectionStop, match="SCOPE_REVIEW"):
        manual.manual_archive_intake(old, old, tmp_path, tmp_path, execution_authorized=True)


def test_execution_authority_and_remote_boundary_still_required(tmp_path: Path) -> None:
    current = load_registry(DEFAULT)
    with pytest.raises(IngestionError):
        manual.manual_archive_intake(current, current, tmp_path, tmp_path)
    with pytest.raises(IngestionError, match="Colab"):
        manual.manual_archive_intake(
            current, current, tmp_path, tmp_path, execution_authorized=True
        )


def test_copy_is_bounded_immutable_repeatable_and_not_publisher_verified(tmp_path: Path) -> None:
    source = tmp_path / "CigDet_dataset.zip"
    body = own_zip(source)
    scratch = tmp_path / "scratch"
    first, sha, count = manual.copy_manual_zip(source, scratch)
    second, sha2, count2 = manual.copy_manual_zip(source, scratch)
    assert first != second
    assert source.read_bytes() == first.read_bytes() == second.read_bytes() == body
    assert sha == sha2 == digest(body) and count == count2 == len(body)


@pytest.mark.parametrize("body", [b"", b"<html>403 forbidden</html>", b"PK\x03\x04truncated"])
def test_empty_html_and_truncated_archive_stop(tmp_path: Path, body: bytes) -> None:
    source = tmp_path / "CigDet_dataset.zip"
    source.write_bytes(body)
    with pytest.raises(InspectionStop):
        manual.copy_manual_zip(source, tmp_path / "scratch")
    assert source.read_bytes() == body


def test_oversize_rejected_before_open(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    source = tmp_path / "CigDet_dataset.zip"
    with source.open("wb") as writer:
        writer.truncate(PILOT_LIMITS.archive_bytes + 1)

    def forbidden(*_a: Any, **_k: Any) -> Any:
        pytest.fail("must not open")

    monkeypatch.setattr(manual.os, "open", forbidden)
    with pytest.raises(InspectionStop, match="SIZE_LIMIT"):
        manual.copy_manual_zip(source, tmp_path / "scratch")


def test_directory_rejected_before_open(tmp_path: Path) -> None:
    with pytest.raises(InspectionStop, match="INPUT_TYPE"):
        manual.copy_manual_zip(tmp_path, tmp_path / "scratch")


@pytest.mark.skipif(
    os.name == "nt", reason="POSIX FIFO/symlink; Windows link guards tested separately"
)
@pytest.mark.parametrize("kind", ["fifo", "symlink"])
def test_special_input_rejected_without_blocking(tmp_path: Path, kind: str) -> None:
    source = tmp_path / "CigDet_dataset.zip"
    if kind == "fifo":
        fifo_name = "mkfifo"
        create_fifo: Any = getattr(os, fifo_name)
        create_fifo(source)
    else:
        source.symlink_to(tmp_path / "missing")
    with pytest.raises((InspectionStop, IngestionError)):
        manual.copy_manual_zip(source, tmp_path / "scratch")


def test_source_replaced_during_open_stops(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    source = tmp_path / "CigDet_dataset.zip"
    own_zip(source)
    real_open = os.open

    def changed(path: Any, flags: int, *args: Any, **kwargs: Any) -> int:
        if Path(path) == source:
            source.write_bytes(b"changed")
        return real_open(path, flags, *args, **kwargs)

    monkeypatch.setattr(manual.os, "open", changed)
    with pytest.raises(InspectionStop, match="SOURCE_CHANGED"):
        manual.copy_manual_zip(source, tmp_path / "scratch")


def test_manual_receipt_and_notebook_fixed_path_without_network(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Simulate ONLY orchestration boundaries; production remains strict Colab/mount-only.
    current = load_registry(DEFAULT)
    observed: list[Path] = []

    def fake_copy(source: Path, scratch: Path) -> tuple[Path, str, int]:
        observed.append(source)
        return scratch / "own.zip", "a" * 64, 123

    def boundary_noop(_: Any) -> None:
        pass

    def mounted(_: Any) -> bool:
        return True

    monkeypatch.setattr(manual, "remote_scratch", boundary_noop)
    monkeypatch.setattr(manual, "no_links", boundary_noop)
    monkeypatch.setattr(manual.os.path, "ismount", mounted)
    monkeypatch.setattr(manual, "copy_manual_zip", fake_copy)
    root = Path("/content") / "drive" / "MyDrive" / "SafeVision"
    _, receipt = manual.manual_archive_intake(
        current, current, root, tmp_path, execution_authorized=True
    )
    assert observed == [root / "incoming" / "CigDet_dataset.zip"]
    assert receipt["archive_bytes"] == 123 and not receipt["publisher_sha256_available"]
    assert receipt["integrity_claim"] == "locally_recorded_sha256_not_independent_authenticity"
    assert receipt["manual_transfer"]["publisher_exact_bytes"] is None
    assert receipt["training_ready"] is False
    assert str(tmp_path) not in json.dumps(receipt)
    with pytest.raises(InspectionStop, match="ACCESS_DENIED"):
        manual.manual_archive_intake(
            current, current, root / "other", tmp_path, execution_authorized=True
        )
    # Execute notebook acquisition function with owned boundary fake to catch wiring errors.
    nb = json.loads(Path("ml/notebooks/02_cigdet_inspection_pilot.ipynb").read_bytes())
    cell = next(c for c in nb["cells"] if c["id"] == "download")
    tree = ast.parse("".join(cell["source"]))
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef))
    ns: dict[str, Any] = {
        "values": {"preflight": {"registry": current}, "drive": root},
        "base_registry": current,
        "workspace": tmp_path,
        "ACQUISITION_METHOD": "manual_incoming",
        "manual_archive_intake": manual.manual_archive_intake,
    }
    exec(compile(ast.Module(body=[fn], type_ignores=[]), "<own-manual-wiring>", "exec"), ns)
    assert ns["fetch_official"]()["receipt"] == receipt


@pytest.mark.parametrize("member", ["../escape.txt", "/absolute.txt"])
def test_manual_copy_does_not_skip_safe_extraction(tmp_path: Path, member: str) -> None:
    source = tmp_path / "own.zip"
    with zipfile.ZipFile(source, "w") as writer:
        writer.writestr(member, b"own fixture")
    archive, sha, _ = manual.copy_manual_zip(source, tmp_path / "scratch")
    with pytest.raises(IngestionError):
        extract_zip(archive, sha, tmp_path / "stage", {}, synthetic=True, limits=PILOT_LIMITS)


def test_crc_corruption_is_rejected_by_existing_bounded_stage(tmp_path: Path) -> None:
    source = tmp_path / "own.zip"
    body = own_zip(source).replace(b"neutral own fixture", b"damaged own fixture")
    source.write_bytes(body)
    archive, sha, _ = manual.copy_manual_zip(source, tmp_path / "scratch")
    with pytest.raises(zipfile.BadZipFile):
        extract_zip(archive, sha, tmp_path / "stage", {}, synthetic=True, limits=PILOT_LIMITS)


def test_error_categories_never_expose_exception_text_and_clear_stale_state() -> None:
    session = InspectionSession()
    secret = "private-person-path-or-token"
    for error, expected in [
        (FileNotFoundError(secret), "INPUT_MISSING"),
        (FileExistsError(secret), "OUTPUT_EXISTS"),
        (PermissionError(secret), "ACCESS_DENIED"),
        (ValueError(secret), "STEP_FAILED"),
        (InspectionStop(secret), "STEP_FAILED"),
    ]:
        assert stop_category(error) == expected
        assert secret not in ERROR_HELP[expected]

    def failed() -> None:
        raise FileNotFoundError(secret)

    assert not session.run("environment", failed)
    assert session.errors["environment"] == "INPUT_MISSING"
    assert not session.run("drive", lambda: None)
    assert session.errors["drive"] == "PREREQUISITE_NOT_READY"
    assert session.run("environment", lambda: "own")
    assert not session.errors and not session.state["drive"]


def test_new_decision_cannot_revoke_or_rewrite_history_silently(tmp_path: Path) -> None:
    import copy

    current = load_registry(DEFAULT)
    changed = copy.deepcopy(current)
    record = next(r for r in changed["records"] if r["id"] == "cigdet-v1")
    record["rights"]["decisions"][-1]["status"] = "revoked"
    with pytest.raises((ValueError, IngestionError)):
        manual.manual_archive_intake(
            current, changed, tmp_path, tmp_path, execution_authorized=True
        )


def test_low_disk_space_stops_before_copy(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    source = tmp_path / "own.zip"
    body = own_zip(source)

    class Usage(NamedTuple):
        total: int
        used: int
        free: int

    def full(_: Any) -> Usage:
        return Usage(1, 1, 0)

    monkeypatch.setattr(manual.shutil, "disk_usage", full)
    with pytest.raises(InspectionStop, match="FILESYSTEM_IO"):
        manual.copy_manual_zip(source, tmp_path / "scratch")
    assert source.read_bytes() == body


def test_widget_bootstrap_is_conditional_pinned_and_requires_restart() -> None:
    nb = json.loads(Path("ml/notebooks/02_cigdet_inspection_pilot.ipynb").read_bytes())
    source = "".join(next(c for c in nb["cells"] if c["id"] == "environment")["source"])
    assert 'if not widgets_version.startswith("8."):' in source
    assert '"ipywidgets==8.1.9"' in source and "RESTART_REQUIRED" in source
    assert "capture_output=True" in source and '"--only-binary=:all:"' in source
    assert source.index("RESTART_REQUIRED") < source.index("workspace =")
