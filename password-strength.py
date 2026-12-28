#!/usr/bin/env python3
"""
password-strength.py - Check how strong your OWN password is.

Usage:
    python3 password-strength.py
        Prompts securely (password is not echoed on screen).

    python3 password-strength.py --password "YourPassword123!"
        For scripting only. WARNING: passing a password as an argument
        may store it in your shell history. Prefer the secure prompt.

The password is NEVER printed, logged, or sent anywhere.
It is checked only in your computer's memory and then discarded.
"""

import argparse
import getpass
import re
import sys


def score_password(password):
    """Return (score out of 100, list of advice lines)."""
    score = 0
    advice = []

    length = len(password)

    # Length: up to 40 points
    if length >= 16:
        score += 40
    elif length >= 12:
        score += 30
    elif length >= 8:
        score += 15
    else:
        advice.append("Make it at least 12 characters long (16+ is best).")

    # Character variety: 15 points each (60 max)
    has_lower = bool(re.search(r"[a-z]", password))
    has_upper = bool(re.search(r"[A-Z]", password))
    has_digit = bool(re.search(r"[0-9]", password))
    has_symbol = bool(re.search(r"[^a-zA-Z0-9]", password))

    if has_lower:
        score += 15
    else:
        advice.append("Add lowercase letters (a-z).")

    if has_upper:
        score += 15
    else:
        advice.append("Add uppercase letters (A-Z).")

    if has_digit:
        score += 15
    else:
        advice.append("Add numbers (0-9).")

    if has_symbol:
        score += 15
    else:
        advice.append("Add symbols like ! @ # $ % & *.")

    # Common weak patterns: small penalty, not a leak of the password
    common = ("password", "123456", "qwerty", "letmein", "admin", "welcome")
    if password.lower() in common or any(
        word in password.lower() for word in common
    ):
        score = max(0, score - 20)
        advice.append("Avoid common words like 'password' or 'qwerty'.")

    if length < 8 and not advice:
        advice.append("Make it at least 12 characters long (16+ is best).")

    return min(score, 100), advice[:3]


def rating_for(score):
    """Return a human-readable rating for a score out of 100."""
    if score < 25:
        return "Very Weak"
    if score < 50:
        return "Weak"
    if score < 70:
        return "Fair"
    if score < 90:
        return "Strong"
    return "Very Strong"


def main():
    parser = argparse.ArgumentParser(
        description="Check the strength of your OWN password (checked locally only)."
    )
    parser.add_argument(
        "--password",
        help="Password to check. Only for scripting - it may appear in shell history.",
    )
    args = parser.parse_args()

    if args.password is not None:
        print("WARNING: passing a password as an argument may save it in shell history.")
        print("Prefer running without --password to use the secure prompt.")
        password = args.password
    else:
        try:
            password = getpass.getpass("Enter your password to check: ")
        except (KeyboardInterrupt, EOFError):
            print("\nCancelled.")
            return 1

    if not password:
        print("No password entered. Nothing to check.")
        return 1

    score, advice = score_password(password)
    rating = rating_for(score)

    print()
    print(f"Password length: {len(password)} characters")
    print(f"Score: {score}/100")
    print(f"Rating: {rating}")
    print()
    if advice:
        print("How to make it stronger:")
        for tip in advice:
            print(f"  - {tip}")
    else:
        print("Great! Your password is strong. Keep it safe and do not share it.")
    print()
    print("Note: your password was never printed, logged, or sent anywhere.")
    print("It was checked only in this computer's memory and then discarded.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
