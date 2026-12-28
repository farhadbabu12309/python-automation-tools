#!/usr/bin/env python3
"""
hash-generator.py - Generate MD5/SHA hashes of text or a file.

Usage:
    python3 hash-generator.py --text "hello"
        Hashes the text (default algorithm: sha256).

    python3 hash-generator.py --text "hello" --algorithm md5
        Hashes the text with MD5.

    python3 hash-generator.py --file path/to/file
        Hashes a file (read in chunks, so large files are safe).

    python3 hash-generator.py --file path/to/file --algorithm sha512

Algorithms: md5, sha1, sha256 (default), sha512.
A hash is a one-way fingerprint: it cannot be reversed to get the
original text back. Useful to check whether a file changed.
"""

import argparse
import hashlib
import os
import sys

ALGORITHMS = ("md5", "sha1", "sha256", "sha512")
CHUNK_SIZE = 65536  # 64 KB chunks for files


def make_hasher(algorithm):
    """Return a hashlib object for the chosen algorithm."""
    return hashlib.new(algorithm)


def hash_text(text, algorithm):
    """Hash a text string and return the hex digest."""
    hasher = make_hasher(algorithm)
    hasher.update(text.encode("utf-8"))
    return hasher.hexdigest()


def hash_file(path, algorithm):
    """Hash a file in chunks (never loads the whole file into memory)."""
    hasher = make_hasher(algorithm)
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(CHUNK_SIZE)
            if not chunk:
                break
            hasher.update(chunk)
    return hasher.hexdigest()


def main():
    parser = argparse.ArgumentParser(
        description="Generate a hash (fingerprint) of text or a file."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--text", help="Text to hash.")
    group.add_argument("--file", help="Path of the file to hash.")
    parser.add_argument(
        "--algorithm",
        default="sha256",
        choices=ALGORITHMS,
        help="Hash algorithm to use (default: sha256).",
    )
    args = parser.parse_args()

    if args.text is not None:
        digest = hash_text(args.text, args.algorithm)
        print(f"Algorithm: {args.algorithm}")
        print(f"Input:     {args.text}")
        print(f"Hash:      {digest}")
    else:
        if not os.path.isfile(args.file):
            print(f"Error: file not found: {args.file}")
            return 1
        digest = hash_file(args.file, args.algorithm)
        print(f"Algorithm: {args.algorithm}")
        print(f"File:      {args.file}")
        print(f"Hash:      {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
