#!/usr/bin/env python3
"""bulk-rename.py — Rename all files in a folder with a numbered pattern.

Usage:
    python bulk-rename.py FOLDER --prefix photo [--start N]

Files are renamed to <prefix>-001.jpg, <prefix>-002.jpg, and so on,
keeping each file's original extension. Files are numbered in
alphabetical order. The full rename plan is printed first and the
rename only happens after you answer "y" to the confirmation prompt.
"""

import argparse
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Rename all files in a folder with a numbered pattern.")
    parser.add_argument("folder", help="folder containing the files")
    parser.add_argument("--prefix", required=True,
                        help="prefix for the new names, e.g. photo")
    parser.add_argument("--start", type=int, default=1,
                        help="starting number (default: 1)")
    args = parser.parse_args()

    folder = Path(args.folder)
    if not folder.is_dir():
        print(f"Error: '{folder}' is not a folder.")
        raise SystemExit(1)

    files = sorted(f for f in folder.iterdir() if f.is_file())
    if not files:
        print("No files to rename.")
        return

    width = max(3, len(str(args.start + len(files) - 1)))
    plan = []
    for index, file in enumerate(files):
        number = args.start + index
        new_name = f"{args.prefix}-{number:0{width}d}{file.suffix}"
        plan.append((file, folder / new_name))

    print("Rename plan:")
    for old, new in plan:
        print(f"  {old.name} -> {new.name}")

    answer = input(f"Rename {len(plan)} files? (y/n) ").strip().lower()
    if answer != "y":
        print("Cancelled. No files were renamed.")
        return

    for old, new in plan:
        old.rename(new)
        print(f"Renamed {old.name} -> {new.name}")
    print(f"Done. Renamed {len(plan)} file(s).")


if __name__ == "__main__":
    main()
