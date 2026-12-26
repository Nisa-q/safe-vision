"""Synthetic notebook privacy fixtures; no real credentials or media."""

import ast
import json
import re
import subprocess
from copy import deepcopy
from pathlib import Path
from typing import Any

import pytest

from scripts.check_notebooks import notebook_errors


def test_shared_scripts_parse_on_python_311() -> None:
    root = Path(__file__).resolve().parents[1]
    for name in ("environment_check.py", "check_notebooks.py"):
        ast.parse((root / "scripts" / name).read_text(encoding="utf-8"), feature_version=(3, 11))


def test_ingestion_notebook_is_clean_pinned_and_cpu_only() -> None:
    root = Path(__file__).resolve().parents[1]
    document = json.loads((root / "ml/notebooks/01_synthetic_ingestion_smoke.ipynb").read_text())
    assert notebook_errors(document) == []
    code = "\n".join(
        "".join(cell["source"]) for cell in document["cells"] if cell["cell_type"] == "code"
    )
    ast.parse(code, feature_version=(3, 13))
    assert re.search(r'SOURCE_COMMIT = "[0-9a-f]{40}"', code)
    assert '"fetch"' in code and '"--detach"' in code and "actual != SOURCE_COMMIT" in code
    assert '"scripts/ingestion_smoke_check.py"' in code
    assert "validate_report(report)" in code and "files.download(str(report_path))" in code
    assert not any(
        value in code for value in ("drive.mount", "--require-gpu", "pip install", "torch")
    )


def test_notebook_tracking_boundaries() -> None:
    root = Path(__file__).resolve().parents[1]
    for path, expected in (
        ("ml/notebooks/00_environment_check.ipynb", 1),
        ("ml/notebooks/01_synthetic_ingestion_smoke.ipynb", 1),
        ("ml/notebooks/temporary.ipynb", 0),
        ("ml/notebooks/.ipynb_checkpoints/check.ipynb", 0),
        ("ml/notebooks/outputs/run.json", 0),
        ("temporary.ipynb", 0),
    ):
        result = subprocess.run(["git", "check-ignore", path], cwd=root, capture_output=True)
        assert result.returncode == expected


def clean_notebook() -> dict[str, Any]:
    return {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "cells": [
            {
                "id": "safe-source",
                "cell_type": "code",
                "metadata": {},
                "source": "print('safe synthetic check')\n",
                "outputs": [],
                "execution_count": None,
            }
        ],
    }


def test_clean_source() -> None:
    assert notebook_errors(clean_notebook()) == []


def test_public_repository_url_is_not_a_private_windows_path() -> None:
    document = clean_notebook()
    document["cells"][0]["source"] = "url = 'https://github.com/Nisa-q/safe-vision.git'"
    assert notebook_errors(document) == []


@pytest.mark.parametrize(
    "field,value",
    [
        ("outputs", [{"output_type": "stream", "text": "synthetic"}]),
        ("execution_count", 1),
        ("attachments", {"synthetic": {"image/png": "not-an-image"}}),
        ("metadata", {"private_note": "synthetic"}),
    ],
)
def test_executed_embedded_or_metadata_rejected(field: str, value: Any) -> None:
    document = clean_notebook()
    document["cells"][0][field] = value
    assert notebook_errors(document)


@pytest.mark.parametrize(
    "source",
    [
        "api_key = 'synthetic-value'",
        "# ghp_" + "X" * 30,
        "# /home/synthetic/private",
        "# C:/synthetic/private",
        "# https://drive.google.com/drive/folders/synthetic-id",
        "# data:image/png;base64,synthetic",
        "# ![image](https://example.com/image.png)",
        "# " + "A" * 220,
    ],
)
def test_sensitive_source_rejected_without_echo(source: str) -> None:
    document = clean_notebook()
    document["cells"][0]["source"] = source
    errors = notebook_errors(document)
    assert errors
    assert source not in " ".join(errors)


def test_metadata_and_invalid_structure_rejected() -> None:
    document = deepcopy(clean_notebook())
    document["metadata"]["unapproved"] = {"text": "synthetic"}
    assert notebook_errors(document)
    assert notebook_errors({"cells": []})


def test_notebook_shell_magics_are_not_source_python() -> None:
    document = clean_notebook()
    document["cells"][0]["source"] = "!echo synthetic"
    assert notebook_errors(document)
