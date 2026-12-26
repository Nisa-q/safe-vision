"""Reject executed, embedded or privacy-sensitive source notebooks without echoing values."""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path
from typing import Any, cast

ROOT = Path(__file__).resolve().parents[1]
APPROVED = (
    "ml/notebooks/00_environment_check.ipynb",
    "ml/notebooks/01_synthetic_ingestion_smoke.ipynb",
    "ml/notebooks/02_cigdet_inspection_pilot.ipynb",
)
PATTERNS = {
    "credential pattern": (
        r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[A-Z0-9]{16}|"
        r"AIza[A-Za-z0-9_-]{30,}|ya29\.[A-Za-z0-9_-]+|-----BEGIN [A-Z ]*PRIVATE KEY-----|"
        r"(?i:(?:api_key|password|client_secret|access_token)\s*=\s*['\"][^'\"]+['\"])"
    ),
    "private absolute path": (
        r"(?<![A-Za-z0-9])[A-Za-z]:[\\/]|/(?:Users|home)/[^\s/'\"]+|/content/drive|/mnt/drive"
    ),
    "private Drive identifier": (
        r"drive\.google\.com/(?:drive/folders/|file/d/)[A-Za-z0-9_-]+|"
        r"(?i:drive_folder_id\s*=)"
    ),
    "embedded media/content": (
        r"(?i:data:(?:image|video|audio|application)/|<img\b|<iframe\b)|"
        r"!\[[^\]]*\]\(|[A-Za-z0-9+/]{200,}={0,2}"
    ),
}


def notebook_errors(document: Any) -> list[str]:
    """Validate an allowlisted source-only notebook; diagnostics contain no matched values."""
    errors: list[str] = []
    if not isinstance(document, dict):
        return ["invalid notebook root fields"]
    document = cast(dict[str, Any], document)
    if set(document) != {
        "cells",
        "metadata",
        "nbformat",
        "nbformat_minor",
    }:
        return ["invalid notebook root fields"]
    serialized = json.dumps(document, ensure_ascii=False)
    for label, pattern in PATTERNS.items():
        if re.search(pattern, serialized):
            errors.append(label + " in notebook content; remove before committing")
    if document["nbformat"] != 4 or document["nbformat_minor"] != 5:
        errors.append("expected notebook format 4.5")
    metadata = document["metadata"]
    if not isinstance(metadata, dict):
        errors.append("unapproved notebook metadata")
    elif set(cast(dict[str, Any], metadata)) != {"kernelspec", "language_info"}:
        errors.append("unapproved notebook metadata")
    else:
        metadata = cast(dict[str, Any], metadata)
        if metadata["kernelspec"] != {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        } or metadata["language_info"] != {"name": "python"}:
            errors.append("unapproved kernel/language metadata")
    cells = document["cells"]
    if not isinstance(cells, list) or not cells:
        return [*errors, "missing notebook cells"]
    cells = cast(list[Any], cells)
    ids: set[str] = set()
    for index, cell in enumerate(cells):
        prefix = f"cell {index}: "
        if not isinstance(cell, dict):
            errors.append(prefix + "invalid cell")
            continue
        cell = cast(dict[str, Any], cell)
        kind = cell.get("cell_type")
        allowed: set[str] = {"id", "cell_type", "metadata", "source"} | (
            {"outputs", "execution_count"} if kind == "code" else set[str]()
        )
        if set(cell) != allowed or kind not in {"code", "markdown"}:
            errors.append(prefix + "unapproved cell fields/type or attachment")
        cell_id = cell.get("id")
        if (
            not isinstance(cell_id, str)
            or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", cell_id)
            or cell_id in ids
        ):
            errors.append(prefix + "invalid/duplicate cell id")
        else:
            ids.add(cell_id)
        if cell.get("metadata") != {}:
            errors.append(prefix + "remove cell metadata")
        if kind == "code" and (
            cell.get("outputs") != [] or cell.get("execution_count") is not None
        ):
            errors.append(prefix + "clear outputs and execution count")
        source = cell.get("source")
        if isinstance(source, list):
            lines = cast(list[Any], source)
            if all(isinstance(line, str) for line in lines):
                source = "".join(cast(list[str], lines))
        if not isinstance(source, str) or len(source) > 20000:
            errors.append(prefix + "invalid or oversized source")
            continue
        for label, pattern in PATTERNS.items():
            if re.search(pattern, source):
                errors.append(prefix + label + "; remove before committing")
        if kind == "code":
            try:
                ast.parse(source)
            except SyntaxError:
                errors.append(prefix + "source must be plain valid Python (no notebook magics)")
    return errors


def main() -> int:
    errors: list[str] = []
    found = {
        p.relative_to(ROOT).as_posix()
        for p in (ROOT / "ml/notebooks").rglob("*.ipynb")
        if ".ipynb_checkpoints" not in p.parts and "outputs" not in p.parts
    }
    if found != set(APPROVED):
        errors.append("notebook inventory differs from the explicitly approved source allowlist")
    for name in APPROVED:
        try:
            document = json.loads((ROOT / name).read_text(encoding="utf-8"))
            errors.extend(f"{name}: {error}" for error in notebook_errors(document))
        except (OSError, UnicodeError, json.JSONDecodeError):
            errors.append(f"{name}: unreadable or invalid JSON (contents omitted)")
    for error in errors:
        print(error)
    print(f"Checked {len(APPROVED)} approved source notebook(s); {len(errors)} errors.")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
