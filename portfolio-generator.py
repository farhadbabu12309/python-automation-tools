#!/usr/bin/env python3
"""
portfolio-generator.py — Generate a one-page portfolio website draft.

Usage:
    python portfolio-generator.py --name "Farhad" \
        --title "Python Automation Developer" \
        --skills "Python,Web Scraping,Automation" \
        [--output portfolio-draft]

Writes index.html + style.css into the output folder (default: portfolio-draft/).
"""

import argparse
import html
import os
import sys


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{name} — {title}</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <header>
        <h1>{name}</h1>
        <p class="tagline">{title}</p>
    </header>

    <main>
        <section class="about">
            <h2>About</h2>
            <p>Hello! I am {name}, a {title}. I build practical tools and
            automation that save time and solve real problems.</p>
        </section>

        <section class="skills">
            <h2>Skills</h2>
            <ul class="skill-list">
{skill_items}
            </ul>
        </section>
    </main>

    <footer>
        <p>&copy; {name} — Portfolio</p>
    </footer>
</body>
</html>
"""

CSS_CONTENT = """/* Portfolio draft styles */
* {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}

body {
    font-family: Arial, Helvetica, sans-serif;
    line-height: 1.6;
    color: #222;
    background: #f7f7f7;
}

header {
    background: #1a73e8;
    color: #fff;
    text-align: center;
    padding: 60px 20px;
}

header h1 {
    font-size: 2.5rem;
    margin-bottom: 10px;
}

header .tagline {
    font-size: 1.2rem;
    opacity: 0.9;
}

main {
    max-width: 800px;
    margin: 0 auto;
    padding: 40px 20px;
}

section {
    margin-bottom: 40px;
}

section h2 {
    font-size: 1.5rem;
    margin-bottom: 15px;
    border-bottom: 2px solid #1a73e8;
    padding-bottom: 5px;
}

.skill-list {
    list-style: none;
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
}

.skill-list li {
    background: #1a73e8;
    color: #fff;
    padding: 8px 16px;
    border-radius: 20px;
    font-size: 0.95rem;
}

footer {
    background: #222;
    color: #fff;
    text-align: center;
    padding: 20px;
}
"""


def main():
    parser = argparse.ArgumentParser(
        description="Generate a one-page portfolio website draft."
    )
    parser.add_argument("--name", required=True, help="Your name")
    parser.add_argument("--title", required=True, help="Your job title")
    parser.add_argument(
        "--skills", required=True,
        help='Comma-separated skills, e.g. "Python,Web Scraping,Automation"',
    )
    parser.add_argument(
        "--output", default="portfolio-draft",
        help="Output folder (default: portfolio-draft)",
    )
    args = parser.parse_args()

    skills = [s.strip() for s in args.skills.split(",") if s.strip()]
    if not skills:
        print("Error: please provide at least one skill.", file=sys.stderr)
        sys.exit(1)

    name = html.escape(args.name)
    title = html.escape(args.title)
    skill_items = "\n".join(
        f'                <li>{html.escape(skill)}</li>' for skill in skills
    )

    html_content = HTML_TEMPLATE.format(
        name=name, title=title, skill_items=skill_items
    )

    try:
        os.makedirs(args.output, exist_ok=True)
        with open(os.path.join(args.output, "index.html"), "w", encoding="utf-8") as f:
            f.write(html_content)
        with open(os.path.join(args.output, "style.css"), "w", encoding="utf-8") as f:
            f.write(CSS_CONTENT)
    except OSError as e:
        print(f"Error: could not write files: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"Portfolio generated in: {os.path.abspath(args.output)}")


if __name__ == "__main__":
    main()
