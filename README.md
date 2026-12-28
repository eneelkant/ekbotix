# Ekbotix

Personal professional portfolio for **Neelkant E.** — **AI & Marketing Automation Specialist**.

> Building intelligent systems that turn repetitive work into automated workflows.

**Live GitHub Pages:** https://eneelkant.github.io/ekbotix/

Ekbotix is a personal technology/product brand — not a marketing agency site.

## Website overview (Portfolio 3.0)

Static site under `docs/` (GitHub Pages):

| Route | Purpose |
|-------|---------|
| `/` | Homepage — 3D speaking avatar, Apple-inspired type, featured work |
| `/about/` | Professional story with portrait |
| `/work/` | Selected projects |
| `/store/` | GitHub Store catalogue with search/filter/sort |
| `/store/<repo>/` | Repository detail pages |
| `/blog/` | Blog index with search/categories |
| `/blog/<slug>/` | Five demonstration technical articles |
| `/research/` | Experiments & MCP research |
| `/contact/` | Contact / GitHub channels |

### 3D speaking avatar

- Three.js scene + replaceable `docs/assets/models/neelkant-avatar.glb`
- Portrait-driven face texture from `docs/assets/images/profile/`
- Web Speech API dialogue + approximate lip-sync
- 2D poster fallback when WebGL is unavailable
- See `docs/assets/models/README.md`

## Technology stack

- **Pages:** static HTML/CSS/JS generated from JSON + Markdown (`scripts/build-site/`)
- **PHP app (optional hosting):** PHP 8 front controller, Email Verifier product
- **CI/CD:** GitHub Actions → GitHub Pages (`docs/`)

## Architecture

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

```text
index.php + app/ + pages/ + products/   → PHP application
docs/                                   → GitHub Pages static site
scripts/build-site|sync-github-repos|validate-site
template/                               → READ-ONLY Fluxi reference
```

## Local development

### Static site

```bash
python3 scripts/sync-github-repos/sync.py   # optional refresh
python3 scripts/build-site/build.py
python3 scripts/validate-site/validate.py
python3 -m http.server 8765 --directory docs
```

### PHP application

```bash
php -S 0.0.0.0:8080 router-dev.php
```

## GitHub repository sync

```bash
python3 scripts/sync-github-repos/sync.py
python3 scripts/build-site/build.py
```

Metadata is committed to `docs/data/repositories.json` so the site never depends on a live browser API call or exposed token.

## Blog publishing

See [docs/BLOG_PUBLISHING.md](docs/BLOG_PUBLISHING.md).

## GitHub Pages deployment

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

Settings → Pages → **GitHub Actions**. Workflow deploys `docs/` on relevant `main` pushes and supports `workflow_dispatch`.

## Testing

```bash
python3 scripts/validate-site/validate.py
python3 tests/test_static_site.py
find . -name '*.php' -not -path './template/*' -print0 | xargs -0 -n1 php -l
php products/email-verifier/tests/run-tests.php
```

## SEO

Unique titles/descriptions, canonical URLs for `https://eneelkant.github.io/ekbotix/…`, Open Graph tags, `docs/sitemap.xml`, `docs/robots.txt`, Article/Person JSON-LD where applicable.

## Troubleshooting

- **Nested route 404 on refresh:** ensure `.nojekyll` exists and Pages uses Actions/`docs`.
- **Broken assets on Pages:** rebuild so relative paths match page depth; do not hardcode `/assets/...` from nested pages.
- **Store stats stale:** run the sync script and rebuild.
- **PHP contact/API:** not available on GitHub Pages; needs PHP hosting.

## License

Apache-2.0 (repository root). Fluxi template remains third-party reference under `/template/`. Email Verifier is an independent PHP implementation; see `docs/REACHER-LICENSE.md`.
