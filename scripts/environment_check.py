"""Sanitized, standard-library environment preflight; optional tiny PyTorch smoke only."""

from __future__ import annotations

import argparse
import contextlib
import ctypes
import hashlib
import importlib
import importlib.metadata
import io
import json
import math
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PACKAGES = ("torch", "torchvision", "numpy", "opencv-python", "onnx", "onnxruntime", "openvino")
STATUSES = {"PASS", "FAIL", "NOT RUN"}


def safe_version(value: str | None) -> str | None:
    """Accept numeric/public build versions, never arbitrary package-local identifiers."""
    if value and re.fullmatch(
        r"\d+(?:\.\d+){1,3}(?:(?:a|b|rc)\d+)?(?:\+(?:cpu|cu\d+|rocm[\d.]+))?", value
    ):
        return value
    return None


def package_versions() -> dict[str, str | None]:
    versions: dict[str, str | None] = {}
    for name in PACKAGES:
        try:
            versions[name] = safe_version(importlib.metadata.version(name))
        except importlib.metadata.PackageNotFoundError:
            versions[name] = None
    return versions


def memory_bytes() -> dict[str, int | None]:
    """Read capacity/availability only, with no machine or user identifiers."""
    try:
        if sys.platform == "win32":

            class MemoryStatus(ctypes.Structure):
                _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
                    (name, ctypes.c_ulonglong)
                    for name in (
                        "total",
                        "available",
                        "page_total",
                        "page_available",
                        "virtual_total",
                        "virtual_available",
                        "extended",
                    )
                ]

            state = MemoryStatus()
            state.length = ctypes.sizeof(state)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(state)):
                return {"total_bytes": int(state.total), "available_bytes": int(state.available)}
        elif Path("/proc/meminfo").is_file():
            fields = dict(
                re.findall(
                    r"^(MemTotal|MemAvailable):\s+(\d+) kB", Path("/proc/meminfo").read_text(), re.M
                )
            )
            return {
                "total_bytes": int(fields["MemTotal"]) * 1024,
                "available_bytes": int(fields["MemAvailable"]) * 1024,
            }
    except (OSError, ValueError, KeyError, AttributeError):
        pass
    return {"total_bytes": None, "available_bytes": None}


def nvidia_info() -> dict[str, Any]:
    """Allowlist XML fields; discard process lists, UUIDs, serials and raw stderr."""
    empty: dict[str, Any] = {
        "status": "UNAVAILABLE",
        "driver_version": None,
        "driver_cuda_max": None,
        "devices": [],
    }
    try:
        result = subprocess.run(
            ["nvidia-smi", "-q", "-x"], capture_output=True, text=True, timeout=5, check=False
        )
        if result.returncode:
            return empty
        root = ET.fromstring(result.stdout)
        devices: list[dict[str, Any]] = []
        for gpu in root.findall("gpu"):
            name = gpu.findtext("product_name", "")
            memory = gpu.findtext("fb_memory_usage/total", "")
            match = re.fullmatch(r"(\d+) MiB", memory.strip())
            devices.append(
                {
                    "name": name
                    if re.fullmatch(r"[A-Za-z0-9 ()+._-]{1,100}", name)
                    else "REDACTED",
                    "vram_bytes": int(match[1]) * 1024 * 1024 if match else None,
                }
            )
        return {
            "status": "AVAILABLE" if devices else "UNAVAILABLE",
            "driver_version": safe_version(root.findtext("driver_version")),
            "driver_cuda_max": safe_version(root.findtext("cuda_version")),
            "devices": devices,
        }
    except FileNotFoundError:
        return {**empty, "status": "MISSING"}
    except (OSError, subprocess.TimeoutExpired, ET.ParseError):
        return empty


def smoke(status: str, code: str, device: str | None = None) -> dict[str, Any]:
    return {"status": status, "code": code, "device": device}


