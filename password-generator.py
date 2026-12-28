#!/usr/bin/env python3
"""password-generator.py — Generate a strong random password.

Usage:
    python password-generator.py [--length N]

Letters + digits + symbols, default length 16 (min 8, max 64).
Uses the secrets module, so the password is generated locally and
never sent anywhere.
"""

import argparse
import secrets
import string

DEFAULT_LENGTH = 16
MIN_LENGTH = 8
MAX_LENGTH = 64

ALPHABET = string.ascii_letters + string.digits + string.punctuation


def generate_password(length: int) -> str:
    return "".join(secrets.choice(ALPHABET) for _ in range(length))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a strong random password.")
    parser.add_argument("--length", type=int, default=DEFAULT_LENGTH,
                        help=f"password length {MIN_LENGTH}-{MAX_LENGTH} "
                             f"(default: {DEFAULT_LENGTH})")
    args = parser.parse_args()

    if not MIN_LENGTH <= args.length <= MAX_LENGTH:
        print(f"Error: --length must be between "
              f"{MIN_LENGTH} and {MAX_LENGTH}.")
        raise SystemExit(1)

    print(generate_password(args.length))
    print("Note: generated locally on your computer, not sent anywhere.")


if __name__ == "__main__":
    main()
