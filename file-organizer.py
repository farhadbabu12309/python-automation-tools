#!/usr/bin/env python3
"""file-organizer.py — Sort files in a folder into subfolders by type.

Usage:
    python file-organizer.py [FOLDER]
    python file-organizer.py ~/Downloads

If no folder is given, ~/Downloads is used. Files are moved into
Images, Videos, Music, Documents, Archives or Others subfolders.
Nothing is deleted. Name collisions are resolved by appending a
number, e.g. photo (1).jpg.
"""

import argparse
import shutil
from pathlib import Path

CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg"},
    "Videos": {".mp4", ".mkv", ".mov", ".avi", ".webm"},
    "Music": {".mp3", ".wav", ".flac", ".aac", ".ogg"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".xls", ".xlsx",
                  ".ppt", ".pptx", ".csv"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz"},
}


def category_for(path: Path) -> str:
    ext = path.suffix.lower()
    for name, extensions in CATEGORIES.items():
        if ext in extensions:
            return name
    return "Others"


def unique_destination(folder: Path, name: str) -> Path:
    dest = folder / name
    if not dest.exists():
        return dest
    stem = Path(name).stem
    suffix = Path(name).suffix
    counter = 1
    while True:
        candidate = folder / f"{stem} ({counter}){suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Sort a folder's files into subfolders by type.")
    parser.add_argument(
        "folder", nargs="?", default=str(Path.home() / "Downloads"),
        help="folder to organize (default: ~/Downloads)")
    args = parser.parse_args()

    folder = Path(args.folder).expanduser()
    if not folder.is_dir():
        print(f"Error: '{folder}' is not a folder.")
        raise SystemExit(1)

    moved = 0
    for item in sorted(folder.iterdir()):
        if item.is_dir():
            continue  # skip subfolders themselves
        category = category_for(item)
        target_dir = folder / category
        target_dir.mkdir(exist_ok=True)
        dest = unique_destination(target_dir, item.name)
        shutil.move(str(item), str(dest))
        print(f"Moved {item.name} -> {category}/{dest.name}")
        moved += 1

    if moved == 0:
        print("No files to organize.")
    else:
        print(f"Done. Organized {moved} file(s).")


if __name__ == "__main__":
    main()
