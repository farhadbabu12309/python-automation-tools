#!/usr/bin/env python3
"""link-checker.py — Check whether URLs are alive or broken.

Usage:
    python link-checker.py https://example.com https://github.com
    python link-checker.py --file list.txt

Give URLs as arguments, or one URL per line in a text file with
--file. Each URL is checked with a HEAD request first, falling back
to GET when the server rejects HEAD (405/501). Prints
"OK (200) <url>" or "BROKEN (<code>/error) <url>", then a summary.

Requires: requests (pip install requests)
"""

import argparse
from pathlib import Path
from urllib.parse import urlparse

import requests

TIMEOUT = 10


def is_valid_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def check_url(url: str) -> tuple[bool, str]:
    """Return (ok, status text) for one URL."""
    if not is_valid_url(url):
        return False, "invalid URL"
    try:
        response = requests.head(url, timeout=TIMEOUT,
                                 allow_redirects=True)
        if response.status_code in (405, 501):
            response = requests.get(url, timeout=TIMEOUT,
                                    allow_redirects=True, stream=True)
        if response.status_code < 400:
            return True, str(response.status_code)
        return False, str(response.status_code)
    except requests.RequestException as exc:
        return False, f"error: {exc.__class__.__name__}"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Check whether URLs are alive or broken.")
    parser.add_argument("urls", nargs="*", help="URLs to check")
    parser.add_argument("--file", help="text file with one URL per line")
    args = parser.parse_args()

    urls = list(args.urls)
    if args.file:
        path = Path(args.file)
        if not path.is_file():
            print(f"Error: file not found: {path}")
            raise SystemExit(1)
        urls.extend(line.strip() for line in path.read_text().splitlines()
                    if line.strip())

    if not urls:
        print("Error: no URLs given. Pass URLs or use --file list.txt")
        raise SystemExit(1)

    ok_count = 0
    broken_count = 0
    for url in urls:
        ok, status = check_url(url)
        if ok:
            print(f"OK ({status}) {url}")
            ok_count += 1
        else:
            print(f"BROKEN ({status}) {url}")
            broken_count += 1

    print(f"Summary: {ok_count} ok, {broken_count} broken.")


if __name__ == "__main__":
    main()
