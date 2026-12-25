"""Offline preflight or self-generated smoke only; no real-payload execution CLI."""

import argparse
import zipfile
from pathlib import Path

if __package__:
    from .check_dataset_registry import DEFAULT, load_registry
    from .ingestion import IngestionError, preflight, synthetic_smoke
else:
    from check_dataset_registry import DEFAULT, load_registry
    from ingestion import IngestionError, preflight, synthetic_smoke


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("preflight")
    check.add_argument("--registry", type=Path, default=DEFAULT)
    check.add_argument("--candidate", required=True)
    check.add_argument(
        "--scope",
        choices=("retrieval_inspection", "private_cloud_pilot"),
        default="private_cloud_pilot",
    )
    smoke = commands.add_parser("synthetic-smoke")
    smoke.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "preflight":
            preflight(load_registry(args.registry), args.candidate, args.scope)
            print("Scoped preflight PASS; execution still needs separate user authorization.")
        else:
            manifest = synthetic_smoke(args.output)
            print(
                f"Synthetic staging PASS; files={len(manifest['files'])}; "
                f"archive_sha256={manifest['archive_sha256']}; training_ready=false."
            )
        return 0
    except (OSError, ValueError, RuntimeError, EOFError, zipfile.BadZipFile) as error:
        print(
            str(error)
            if isinstance(error, IngestionError)
            else "Ingestion check failed; raw input and paths omitted."
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
