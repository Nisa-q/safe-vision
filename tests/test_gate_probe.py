"""Temporary deliberate failure to verify the remote required CI gate."""


def test_deliberate_gate_failure() -> None:
    assert False, "Intentional M0 gate validation; removed before delivery."
