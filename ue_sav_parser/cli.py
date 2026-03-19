import argparse
import dataclasses
import json
import os
import sys

from .parser import load_class_dump, parse_file


def _parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        prog="ue-sav-parser",
        description="Parse UE4 (4.25) .sav files.",
    )
    parser.add_argument(
        "path",
        help="Path to a .sav file or a directory containing .sav files",
    )
    parser.add_argument(
        "--out",
        metavar="FILE",
        help="Write JSON output to FILE instead of stdout",
    )
    parser.add_argument(
        "--classes",
        metavar="FILE",
        help="Path to a dumper-7 ClassesInfo.json for extra type hints",
    )
    return parser.parse_args()


def main() -> int:
    """Entry point for the ue-sav-parser CLI."""
    args = _parse_args()
    path: str = args.path
    class_map = load_class_dump(args.classes) if args.classes else None

    if os.path.isfile(path):
        if not path.lower().endswith(".sav"):
            print(f"warning: {path} does not have a .sav extension", file=sys.stderr)
        files = [path]
    elif os.path.isdir(path):
        files = sorted(
            os.path.join(path, f) for f in os.listdir(path) if f.lower().endswith(".sav")
        )
    else:
        raise SystemExit(f"error: path not found: {path}")

    results = [parse_file(p, class_map=class_map) for p in files]
    output = json.dumps([dataclasses.asdict(r) for r in results], indent=2)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(output)
    else:
        print(output)

    return 0
