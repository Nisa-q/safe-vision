"""Fail closed unless every required CI job succeeded."""

import json
import os
from collections.abc import Mapping

REQUIRED_JOBS = frozenset({"backend", "extension", "docs"})


def gate_passes(results: Mapping[str, str]) -> bool:
    """Missing, skipped, cancelled, or unknown outcomes cannot satisfy the gate."""
    return all(results.get(job) == "success" for job in REQUIRED_JOBS)


def main() -> int:
    """Read Actions needs context without evaluating its contents as shell code."""
    needs = json.loads(os.environ["NEEDS_JSON"])
    results = {job: needs[job]["result"] for job in REQUIRED_JOBS if job in needs}
    if not gate_passes(results):
        print("Required CI checks did not all succeed.")
        return 1
    print("All required CI checks succeeded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
