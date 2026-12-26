"""Reject indexed data/media/archive/weight payloads, including force-added ignored files."""

import subprocess
from pathlib import PurePosixPath

BLOCKED_ROOTS = {"data", "staging", "ingestion-runs", "checkpoints", "training-runs", ".tools"}
BLOCKED_SUFFIXES = {
    ".jpg",
    ".jpeg",
    ".png",
    ".gif",
    ".webp",
    ".bmp",
    ".tif",
    ".tiff",
    ".ppm",
    ".mp4",
    ".webm",
    ".mov",
    ".avi",
    ".mkv",
    ".wav",
    ".mp3",
    ".zip",
    ".tar",
    ".gz",
    ".tgz",
    ".bz2",
    ".xz",
    ".7z",
    ".rar",
    ".pt",
    ".pth",
    ".ckpt",
    ".onnx",
    ".safetensors",
    ".h5",
    ".hdf5",
}


def prohibited(path: str) -> bool:
    parts = PurePosixPath(path.casefold()).parts
    return bool(parts) and (
        parts[0] in BLOCKED_ROOTS
        or path.casefold() == "project-development-methodology.md"
        or PurePosixPath(path.casefold()).suffix in BLOCKED_SUFFIXES
        or (parts[0] == "datasets" and (len(parts) < 2 or parts[1] != "registry"))
    )


def main() -> int:
    try:
        result = subprocess.run(
            ["git", "ls-files", "-z"], capture_output=True, check=False, timeout=20
        )
        if result.returncode:
            raise ValueError("Unavailable index")
        paths = result.stdout.decode("utf-8", errors="strict").split("\0")
    except (OSError, subprocess.SubprocessError, ValueError):
        print("Git index unavailable; payload guard failed closed.")
        return 1
    count = sum(prohibited(path) for path in paths if path)
    print(f"Git payload guard: {count} prohibited indexed paths; names omitted.")
    return int(count != 0)


if __name__ == "__main__":
    raise SystemExit(main())
