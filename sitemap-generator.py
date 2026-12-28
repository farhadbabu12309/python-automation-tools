#!/usr/bin/env python3
"""
sitemap-generator.py — Crawl a website's own pages and write sitemap.xml.

Usage:
    python sitemap-generator.py https://example.com \
        [--output sitemap.xml] [--max-pages 50]

Starts at the given URL and follows same-domain links found in <a href>.
Only same-domain HTML pages are crawled (max 50 pages by default).
Skips fragments, mailto:, tel: and non-HTML links (images, PDFs, etc.).
Prints each URL as it is found, then writes a valid sitemap.xml and
prints the total page count.
"""

import argparse
import sys
from datetime import date
from urllib.parse import urljoin, urlparse, urldefrag

import requests
from bs4 import BeautifulSoup

# File extensions that are not HTML pages — skip these links.
NON_HTML_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".ico",
    ".pdf", ".zip", ".rar", ".tar", ".gz", ".mp3", ".mp4",
    ".avi", ".mov", ".doc", ".docx", ".xls", ".xlsx", ".ppt",
    ".pptx", ".css", ".js", ".json", ".xml", ".txt",
}

TIMEOUT = 10


def is_html_link(url):
    """Return True if the URL looks like an HTML page link."""
    path = urlparse(url).path.lower()
    for ext in NON_HTML_EXTENSIONS:
        if path.endswith(ext):
            return False
    return True


def normalize(url):
    """Strip the fragment part from a URL."""
    clean, _ = urldefrag(url)
    return clean


def extract_links(page_url, soup, domain):
    """Return same-domain HTML links found in <a href> tags."""
    links = []
    for tag in soup.find_all("a", href=True):
        href = tag["href"].strip()
        if not href:
            continue
        if href.startswith(("mailto:", "tel:", "javascript:", "#")):
            continue
        absolute = normalize(urljoin(page_url, href))
        parsed = urlparse(absolute)
        if parsed.scheme not in ("http", "https"):
            continue
        if parsed.netloc != domain:
            continue
        if not is_html_link(absolute):
            continue
        if absolute not in links:
            links.append(absolute)
    return links


def crawl(start_url, max_pages):
    """Crawl same-domain pages starting from start_url. Return the list of URLs."""
    domain = urlparse(start_url).netloc
    to_visit = [normalize(start_url)]
    visited = []
    seen = set(to_visit)

    while to_visit and len(visited) < max_pages:
        url = to_visit.pop(0)
        try:
            response = requests.get(
                url, timeout=TIMEOUT,
                headers={"User-Agent": "sitemap-generator/1.0"},
            )
            response.raise_for_status()
        except requests.RequestException as e:
            print(f"Skipping {url} (error: {e})")
            continue

        content_type = response.headers.get("Content-Type", "")
        if "text/html" not in content_type:
            continue

        visited.append(url)
        print(f"Found: {url}")

        try:
            soup = BeautifulSoup(response.text, "html.parser")
        except Exception as e:
            print(f"Warning: could not parse {url}: {e}")
            continue

        for link in extract_links(url, soup, domain):
            if link not in seen:
                seen.add(link)
                to_visit.append(link)

    return visited


def write_sitemap(urls, output_path):
    """Write the URL list as a valid sitemap.xml file."""
    today = date.today().isoformat()
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for url in urls:
        lines.append("  <url>")
        lines.append(f"    <loc>{url}</loc>")
        lines.append(f"    <lastmod>{today}</lastmod>")
        lines.append("  </url>")
    lines.append("</urlset>")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser(
        description="Crawl a website and generate sitemap.xml."
    )
    parser.add_argument("url", help="Starting URL, e.g. https://example.com")
    parser.add_argument(
        "--output", default="sitemap.xml",
        help="Output file (default: sitemap.xml)",
    )
    parser.add_argument(
        "--max-pages", type=int, default=50,
        help="Maximum pages to crawl (default: 50)",
    )
    args = parser.parse_args()

    if args.max_pages < 1:
        print("Error: --max-pages must be at least 1.", file=sys.stderr)
        sys.exit(1)

    start_url = normalize(args.url)
    parsed = urlparse(start_url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        print("Error: please provide a valid http(s) URL.", file=sys.stderr)
        sys.exit(1)

    print(f"Crawling {start_url} (max {args.max_pages} pages)...")
    urls = crawl(start_url, args.max_pages)

    if not urls:
        print("No pages found. Sitemap not written.", file=sys.stderr)
        sys.exit(1)

    try:
        write_sitemap(urls, args.output)
    except OSError as e:
        print(f"Error: could not write {args.output}: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"Sitemap written to {args.output} with {len(urls)} pages.")


if __name__ == "__main__":
    main()
