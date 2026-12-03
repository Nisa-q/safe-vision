"""Deterministic fake hardware/API tests, explicitly not GPU execution evidence."""

import json
import sys
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from scripts import environment_check as env


class Tensor:
    def __init__(self, values: list[float], device: str) -> None:
        self.values = values
        self.device = device

    def square(self) -> Tensor:
        return Tensor([x * x for x in self.values], self.device)

    def __add__(self, value: float) -> Tensor:
        return Tensor([x + value for x in self.values], self.device)


def fake_torch(available: bool) -> Any:
    def tensor(values: list[float], *, dtype: str, device: str) -> Tensor:
        assert dtype == "float32"
        return Tensor(values, device)

    def finite(_value: Tensor) -> Any:
        return SimpleNamespace(all=lambda: SimpleNamespace(item=lambda: True))

    def close(a: Tensor, b: Tensor, **_kwargs: Any) -> bool:
        return a.values == b.values

    return SimpleNamespace(
        __version__="2.15.0",
        version=SimpleNamespace(cuda="13.2"),
        float32="float32",
        tensor=tensor,
        cuda=SimpleNamespace(is_available=lambda: available, synchronize=lambda: None),
        isfinite=finite,
        allclose=close,
    )


def test_synthetic_torch_api_runs_cpu_and_gpu_paths() -> None:
    result = env.torch_smoke(fake_torch(True))
    assert result["cpu"] == env.smoke("PASS", "EXPECTED_RESULT", "cpu")
    assert result["gpu"] == env.smoke("PASS", "EXPECTED_RESULT", "cuda:0")
    assert result["cuda_build"] == "13.2"


def test_no_cuda_is_not_gpu_success() -> None:
    result = env.torch_smoke(fake_torch(False))
    assert result["cpu"]["status"] == "PASS"
    assert result["gpu"]["status"] == "NOT RUN"


def test_wrong_execution_device_cannot_pass() -> None:
    torch = fake_torch(True)

    def tensor(values: list[float], **_kwargs: Any) -> Tensor:
        return Tensor(values, "cpu")

    torch.tensor = tensor
    assert env.torch_smoke(torch)["gpu"]["status"] == "FAIL"


def test_failed_tensor_does_not_leak_exception() -> None:
    torch = fake_torch(True)

    def fail(*_args: Any, **_kwargs: Any) -> None:
        raise RuntimeError("synthetic-sensitive-detail")

    torch.tensor = fail
    result = env.torch_smoke(torch)
    assert result["cpu"]["status"] == "FAIL"
    assert "synthetic-sensitive-detail" not in json.dumps(result)


def test_missing_gpu_tool(monkeypatch: pytest.MonkeyPatch) -> None:
    def missing(*_args: Any, **_kwargs: Any) -> None:
        raise FileNotFoundError("synthetic-private-path")

    monkeypatch.setattr(env.subprocess, "run", missing)
    result = env.nvidia_info()
    assert result["status"] == "MISSING"
    assert result["devices"] == []
    assert "synthetic-private-path" not in json.dumps(result)


def test_gpu_xml_only_emits_allowlisted_fields(monkeypatch: pytest.MonkeyPatch) -> None:
    xml = (
        "<nvidia_smi_log><driver_version>570.1</driver_version>"
        "<cuda_version>12.8</cuda_version><host_name>private-host</host_name>"
        "<gpu><product_name>Test GPU</product_name><uuid>private-id</uuid>"
        "<fb_memory_usage><total>1024 MiB</total></fb_memory_usage></gpu></nvidia_smi_log>"
    )

    def xml_result(*_args: Any, **_kwargs: Any) -> Any:
        return SimpleNamespace(returncode=0, stdout=xml)

    monkeypatch.setattr(env.subprocess, "run", xml_result)
    result = env.nvidia_info()
    assert result["driver_cuda_max"] == "12.8"
    assert result["devices"][0]["vram_bytes"] == 1024 * 1024 * 1024
    assert "private" not in json.dumps(result)


def test_missing_optional_torch(monkeypatch: pytest.MonkeyPatch) -> None:
    def missing(_name: str) -> None:
        raise ModuleNotFoundError(name="torch")

    monkeypatch.setattr(env.importlib, "import_module", missing)
    result = env.inspect_torch()
    assert result["status"] == "MISSING"
    assert result["cpu"]["status"] == "NOT RUN"
    assert result["gpu"]["status"] == "NOT RUN"


def test_report_schema_serialization_and_privacy(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        env,
        "nvidia_info",
        lambda: {
            "status": "MISSING",
            "driver_version": None,
            "driver_cuda_max": None,
            "devices": list[dict[str, Any]](),
        },
    )
    monkeypatch.setattr(
        env,
        "inspect_torch",
        lambda: {
            "status": "MISSING",
            "version": None,
            "cuda_build": None,
            "cuda_available": False,
            "cpu": env.smoke("NOT RUN", "TORCH_NOT_INSTALLED"),
            "gpu": env.smoke("NOT RUN", "TORCH_NOT_INSTALLED"),
        },
    )
    report = env.collect_report("ci")
    assert json.loads(json.dumps(report)) == report
    assert report["stdlib_cpu_smoke"]["status"] == "PASS"
    assert not report["compatibility"]["training_stack_approved"]
    for forbidden in ["hostname", "username", "environ", "private_path", "drive_id"]:
        assert forbidden not in report
    broken = deepcopy(report)
    broken["schema_version"] = 2
    with pytest.raises(ValueError):
        env.validate_report(broken)
    broken = deepcopy(report)
    broken["os"]["hostname"] = "synthetic-private-host"
    with pytest.raises(ValueError):
        env.validate_report(broken)

    broken = deepcopy(report)
    broken["ram"]["total_bytes"] = -1
    with pytest.raises(ValueError):
        env.validate_report(broken)
    broken = deepcopy(report)
    broken["disk"]["temporary_free_bytes"] = float("nan")
    with pytest.raises(ValueError):
        env.validate_report(broken)


def test_require_gpu_returns_nonzero_when_not_executed(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    report = env.collect_report("ci")
    report["torch"]["gpu"] = env.smoke("NOT RUN", "CUDA_UNAVAILABLE")

    def fixed_report(_environment: str) -> dict[str, Any]:
        return report

    monkeypatch.setattr(env, "collect_report", fixed_report)
    monkeypatch.setattr(
        sys, "argv", ["environment_check", "--json", str(tmp_path / "report.json"), "--require-gpu"]
    )
    assert env.main() == 2
