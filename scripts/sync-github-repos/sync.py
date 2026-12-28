#!/usr/bin/env python3
"""Refresh docs/data/repositories.json from the public GitHub API (no token required for public repos)."""

from __future__ import annotations

import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "data" / "repositories.json"
USER = "eneelkant"

CAT = {
    "salesforce-account-management-mcp": ("MCP Servers & Integrations", "AI & Agent Systems"),
    "email-validation-tool": ("Developer Tools", "Marketing Automation"),
    "66degrees-content-marketing": ("Marketing Automation", "AI & Agent Systems"),
    "pen-testing": ("Security & Testing", "MCP Servers & Integrations"),
    "event-off-page-seo-automation": ("SEO & Growth Automation", "AI & Agent Systems"),
    "android-game-lab": ("Experiments & Open Source", "Developer Tools"),
    "ekbotix": ("Developer Tools", "Experiments & Open Source"),
    "google-ads-claude-plugin": ("Marketing Automation", "MCP Servers & Integrations"),
    "linkedin-ads-manager-ai-plugin": ("Marketing Automation", "MCP Servers & Integrations"),
    "marketing-database-agent": ("CRM & MarTech", "AI & Agent Systems"),
    "66-deck-agent": ("AI & Agent Systems", "Developer Tools"),
    "ToonForge": ("Experiments & Open Source", "AI & Agent Systems"),
    "3d-cartoon-using-java-code": ("Experiments & Open Source", "Developer Tools"),
    "crypto-trading-mcp": ("MCP Servers & Integrations", "Experiments & Open Source"),
    "reacher-render-deploy": ("Developer Tools", "Marketing Automation"),
    "66degrees-gmail-template-builder": ("Marketing Automation", "Developer Tools"),
}

FEATURED = {
    "ekbotix",
    "salesforce-account-management-mcp",
    "email-validation-tool",
    "event-off-page-seo-automation",
    "pen-testing",
    "android-game-lab",
    "google-ads-claude-plugin",
    "linkedin-ads-manager-ai-plugin",
    "66degrees-content-marketing",
    "marketing-database-agent",
}


def main() -> None:
    existing = {}
    if OUT.exists():
        prev = json.loads(OUT.read_text(encoding="utf-8"))
        existing = {r["name"]: r for r in prev.get("repositories", [])}

    url = f"https://api.github.com/users/{USER}/repos?per_page=100&sort=updated"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "ekbotix-sync"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = json.load(resp)

    out = []
    for r in raw:
        if r.get("fork") or r.get("archived"):
            continue
        name = r["name"]
        cats = CAT.get(name, ("Experiments & Open Source",))
        prev = existing.get(name, {})
        item = {
            "slug": name.lower().replace("_", "-"),
            "name": name,
            "full_name": r["full_name"],
            "description": r.get("description") or prev.get("description") or "Open-source project by Neelkant E.",
            "summary": prev.get("summary") or r.get("description") or "Open-source project by Neelkant E.",
            "category": cats[0],
            "categories": list(cats),
            "language": r.get("language") or "Unknown",
            "topics": r.get("topics") or [],
            "tags": list(
                {
                    *(r.get("topics") or []),
                    *([r.get("language")] if r.get("language") else []),
                    cats[0],
                }
            ),
            "stars": r.get("stargazers_count", 0),
            "forks": r.get("forks_count", 0),
            "updated_at": r.get("updated_at"),
            "created_at": r.get("created_at"),
            "html_url": r.get("html_url"),
            "homepage": r.get("homepage") or "",
            "visibility": "public",
            "featured": name in FEATURED,
            "status": prev.get("status", "Open source"),
            "problem": prev.get("problem", "See repository README for the problem space this project addresses."),
            "capabilities": prev.get("capabilities", ["See README"]),
            "architecture": prev.get("architecture", "See repository documentation."),
            "install": prev.get("install", "Clone the repository and follow the README."),
            "usage": prev.get("usage", "Follow usage examples in the repository README."),
            "related": prev.get("related", []),
        }
        out.append(item)

    payload = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": url,
        "note": "Committed metadata fallback. Refresh with scripts/sync-github-repos/sync.py. Stats are not fabricated.",
        "repositories": sorted(out, key=lambda x: (not x["featured"], x["updated_at"] or ""), reverse=True),
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT} ({len(out)} repos)")


if __name__ == "__main__":
    main()
