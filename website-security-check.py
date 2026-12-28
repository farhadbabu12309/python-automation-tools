#!/usr/bin/env python3
"""website-security-check.py — Check the basic security of your own website.

Usage:
    python website-security-check.py https://example.com

It only READS public information about a site you name: whether it uses
HTTPS, whether key security headers are present, and when its SSL
certificate expires. It does not log in, does not extract passwords or
credentials, and does not attack anything.

Requires: requests  (pip install -r requirements.txt)
"""

import argparse
import socket
import ssl
import sys
from datetime import datetime, timezone
from urllib.parse import urlparse

import requests

# Security headers to look for, with a short plain-English explanation.
HEADERS_TO_CHECK = [
    ("Strict-Transport-Security",
     "Tells browsers to only use HTTPS for this site."),
    ("X-Content-Type-Options",
     "Stops browsers from guessing file types (prevents MIME sniffing)."),
    ("X-Frame-Options",
     "Stops other sites from showing your site inside a frame (clickjacking)."),
    ("Content-Security-Policy",
     "Controls which sources the browser may load content from."),
    ("Referrer-Policy",
     "Controls how much referrer information is sent to other sites."),
]


def normalise_url(raw_url):
    """Add https:// if the user gave a bare domain like example.com."""
    url = raw_url.strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    return url


def check_http_redirects(url):
    """Check whether the plain http:// version redirects to https://."""
    parsed = urlparse(url)
    http_url = "http://" + parsed.netloc + (parsed.path or "")
    try:
        resp = requests.get(http_url, timeout=10, allow_redirects=False)
    except requests.RequestException:
        return None  # Could not reach the http version at all.
    location = resp.headers.get("Location", "")
    if resp.status_code in (301, 302, 307, 308) and location.startswith("https://"):
        return True
    return False


def check_certificate(hostname):
    """Return (days_left, expiry_date) for the site's SSL certificate.

    Returns (None, None) if the certificate cannot be read.
    """
    try:
        context = ssl.create_default_context()
        with socket.create_connection((hostname, 443), timeout=10) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as secure_sock:
                cert = secure_sock.getpeercert()
    except (socket.error, ssl.SSLError, OSError):
        return None, None
    not_after = cert.get("notAfter")
    if not not_after:
        return None, None
    expiry = datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z")
    expiry = expiry.replace(tzinfo=timezone.utc)
    days_left = (expiry - datetime.now(timezone.utc)).days
    return days_left, expiry


def main():
    parser = argparse.ArgumentParser(
        description="Check the basic security of your own website.")
    parser.add_argument("url", help="Website URL, e.g. https://example.com")
    parser.add_argument("--timeout", type=int, default=10,
                        help="Request timeout in seconds (default: 10)")
    args = parser.parse_args()

    url = normalise_url(args.url)
    hostname = urlparse(url).hostname
    if not hostname:
        print(f"Error: '{args.url}' does not look like a valid website address.")
        sys.exit(1)

    print(f"Security check for: {url}\n")
    results = []  # (name, passed, detail)

    # --- Fetch the site ---
    try:
        resp = requests.get(url, timeout=args.timeout, allow_redirects=True)
    except requests.exceptions.SSLError:
        print("FAIL: The site's SSL certificate is not trusted.")
        print("      Visitors will see a security warning. Fix the certificate first.")
        sys.exit(1)
    except requests.RequestException as exc:
        print(f"FAIL: Could not reach the site ({exc}).")
        print("      Check the address and your internet connection.")
        sys.exit(1)

    # --- 1. HTTPS in use ---
    final_is_https = urlparse(resp.url).scheme == "https"
    results.append(("Uses HTTPS",
                    final_is_https,
                    "The site loads over a secure connection."
                    if final_is_https else
                    "The site does NOT use HTTPS. Visitors' data is not encrypted."))

    # --- 2. HTTP redirects to HTTPS ---
    redirect = check_http_redirects(url)
    if redirect is None:
        results.append(("HTTP redirects to HTTPS", None,
                        "Could not test the plain http:// version."))
    else:
        results.append(("HTTP redirects to HTTPS", redirect,
                        "Visitors typing http:// are sent to the secure version."
                        if redirect else
                        "Typing http:// does NOT send visitors to https://. Add a redirect."))

    # --- 3. Security headers ---
    for header, explanation in HEADERS_TO_CHECK:
        value = resp.headers.get(header)
        if value:
            detail = f"Present ({value[:60]}{'...' if len(value) > 60 else ''})"
            results.append((header, True, detail))
        else:
            results.append((header, False, f"Missing. {explanation}"))

    # --- 4. SSL certificate expiry ---
    if final_is_https:
        days_left, expiry = check_certificate(hostname)
        if days_left is None:
            results.append(("SSL certificate expiry", None,
                            "Could not read the certificate."))
        elif days_left < 0:
            results.append(("SSL certificate expiry", False,
                            f"EXPIRED on {expiry.date()}. Renew it now."))
        elif days_left < 30:
            results.append(("SSL certificate expiry", False,
                            f"Expires in {days_left} days ({expiry.date()}). Renew it soon."))
        else:
            results.append(("SSL certificate expiry", True,
                            f"Valid until {expiry.date()} ({days_left} days left)."))

    # --- Print the report ---
    passed = sum(1 for _, ok, _ in results if ok is True)
    total = sum(1 for _, ok, _ in results if ok is not None)
    for name, ok, detail in results:
        mark = "PASS" if ok is True else ("FAIL" if ok is False else "SKIP")
        print(f"[{mark}] {name}")
        print(f"       {detail}")
    print(f"\nResult: {passed} of {total} checks passed.")
    if passed == total:
        print("Great! Your site's basic security looks good.")
    else:
        print("Fix the FAIL items above to make your site safer.")


if __name__ == "__main__":
    main()