def torch_smoke(torch: Any) -> dict[str, Any]:
    """Execute tiny fixed tensors, checking both values and their actual device."""
    result: dict[str, Any] = {
        "status": "AVAILABLE",
        "version": safe_version(str(torch.__version__)),
        "cuda_build": safe_version(torch.version.cuda),
        "cuda_available": False,
        "cpu": smoke("NOT RUN", "NOT_EXECUTED"),
        "gpu": smoke("NOT RUN", "CUDA_UNAVAILABLE"),
    }
    for device in ("cpu", "cuda:0"):
        key = "cpu" if device == "cpu" else "gpu"
        try:
            if device != "cpu":
                result["cuda_available"] = bool(torch.cuda.is_available())
                if not result["cuda_available"]:
                    continue
            value = torch.tensor([1.0, 2.0, 3.0, 4.0], dtype=torch.float32, device=device)
            output = value.square() + 1.0
            if device != "cpu":
                torch.cuda.synchronize()
            expected = torch.tensor([2.0, 5.0, 10.0, 17.0], dtype=torch.float32, device=device)
            valid = (
                bool(torch.isfinite(output).all().item())
                and bool(torch.allclose(output, expected, rtol=1e-5, atol=1e-6))
                and str(output.device) == device
            )
            result[key] = smoke(
                "PASS" if valid else "FAIL",
                "EXPECTED_RESULT" if valid else "RESULT_MISMATCH",
                device,
            )
        except Exception:
            # Optional framework failures become safe codes, never exception text/tracebacks.
            result[key] = smoke("FAIL", "EXECUTION_FAILED", device)
    return result


def inspect_torch() -> dict[str, Any]:
    missing = {
        "status": "MISSING",
        "version": None,
        "cuda_build": None,
        "cuda_available": False,
        "cpu": smoke("NOT RUN", "TORCH_NOT_INSTALLED"),
        "gpu": smoke("NOT RUN", "TORCH_NOT_INSTALLED"),
    }
    try:
        # Suppress optional import diagnostics; the report has fixed safe status codes.
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            torch = importlib.import_module("torch")
            return torch_smoke(torch)
    except ModuleNotFoundError as error:
        return (
            missing
            if error.name == "torch"
            else {
                **missing,
                "status": "IMPORT_FAILED",
                "cpu": smoke("NOT RUN", "IMPORT_FAILED"),
                "gpu": smoke("NOT RUN", "IMPORT_FAILED"),
            }
        )
    except Exception:
        return {
            **missing,
            "status": "IMPORT_FAILED",
            "cpu": smoke("NOT RUN", "IMPORT_FAILED"),
            "gpu": smoke("NOT RUN", "IMPORT_FAILED"),
        }


def git_identity() -> dict[str, Any]:
    try:
        sha = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        dirty = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=no"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        value = sha.stdout.strip()
        return {
            "commit": value
            if sha.returncode == 0 and re.fullmatch(r"[0-9a-f]{40}", value)
            else None,
            "tracked_changes": bool(dirty.stdout) if dirty.returncode == 0 else None,
        }
    except (OSError, subprocess.TimeoutExpired):
        return {"commit": None, "tracked_changes": None}


def collect_report(environment: str = "local") -> dict[str, Any]:
    profile = json.loads((ROOT / "configs/training/preflight.json").read_text(encoding="utf-8-sig"))
    cpu_output = [float(x) ** 2 + 1 for x in (1, 2, 3, 4)]
    cpu_pass = all(math.isfinite(x) for x in cpu_output) and cpu_output == [2.0, 5.0, 10.0, 17.0]
    report: dict[str, Any] = {
        "schema_version": 1,
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "execution_environment": environment,
        "python": platform.python_version(),
        "os": {
            "system": platform.system()
            if platform.system() in {"Windows", "Linux", "Darwin"}
            else "OTHER",
            "architecture": platform.machine()
            if platform.machine() in {"AMD64", "x86_64", "aarch64", "arm64"}
            else "OTHER",
        },
        "cpu": {"logical_count": os.cpu_count()},
        "ram": memory_bytes(),
        "disk": {"temporary_free_bytes": shutil.disk_usage(tempfile.gettempdir()).free},
        "packages": package_versions(),
        "nvidia": nvidia_info(),
        "torch": inspect_torch(),
        "stdlib_cpu_smoke": smoke(
            "PASS" if cpu_pass else "FAIL",
            "EXPECTED_RESULT" if cpu_pass else "RESULT_MISMATCH",
            "cpu",
        ),
        "repository": git_identity(),
        "compatibility": {
            "profile_schema_version": profile["schema_version"],
            "profile_sha256": hashlib.sha256(
                json.dumps(profile, sort_keys=True).encode()
            ).hexdigest(),
            "inspection_python_supported": sys.version_info >= tuple(profile["minimum_python"]),
            "recommended_training_python_match": platform.python_version().startswith(
                profile["recommended_training_python"] + "."
            ),
            "training_stack_approved": False,
        },
    }
    validate_report(report)
    return report


