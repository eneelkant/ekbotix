# Ekbotix

Personal professional portfolio for **Neelkant E.** — **Senior Marketing Automation Specialist | MarTech Architect | CRM & AI Automation Consultant**.

> Engineering Marketing Intelligence. Automating Growth.

**Live GitHub Pages:** https://eneelkant.github.io/ekbotix/

Ekbotix is a personal technology/product brand — not a marketing agency site.

## Website overview (Portfolio 4.0)

Static site under `docs/` (GitHub Pages):

| Route | Purpose |
|-------|---------|
| `/` | Typography-led professional homepage |
| `/about/` | Professional story (no portrait) |
| `/experience/` | Online resume & career timeline |
| `/resume/` | Printable resume + PDF download |
| `/expertise/` | Consulting domains |
| `/projects/` | Case studies |
| `/architecture/` | Original Mermaid architecture diagrams |
| `/store/` | GitHub Store catalogue with search/filter/sort |
| `/blog/` | Technical insights |
| `/contact/` | LinkedIn / GitHub channels |

Portrait imagery and the previous 3D speaking avatar have been removed.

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
research/                               → Internal analysis (no confidential PDFs)
template/                               → READ-ONLY Fluxi reference
```

## Local development

### Static site

```bash
python3 scripts/sync-github-repos/sync.py   # optional refresh
python3 scripts/build-site/build.py
python3 scripts/validate-site/validate.py
python3 tests/test_static_site.py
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

## Tests

```bash
find . -name '*.php' -not -path './template/*' -print0 | xargs -0 -n1 php -l
php products/email-verifier/tests/run-tests.php
python3 scripts/validate-site/validate.py
python3 tests/test_static_site.py
```

## Hard rules

1. `/template/` is **READ-ONLY reference**. Never modify it.
2. Root entry point is `/index.php` (no `index.html` redirect for PHP hosting).
3. Do not invent employers, dates, or metrics — use `[VERIFY]` / `[VERIFY METRIC]`.
4. Do not claim official Reacher status for the Email Verifier.
5. Never commit secrets or confidential Gartner PDFs/PPTX.
