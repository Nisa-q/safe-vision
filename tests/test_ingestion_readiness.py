"""Portable script grammar, sanitized evidence, and safe failure regressions."""

import ast
import copy
import json
import sys
from pathlib import Path
from typing import Any

import pytest

from scripts import ingestion_smoke_check as check


def test_entire_offline_import_graph_uses_python_313_grammar() -> None:
    for name in check.SHARED_SCRIPTS:
        ast.parse((check.ROOT / name).read_text(encoding="utf-8"), feature_version=(3, 13))


def test_safe_report_actual_synthetic_repeat() -> None:
    report = check.collect_report("local")
    check.validate_report(report)
    assert set(report["checks"].values()) == {"PASS"}
    assert report["synthetic_artifact"]["file_count"] == 2
    assert report["python"] == ".".join(str(v) for v in sys.version_info[:3])
    assert not any(report[k] for k in ("real_data_accessed", "drive_accessed", "training_ready"))


@pytest.mark.parametrize(
    "section", ["root", "repository", "source_files_sha256", "checks", "synthetic_artifact"]
)
def test_extra_private_report_fields_rejected(section: str) -> None:
    report = check.collect_report("local")
    target = report if section == "root" else report[section]
    target["SYNTHETIC_PRIVATE_SENTINEL"] = "forbidden"
    with pytest.raises(ValueError, match="content omitted"):
        check.validate_report(report)


def test_readiness_failure_omits_exception_and_paths(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def fail(output: Path) -> dict[str, Any]:
        raise OSError("SYNTHETIC_PRIVATE_SENTINEL")

    monkeypatch.setattr(check, "synthetic_smoke", fail)
    report = check.collect_report("ci")
    assert report["checks"]["synthetic_repeat"] == "FAIL"
    assert "SYNTHETIC_PRIVATE_SENTINEL" not in json.dumps(report) + capsys.readouterr().out


def test_cli_strict_python_and_safe_json(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    output = tmp_path / "report.json"
    monkeypatch.setattr("sys.argv", ["smoke", "--json", str(output)])
    assert check.main() == 0
    report = json.loads(output.read_text())
    check.validate_report(report)
    monkeypatch.setattr("sys.argv", ["smoke", "--json", str(output), "--require-python-313"])
    assert check.main() == (0 if sys.version_info[:2] == (3, 13) else 2)
    invalid = copy.deepcopy(report)
    invalid["training_ready"] = True
    with pytest.raises(ValueError):
        check.validate_report(invalid)
