#!/usr/bin/env python3
"""qr-generator.py — Generate a QR code PNG from text or a URL.

Usage:
    python qr-generator.py "TEXT" [--output file.png]

Default output file is qr-code.png in the current folder.

Requires: qrcode (pip install qrcode)
"""

import argparse
from pathlib import Path

import qrcode


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a QR code PNG from text or a URL.")
    parser.add_argument("text", help="text or URL to encode")
    parser.add_argument("--output", default="qr-code.png",
                        help="output PNG file (default: qr-code.png)")
    args = parser.parse_args()

    if not args.text.strip():
        print("Error: text cannot be empty.")
        raise SystemExit(1)

    output = Path(args.output)
    img = qrcode.make(args.text)
    img.save(output)
    print(f"QR code saved to: {output}")
    print(f"Encoded text: {args.text}")


if __name__ == "__main__":
    main()
