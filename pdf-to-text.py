#!/usr/bin/env python3
"""Extract all text from a PDF file and save it as a .txt file.

Usage:
    python pdf-to-text.py input.pdf
    python pdf-to-text.py input.pdf --output output.txt

Default output is input.txt in the same folder as the PDF.

Requires: pypdf  (pip install -r requirements.txt)
"""

import argparse
import os
import sys

from pypdf import PdfReader


def main():
    parser = argparse.ArgumentParser(description="Extract text from a PDF into a .txt file.")
    parser.add_argument("input", help="Path to the PDF file")
    parser.add_argument("--output", help="Output .txt file (default: input.txt next to the PDF)")
    args = parser.parse_args()

    if not os.path.isfile(args.input):
        print(f"Sorry, the file '{args.input}' was not found. Check the path and try again.")
        sys.exit(1)

    output = args.output
    if not output:
        base, _ = os.path.splitext(args.input)
        output = base + ".txt"

    try:
        reader = PdfReader(args.input)
        pages_text = []
        for page in reader.pages:
            text = page.extract_text() or ""
            pages_text.append(text)
    except Exception:
        print(f"Sorry, '{args.input}' could not be read. The file may be corrupt or not a real PDF.")
        sys.exit(1)

    try:
        with open(output, "w", encoding="utf-8") as f:
            f.write("\n".join(pages_text))
    except OSError as e:
        print(f"Sorry, could not write the output file '{output}': {e}")
        sys.exit(1)

    print(f"Done! Extracted text from {len(reader.pages)} page(s).")
    print(f"Output saved to: {os.path.abspath(output)}")


if __name__ == "__main__":
    main()
