#!/usr/bin/env python3
"""Validate the static docs/ site structure and internal links (Ekbotix 4.0)."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

DOCS = Path(__file__).resolve().parents[2] / "docs"
errors: list[str] = []

REQUIRED = [
    "index.html",
    "about/index.html",
    "experience/index.html",
    "expertise/index.html",
    "projects/index.html",
    "architecture/index.html",
    "resume/index.html",
    "store/index.html",
    "blog/index.html",
    "contact/index.html",
    "assets/css/site.css",
    "assets/js/site.js",
    "assets/images/favicon.svg",
    "assets/resume/neelkant-ekbote-resume.pdf",
    "data/repositories.json",
    "data/articles.json",
    "data/experience.json",
    "data/expertise.json",
    "data/diagrams.json",
    "data/projects.json",
    "sitemap.xml",
    "robots.txt",
    "404.html",
    ".nojekyll",
]

FORBIDDEN_PATHS = [
    "assets/js/avatar",
    "assets/models",
    "assets/images/profile",
]


def main() -> int:
    for rel in REQUIRED:
        if not (DOCS / rel).exists():
            errors.append(f"missing {rel}")

    for rel in FORBIDDEN_PATHS:
        if (DOCS / rel).exists():
            errors.append(f"forbidden path still present: {rel}")

    html_files = list(DOCS.rglob("*.html"))
    if len(html_files) < 20:
        errors.append(f"expected many HTML pages, found {len(html_files)}")

    href_re = re.compile(r'(?:href|src)="([^"]+)"')
    for path in html_files:
        text = path.read_text(encoding="utf-8", errors="ignore")
        if "template/" in text:
            errors.append(f"{path}: references template/")
        for needle in [
            "data-avatar",
            "avatar-scene.js",
            "neelkant-portrait",
            "Talk to My Avatar",
            "Talk to my AI Avatar",
        ]:
            if needle in text:
                errors.append(f"{path.relative_to(DOCS)}: contains avatar remnant '{needle}'")
        for match in href_re.findall(text):
            if match.startswith(("#", "mailto:", "http://", "https://", "data:", "javascript:")):
                continue
            target = (path.parent / unquote(match.split("?")[0].split("#")[0])).resolve()
            if not str(target).startswith(str(DOCS.resolve())):
                continue
            if not target.exists():
                errors.append(f"{path.relative_to(DOCS)} -> missing {match}")

    for slug in [
        "enterprise-ready-marketing-automation-architecture",
        "building-ai-agents-with-mcp",
        "marketing-attribution-ga4-gtm-crm",
        "modern-revenue-operations-architecture",
    ]:
        if not (DOCS / "blog" / slug / "index.html").exists():
            errors.append(f"missing blog article {slug}")

    home = (DOCS / "index.html").read_text(encoding="utf-8", errors="ignore")
    for needle in ["Engineering Marketing Intelligence", "Explore Experience", "View Technical Insights"]:
        if needle not in home:
            errors.append(f"homepage missing {needle}")

    if errors:
        print("VALIDATION FAILED")
        for err in errors[:80]:
            print(" -", err)
        if len(errors) > 80:
            print(f" ... and {len(errors)-80} more")
        return 1
    print(f"VALIDATION OK ({len(html_files)} html files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
