#!/usr/bin/env python3
"""image-compressor.py — Reduce an image file's size with Pillow.

Usage:
    python image-compressor.py INPUT [--quality N]

The longest side is shrunk to at most 1920px (only shrink, never
enlarge). The original file is never overwritten; the result is
written next to it as <name>-small.<ext>. JPEG uses the given
quality (default 80); PNG is saved optimized.

Requires: Pillow (pip install Pillow)
"""

import argparse
from pathlib import Path

from PIL import Image

MAX_SIDE = 1920


def format_size(num_bytes: int) -> str:
    if num_bytes < 1024:
        return f"{num_bytes} B"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes / (1024 * 1024):.2f} MB"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compress an image without overwriting the original.")
    parser.add_argument("input", help="image file to compress")
    parser.add_argument("--quality", type=int, default=80,
                        help="JPEG quality 1-100 (default: 80)")
    args = parser.parse_args()

    if not 1 <= args.quality <= 100:
        print("Error: --quality must be between 1 and 100.")
        raise SystemExit(1)

    source = Path(args.input)
    if not source.is_file():
        print(f"Error: file not found: {source}")
        raise SystemExit(1)

    dest = source.with_name(f"{source.stem}-small{source.suffix}")
    old_size = source.stat().st_size

    with Image.open(source) as img:
        img = img.copy()
        if max(img.size) > MAX_SIDE:
            img.thumbnail((MAX_SIDE, MAX_SIDE))
        save_kwargs = {}
        if img.format == "JPEG" or source.suffix.lower() in {".jpg", ".jpeg"}:
            if img.mode in ("RGBA", "LA", "P"):
                img = img.convert("RGB")
            save_kwargs = {"quality": args.quality, "optimize": True}
        elif img.format == "PNG" or source.suffix.lower() == ".png":
            save_kwargs = {"optimize": True}
        img.save(dest, **save_kwargs)

    new_size = dest.stat().st_size
    saved = 0.0 if old_size == 0 else (1 - new_size / old_size) * 100
    print(f"Input:  {source} ({format_size(old_size)})")
    print(f"Output: {dest} ({format_size(new_size)})")
    print(f"Saved:  {saved:.1f}%")
    if new_size >= old_size:
        print("Note: the compressed file is not smaller than the original "
              "(this can happen with already-optimized or very noisy images).")


if __name__ == "__main__":
    main()
