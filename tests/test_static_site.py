#!/usr/bin/env python3
"""Functional checks for the static docs/ site."""

from __future__ import annotations

import json
import re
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

    def check(path: str, must_include: list[str] | None = None):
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
        print(("PASS" if ok else "FAIL"), status, path)
        if not ok:
            failed += 1

    check("/", ["Ekbotix", "Explore GitHub Store"])
    check("/about/", ["Professional story"])
    check("/work/", ["Selected projects"])
    check("/store/", ["Ekbotix Store", "data-store"])
    check("/blog/", ["Insights on automation"])
    check("/research/", ["Experiments"])
    check("/contact/", ["Let's connect"])
    check("/assets/css/site.css", ["--accent"])
    check("/assets/js/site.js", ["data-store"])

    repos = json.loads((DOCS / "data" / "repositories.json").read_text())["repositories"]
    for repo in repos[:5]:
        check(f"/store/{repo['slug']}/", [repo["name"]])

    articles = json.loads((DOCS / "data" / "articles.json").read_text())["articles"]
    for article in articles:
        check(f"/blog/{article['slug']}/", [article["title"], "Table of contents"])

    # Filter markup present
    status, store = get(base + "/store/")
    if 'id="store-category"' not in store or 'id="store-language"' not in store:
        print("FAIL store filters missing")
        failed += 1
    else:
        print("PASS store filters present")

    server.shutdown()
    print("failed=", failed)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
