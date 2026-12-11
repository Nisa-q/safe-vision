"""Check required documentation and local Markdown file/fragment links offline."""

import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = (
    "README.md",
    "AGENTS.md",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "LICENSE-DECISION.md",
    "docs/CURRENT-STATE.md",
    "docs/08-ROADMAP.md",
    "docs/milestones/M00.md",
)


def markdown_text(text: str) -> str:
    """Ignore fenced examples, which often contain illustrative file links."""
    return re.sub(r"^(`{3,}|~{3,}).*?^\1\s*$", "", text, flags=re.M | re.S)


def local_link_errors(path: Path, root: Path) -> list[str]:
    """Validate inline and reference destinations within the repository boundary."""
    text = markdown_text(path.read_text(encoding="utf-8"))
    links: list[str] = re.findall(r"!?\[[^\]\n]*\]\(<?([^\s)>]+)>?(?:\s+[^)]*)?\)", text)
    links += re.findall(r"^\s*\[[^\]\n]+\]:\s*<?([^\s>]+)>?", text, flags=re.M)
    errors: list[str] = []
    for link in links:
        url = urlsplit(link)
        if url.scheme or url.netloc:
            continue
        target = (
            (
                root / unquote(url.path).lstrip("/")
                if url.path.startswith("/")
                else path.parent / unquote(url.path)
            ).resolve()
            if url.path
            else path.resolve()
        )
        if not target.is_relative_to(root.resolve()) or not target.exists():
            errors.append(f"{path.relative_to(root)}: missing or external path: {link}")
            continue
        if url.fragment and target.suffix.lower() == ".md":
            headings = re.findall(
                r"^#{1,6}\s+(.+?)\s*#*\s*$",
                markdown_text(target.read_text(encoding="utf-8")),
                flags=re.M,
            )
            anchors: set[str] = set()
            counts: dict[str, int] = {}
            for heading in headings:
                slug = re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")
                count = counts.get(slug, 0)
                anchors.add(f"{slug}-{count}" if count else slug)
                counts[slug] = count + 1
            if unquote(url.fragment) not in anchors:
                errors.append(f"{path.relative_to(root)}: missing anchor: {link}")
    return errors


def main() -> int:
    """Check only authored documentation, without traversing environments or tools."""
    errors = [
        f"Missing required document: {name}" for name in REQUIRED if not (ROOT / name).is_file()
    ]
    paths = sorted(
        [
            *ROOT.glob("*.md"),
            *(ROOT / "docs").rglob("*.md"),
            *(ROOT / "datasets/registry").glob("*.md"),
        ]
    )
    for path in paths:
        errors.extend(local_link_errors(path, ROOT))
    for error in errors:
        print(error)
    print(f"Checked {len(paths)} Markdown files; {len(errors)} errors.")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