def validate_report(report: dict[str, Any]) -> None:
    """Small explicit schema: essential fields/types plus strict JSON serialization."""
    required = {
        "schema_version",
        "timestamp_utc",
        "execution_environment",
        "python",
        "os",
        "cpu",
        "ram",
        "disk",
        "packages",
        "nvidia",
        "torch",
        "stdlib_cpu_smoke",
        "repository",
        "compatibility",
    }
    if (
        set(report) != required
        or report["schema_version"] != 1
        or report["execution_environment"] not in {"local", "colab", "ci"}
    ):
        raise ValueError("Invalid preflight schema or execution environment.")
    if safe_version(report["python"]) is None:
        raise ValueError("Invalid Python version.")
    for section, fields in {
        "cpu": ("logical_count",),
        "ram": ("total_bytes", "available_bytes"),
        "disk": ("temporary_free_bytes",),
    }.items():
        if set(report[section]) != set(fields):
            raise ValueError("Invalid resource fields.")
        for field in fields:
            value = report[section][field]
            if value is not None and (type(value) is not int or value < 0):
                raise ValueError("Invalid resource count.")
    for item in (report["stdlib_cpu_smoke"], report["torch"]["cpu"], report["torch"]["gpu"]):
        if item["status"] not in STATUSES or set(item) != {"status", "code", "device"}:
            raise ValueError("Invalid smoke status fields.")
    if set(report["packages"]) != set(PACKAGES):
        raise ValueError("Invalid package allowlist.")
    nested_fields = {
        "os": {"system", "architecture"},
        "repository": {"commit", "tracked_changes"},
        "nvidia": {"status", "driver_version", "driver_cuda_max", "devices"},
        "torch": {"status", "version", "cuda_build", "cuda_available", "cpu", "gpu"},
        "compatibility": {
            "profile_schema_version",
            "profile_sha256",
            "inspection_python_supported",
            "recommended_training_python_match",
            "training_stack_approved",
        },
    }
    for section, fields in nested_fields.items():
        if set(report[section]) != fields:
            raise ValueError("Invalid nested report fields.")
    if type(report["torch"]["cuda_available"]) is not bool:
        raise ValueError("Invalid CUDA availability type.")
    if report["compatibility"]["training_stack_approved"] is not False:
        raise ValueError("Inspection cannot approve a training stack.")
    for version in report["packages"].values():
        if version is not None and safe_version(version) is None:
            raise ValueError("Invalid package version.")
    if report["repository"]["commit"] is not None and not re.fullmatch(
        r"[0-9a-f]{40}", report["repository"]["commit"]
    ):
        raise ValueError("Invalid repository revision.")
    json.dumps(report, allow_nan=False)


def summary(report: dict[str, Any]) -> str:
    return "\n".join(
        [
            f"Preflight schema 1 | {report['execution_environment']} | Python {report['python']}",
            f"CPU synthetic: {report['stdlib_cpu_smoke']['status']}",
            f"PyTorch CPU: {report['torch']['cpu']['status']} ({report['torch']['cpu']['code']})",
            f"PyTorch GPU: {report['torch']['gpu']['status']} ({report['torch']['gpu']['code']})",
            "Environment observation only; training stack is not approved.",
        ]
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--environment", choices=("local", "colab", "ci"), default="local")
    parser.add_argument("--json", type=Path, required=True, dest="output")
    parser.add_argument("--require-gpu", action="store_true")
    args = parser.parse_args()
    try:
        report = collect_report(args.environment)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8"
        )
        print(summary(report))
        if (
            report["stdlib_cpu_smoke"]["status"] != "PASS"
            or report["torch"]["cpu"]["status"] == "FAIL"
            or report["torch"]["gpu"]["status"] == "FAIL"
        ):
            return 1
        return 2 if args.require_gpu and report["torch"]["gpu"]["status"] != "PASS" else 0
    except (OSError, ValueError, KeyError, TypeError):
        print(
            "Preflight failed: report/config unavailable or invalid; private diagnostics omitted."
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
