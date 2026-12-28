#!/usr/bin/env python3
"""Functional checks for the static docs/ site (Ekbotix 4.0)."""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DOCS), **kwargs)

    def log_message(self, format, *args):  # noqa: A003
        return


def get(url: str) -> tuple[int, str]:
    with urllib.request.urlopen(url, timeout=5) as resp:
        return resp.status, resp.read().decode("utf-8", "ignore")


def main() -> int:
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{port}"
    failed = 0

    def check(path: str, must_include: list[str] | None = None, must_exclude: list[str] | None = None):
        nonlocal failed
        try:
            status, body = get(base + path)
        except urllib.error.URLError as exc:
            print("FAIL", path, exc)
            failed += 1
            return
        ok = status == 200
        if must_include:
            ok = ok and all(s in body for s in must_include)
        if must_exclude:
            ok = ok and all(s not in body for s in must_exclude)
        print(("PASS" if ok else "FAIL"), status, path)
        if not ok:
            failed += 1

    check(
        "/",
        must_include=["Ekbotix", "Engineering Marketing Intelligence", "Explore Experience"],
        must_exclude=["data-avatar-talk", "avatar-scene", "neelkant-portrait", "Talk to My Avatar"],
    )
    check("/about/", ["Professional story"], ["portrait-inline", "neelkant-portrait"])
    check("/experience/", ["Online professional resume", "66degrees", "JoVE"])
    check("/expertise/", ["Consulting domains", "Marketing Automation Architecture"])
    check("/projects/", ["Case studies"])
    check("/architecture/", ["Original reference diagrams", "mermaid"])
    check("/resume/", ["Download PDF", "Executive summary"])
    check("/store/", ["Ekbotix Store", "data-store"])
    check("/blog/", ["Technical writing", "data-blog"])
    check("/contact/", ["Let's connect", "LinkedIn"])
    check("/assets/css/site.css", ["--accent"])
    check("/assets/js/site.js", ["data-store"])
    check("/assets/resume/neelkant-ekbote-resume.pdf")

    # Portrait / avatar assets must be gone
    for gone in [
        "/assets/images/profile/neelkant-portrait.webp",
        "/assets/js/avatar/avatar-scene.js",
        "/assets/models/neelkant-avatar.glb",
    ]:
        try:
            status, _ = get(base + gone)
            print("FAIL asset still present", gone, status)
            failed += 1
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                print("PASS missing", gone)
            else:
                print("FAIL unexpected", gone, exc.code)
                failed += 1
        except urllib.error.URLError as exc:
            print("FAIL", gone, exc)
            failed += 1

    repos = json.loads((DOCS / "data" / "repositories.json").read_text())["repositories"]
    for repo in repos[:5]:
        check(f"/store/{repo['slug']}/", [repo["name"]])

    cases = json.loads((DOCS / "data" / "projects.json").read_text()).get("cases") or []
    for case in cases:
        # Titles may contain & which is HTML-escaped in output
        needle = case["title"].split("&")[0].strip() or case["slug"]
        check(f"/projects/{case['slug']}/", [needle])

    articles = json.loads((DOCS / "data" / "articles.json").read_text())["articles"]
    for article in articles:
        check(f"/blog/{article['slug']}/", [article["title"], "Table of contents"])

    status, store = get(base + "/store/")
    if 'id="store-category"' not in store or 'id="store-language"' not in store:
        print("FAIL store filters missing")
        failed += 1
    else:
        print("PASS store filters present")

    # Source tree checks
    if (DOCS / "assets" / "js" / "avatar").exists():
        print("FAIL avatar js directory still exists")
        failed += 1
    else:
        print("PASS no avatar js directory")
    if (DOCS / "assets" / "images" / "profile").exists():
        print("FAIL profile images directory still exists")
        failed += 1
    else:
        print("PASS no profile images directory")

    server.shutdown()
    print("failed=", failed)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
