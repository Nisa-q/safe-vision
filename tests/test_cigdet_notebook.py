"""Source-only notebook contracts; never runs Colab, OAuth or a dataset request."""

import ast
import json
import re
import subprocess
from pathlib import Path
from typing import Any

from scripts.check_notebooks import notebook_errors

ROOT = Path(__file__).parents[1]


def notebook() -> dict[str, Any]:
    return json.loads((ROOT / "ml/notebooks/02_cigdet_inspection_pilot.ipynb").read_bytes())


def test_private_pilot_source_and_twelve_stages() -> None:
    nb = notebook()
    assert notebook_errors(nb) == []
    headings = [c for c in nb["cells"] if re.match(r"## \d+\.", "".join(c["source"]))]
    assert len(headings) == 12
    code = "\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code")
    ast.parse(code, feature_version=(3, 13))
    assert "force_remount=False" in code and '"--detach"' in code
    assert '"reviewed-registry.json"' in code and "execution_authorized=True" in code
    assert "OFFICIAL_FILE_RECORD = None" in code and "operator_copied_official_file_record" in code
    assert "source_page" in code and "training_ready" in code
    assert "save" not in code.lower() or "write_private" in code
    assert not any(
        token in code for token in ("torch", "SAM", "--require-gpu", "force_remount=True")
    )


def test_pinned_notebook_source_blobs_exist_and_match_current_tools() -> None:
    nb = notebook()
    code = "\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code")
    match = re.search(r'SOURCE_COMMIT = "([0-9a-f]{40})"', code)
    assert match
    for name in ("cigdet_pilot.py", "cigdet_audit.py", "cigdet_review.py"):
        pinned = subprocess.check_output(["git", "show", match[1] + ":scripts/" + name], cwd=ROOT)
        assert pinned == (ROOT / "scripts" / name).read_text(encoding="utf-8").encode()


def test_notebook_failed_gate_skips_later_calls_and_can_be_rerun() -> None:
    cell = next(c for c in notebook()["cells"] if c["id"] == "verified-imports")
    tree = ast.parse("".join(cell["source"]))
    function = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "run_step")
    ns: dict[str, Any] = {"state": {"environment": True}, "values": {}}
    exec(compile(ast.Module(body=[function], type_ignores=[]), "<safe-step-contract>", "exec"), ns)

    def denied() -> None:
        raise ValueError("private path must not be printed")

    ns["run_step"]("preflight", ["environment"], denied)
    called: list[bool] = []
    ns["run_step"]("download", ["preflight"], lambda: called.append(True))
    assert called == [] and ns["state"]["download"] is False
    ns["run_step"]("preflight", ["environment"], lambda: "valid fixture state")
    assert ns["state"]["preflight"] is True


def test_new_notebook_is_explicitly_allowed_in_git() -> None:
    result = subprocess.run(
        ["git", "check-ignore", "ml/notebooks/02_cigdet_inspection_pilot.ipynb"],
        cwd=ROOT,
        capture_output=True,
    )
    assert result.returncode == 1


def test_existing_private_raw_is_verified_without_overwrite(tmp_path: Path) -> None:
    import pytest

    from scripts.canonical_data import digest
    from scripts.cigdet_audit import no_links
    from scripts.cigdet_pilot import PILOT_LIMITS
    from scripts.ingestion import sha256_file

    cell = next(c for c in notebook()["cells"] if c["id"] == "extract")
    function = next(
        n
        for n in ast.parse("".join(cell["source"])).body
        if isinstance(n, ast.FunctionDef) and n.name == "existing_raw"
    )
    ns: dict[str, Any] = {
        "no_links": no_links,
        "sha256_file": sha256_file,
        "PILOT_LIMITS": PILOT_LIMITS,
    }
    exec(
        compile(ast.Module(body=[function], type_ignores=[]), "<own-raw-reuse-contract>", "exec"),
        ns,
    )
    body = b"own fixture only"
    receipt = {"archive_bytes": len(body), "archive_sha256": digest(body)}
    path = tmp_path / "own.zip"
    assert ns["existing_raw"](path, receipt) is None
    path.write_bytes(body)
    assert ns["existing_raw"](path, receipt) == path and path.read_bytes() == body
    changed = b"x" * len(body)
    path.write_bytes(changed)
    with pytest.raises(RuntimeError):
        ns["existing_raw"](path, receipt)
    assert path.read_bytes() == changed
