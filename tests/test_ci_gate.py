"""Required CI outcomes must be evaluated without a fail-open path."""

import pytest

from scripts.ci_gate import REQUIRED_JOBS, gate_passes


def test_success() -> None:
    assert gate_passes(dict.fromkeys(REQUIRED_JOBS, "success"))


@pytest.mark.parametrize("job", sorted(REQUIRED_JOBS))
@pytest.mark.parametrize("result", ["failure", "cancelled", "skipped", "pending", "unknown"])
def test_unsuccessful_required_job(job: str, result: str) -> None:
    results = dict.fromkeys(REQUIRED_JOBS, "success")
    results[job] = result
    assert not gate_passes(results)


def test_missing_job() -> None:
    assert not gate_passes({"backend": "success", "extension": "success"})
