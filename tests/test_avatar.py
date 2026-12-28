#!/usr/bin/env python3
"""Smoke tests for avatar markup and assets (not a substitute for browser WebGL checks)."""

from __future__ import annotations

import json
import sys
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DOCS), **kwargs)

    def log_message(self, *_args):
        return


def main() -> int:
    failed = 0
    for rel in [
        "assets/js/avatar/avatar-scene.js",
        "assets/js/avatar/avatar-controller.js",
        "assets/models/neelkant-avatar.glb",
        "assets/images/profile/neelkant-portrait.webp",
        "assets/images/profile/neelkant-avatar-poster.webp",
        "assets/images/profile/neelkant-original.webp",
        "assets/images/profile/neelkant-face-texture.webp",
    ]:
        p = DOCS / rel
        ok = p.exists() and p.stat().st_size > 100
        print(("PASS" if ok else "FAIL"), "asset", rel, p.stat().st_size if p.exists() else 0)
        if not ok:
            failed += 1

    home = (DOCS / "index.html").read_text(encoding="utf-8")
    for needle in [
        'id="avatar-mount"',
        "data-avatar-talk",
        "data-avatar-stop",
        "data-avatar-prompts",
        "Talk to my AI Avatar",
        "avatar-scene.js",
        "avatar-controller.js",
        "neelkant-avatar-poster.webp",
    ]:
        ok = needle in home
        print(("PASS" if ok else "FAIL"), "home", needle)
        if not ok:
            failed += 1

    # Dialogue keys present in controller
    ctrl = (DOCS / "assets/js/avatar/avatar-controller.js").read_text(encoding="utf-8")
    for key in ["welcome", "who", "build", "ai", "marketing", "github", "speechSynthesis"]:
        ok = key in ctrl
        print(("PASS" if ok else "FAIL"), "controller", key)
        if not ok:
            failed += 1

    scene = (DOCS / "assets/js/avatar/avatar-scene.js").read_text(encoding="utf-8")
    for key in ["GLTFLoader", "mouthOpen", "prefers-reduced-motion", "is-fallback", "neelkant-face-texture"]:
        ok = key in scene
        print(("PASS" if ok else "FAIL"), "scene", key)
        if not ok:
            failed += 1

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{port}"
    for path in ["/", "/assets/models/neelkant-avatar.glb", "/assets/js/avatar/avatar-scene.js"]:
        with urllib.request.urlopen(base + path, timeout=5) as resp:
            ok = resp.status == 200
            print(("PASS" if ok else "FAIL"), "http", path, resp.status)
            if not ok:
                failed += 1
    server.shutdown()
    print("failed=", failed)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
