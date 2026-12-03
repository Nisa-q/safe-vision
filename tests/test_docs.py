"""Broken documentation must fail before publication."""

from pathlib import Path

from scripts.check_docs import local_link_errors


def test_file_anchor_and_reference_links(tmp_path: Path) -> None:
    target = tmp_path / "target.md"
    target.write_text("# Valid heading\n", encoding="utf-8")
    source = tmp_path / "source.md"
    source.write_text(
        "[inline](target.md#valid-heading)\n[ref][ok]\n[ok]: target.md\n"
        "[web](https://example.com)\n```md\n[example](missing.md)\n```\n",
        encoding="utf-8",
    )
    assert local_link_errors(source, tmp_path) == []


def test_broken_file_and_fragment(tmp_path: Path) -> None:
    source = tmp_path / "source.md"
    source.write_text("[file](missing.md)\n[fragment](#missing)\n", encoding="utf-8")
    assert len(local_link_errors(source, tmp_path)) == 2


def test_escape_rejected(tmp_path: Path) -> None:
    source = tmp_path / "source.md"
    source.write_text("[escape](../outside.md)", encoding="utf-8")
    assert len(local_link_errors(source, tmp_path)) == 1
