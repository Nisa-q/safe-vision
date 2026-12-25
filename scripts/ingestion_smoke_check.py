"""CPU-only synthetic ingestion evidence with a strict, path-free report."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any, cast

if __package__:
    from .ingestion import synthetic_smoke
else:
    from ingestion import synthetic_smoke

ROOT = Path(__file__).resolve().parents[1]
SHARED_SCRIPTS = (
    "scripts/ingestion.py",
    "scripts/ingest_dataset.py",
    "scripts/check_data_git.py",
    "scripts/check_dataset_registry.py",
    "scripts/dataset_rights.py",
    "scripts/registry_validation.py",
    "scripts/ingestion_smoke_check.py",
)


def validate_report(report: dict[str, Any]) -> None:
    def require(ok: bool) -> None:
        if not ok:
            raise ValueError("Invalid synthetic report; content omitted.")

    require(
        set(report)
        == {
            "schema_version",
            "work_package",
            "execution_environment",
            "python",
            "repository",
            "source_files_sha256",
            "checks",
            "synthetic_artifact",
            "real_data_accessed",
            "drive_accessed",
            "training_ready",
        }
    )
    require(type(report["schema_version"]) is int and report["schema_version"] == 1)
    require(report["work_package"] == "M1-WP02")
    require(report["execution_environment"] in {"local", "ci", "colab"})
    require(
        isinstance(report["python"], str) and bool(re.fullmatch(r"3\.\d+\.\d+", report["python"]))
    )
    require(
        all(report[k] is False for k in ("real_data_accessed", "drive_accessed", "training_ready"))
    )
    repo = report["repository"]
    require(set(repo) == {"commit", "tracked_changes"})
    require(repo["commit"] is None or bool(re.fullmatch(r"[0-9a-f]{40}", repo["commit"])))
    require(repo["tracked_changes"] is None or type(repo["tracked_changes"]) is bool)
    hashes = report["source_files_sha256"]
    require(isinstance(hashes, dict))
    hashes = cast(dict[str, Any], hashes)
    require(set(hashes) <= set(SHARED_SCRIPTS))
    require(
        all(isinstance(v, str) and bool(re.fullmatch(r"[0-9a-f]{64}", v)) for v in hashes.values())
    )
    checks = report["checks"]
    require(set(checks) == {"source", "syntax", "synthetic_repeat"})
    require(all(v in {"PASS", "FAIL", "NOT_RUN"} for v in checks.values()))
    artifact = report["synthetic_artifact"]
    require(set(artifact) == {"file_count", "archive_sha256", "manifest_sha256"})
    require(
        artifact["file_count"] is None
        or type(artifact["file_count"]) is int
        and artifact["file_count"] >= 0
    )
    for key in ("archive_sha256", "manifest_sha256"):
        require(
            artifact[key] is None
            or isinstance(artifact[key], str)
            and bool(re.fullmatch(r"[0-9a-f]{64}", artifact[key]))
        )
    if checks["source"] == "PASS":
        require(repo["commit"] is not None and type(repo["tracked_changes"]) is bool)
    if checks["syntax"] == "PASS":
        require(set(hashes) == set(SHARED_SCRIPTS))
    if checks["synthetic_repeat"] == "PASS":
        require(all(v == "PASS" for v in checks.values()))
        require(
            artifact["file_count"] == 2
            and all(artifact[k] is not None for k in ("archive_sha256", "manifest_sha256"))
        )
    json.dumps(report, allow_nan=False)


def collect_report(environment: str) -> dict[str, Any]:
    report: dict[str, Any] = {
        "schema_version": 1,
        "work_package": "M1-WP02",
        "execution_environment": environment,
        "python": ".".join(str(v) for v in sys.version_info[:3]),
        "repository": {"commit": None, "tracked_changes": None},
        "source_files_sha256": {},
        "checks": {"source": "NOT_RUN", "syntax": "NOT_RUN", "synthetic_repeat": "NOT_RUN"},
        "synthetic_artifact": {"file_count": None, "archive_sha256": None, "manifest_sha256": None},
        "real_data_accessed": False,
        "drive_accessed": False,
        "training_ready": False,
    }
    stage = "source"
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, stderr=subprocess.PIPE, text=True, timeout=10
        ).strip()
        dirty = subprocess.run(
            ["git", "diff", "--quiet", "HEAD", "--"],
            cwd=ROOT,
            capture_output=True,
            check=False,
            timeout=10,
        )
        if not re.fullmatch(r"[0-9a-f]{40}", commit) or dirty.returncode not in {0, 1}:
            raise ValueError("Source unavailable.")
        report["repository"] = {"commit": commit, "tracked_changes": dirty.returncode == 1}
        report["checks"][stage] = "PASS"
        stage = "syntax"
        for name in SHARED_SCRIPTS:
            content = (ROOT / name).read_bytes()
            source = content.decode("utf-8")
            ast.parse(source, feature_version=(3, 13))
            compile(source, name, "exec")
            report["source_files_sha256"][name] = hashlib.sha256(content).hexdigest()
        report["checks"][stage] = "PASS"
        stage = "synthetic_repeat"
        with tempfile.TemporaryDirectory(prefix="safevision-ingestion-smoke-") as scratch:
            output = Path(scratch) / "stage"
            first = synthetic_smoke(output)
            manifest = output / first["archive_sha256"] / "manifest.json"
            before = manifest.read_bytes()
            second = synthetic_smoke(output)
            if first != second or before != manifest.read_bytes() or not first["synthetic"]:
                raise ValueError("Synthetic repeat failed.")
            report["synthetic_artifact"] = {
                "file_count": len(first["files"]),
                "archive_sha256": first["archive_sha256"],
                "manifest_sha256": hashlib.sha256(before).hexdigest(),
            }
        report["checks"][stage] = "PASS"
    except (
        OSError,
        ValueError,
        RuntimeError,
        EOFError,
        SyntaxError,
        subprocess.SubprocessError,
        zipfile.BadZipFile,
    ):
        report["checks"][stage] = "FAIL"
    validate_report(report)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--environment", choices=("local", "ci", "colab"), default="local")
    parser.add_argument("--json", type=Path, required=True, dest="output")
    parser.add_argument("--require-python-313", action="store_true")
    args = parser.parse_args()
    if args.require_python_313 and sys.version_info[:2] != (3, 13):
        print("Python 3.13 required; no compatibility evidence produced.")
        return 2
    try:
        report = collect_report(args.environment)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8"
        )
        passed = all(value == "PASS" for value in report["checks"].values())
        print(f"Offline ingestion smoke {'PASS' if passed else 'FAIL'} | Python {report['python']}")
        return 0 if passed else 1
    except (OSError, ValueError, TypeError, KeyError):
        print("Synthetic smoke/report failed; private diagnostics omitted.")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
