#!/usr/bin/env python3
"""Validate the static docs/ site structure and internal links."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import urlparse, unquote

DOCS = Path(__file__).resolve().parents[2] / "docs"
errors: list[str] = []

REQUIRED = [
    "index.html",
    "about/index.html",
    "work/index.html",
    "store/index.html",
    "blog/index.html",
    "research/index.html",
    "contact/index.html",
    "assets/css/site.css",
    "assets/js/site.js",
    "assets/js/avatar/avatar-scene.js",
    "assets/js/avatar/avatar-controller.js",
    "assets/images/favicon.svg",
    "assets/images/profile/neelkant-portrait.webp",
    "assets/images/profile/neelkant-avatar-poster.webp",
    "assets/images/profile/neelkant-original.webp",
    "assets/models/neelkant-avatar.glb",
    "data/repositories.json",
    "data/articles.json",
    "sitemap.xml",
    "robots.txt",
    "404.html",
    ".nojekyll",
]


def main() -> int:
    for rel in REQUIRED:
        if not (DOCS / rel).exists():
            errors.append(f"missing {rel}")

    html_files = list(DOCS.rglob("*.html"))
    if len(html_files) < 20:
        errors.append(f"expected many HTML pages, found {len(html_files)}")

    href_re = re.compile(r'(?:href|src)="([^"]+)"')
    for path in html_files:
        text = path.read_text(encoding="utf-8", errors="ignore")
        if "template/" in text:
            errors.append(f"{path}: references template/")
        for match in href_re.findall(text):
            if match.startswith(("#", "mailto:", "http://", "https://", "data:")):
                continue
            # resolve relative to file
            target = (path.parent / unquote(match.split("?")[0].split("#")[0])).resolve()
            if not str(target).startswith(str(DOCS.resolve())):
                continue
            if not target.exists():
                errors.append(f"{path.relative_to(DOCS)} -> missing {match}")

    # ensure blog articles exist
    for slug in [
        "scalable-marketing-automation-hubspot-salesforce",
        "building-ai-agents-with-mcp",
        "automated-seo-backlink-research-workflow",
        "marketing-attribution-ga4-gtm-crm",
        "production-ready-n8n-automation-workflows",
    ]:
        if not (DOCS / "blog" / slug / "index.html").exists():
            errors.append(f"missing blog article {slug}")

    home = (DOCS / "index.html").read_text(encoding="utf-8", errors="ignore")
    for needle in ["avatar-mount", "Talk to my AI Avatar", "neelkant-avatar-poster", "avatar-scene.js"]:
        if needle not in home:
            errors.append(f"homepage missing {needle}")

    if errors:
        print("VALIDATION FAILED")
        for err in errors[:50]:
            print(" -", err)
        if len(errors) > 50:
            print(f" ... and {len(errors)-50} more")
        return 1
    print(f"VALIDATION OK ({len(html_files)} html files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
