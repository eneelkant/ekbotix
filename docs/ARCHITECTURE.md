# Ekbotix Architecture

## Two surfaces

1. **PHP application (repository root)** — front controller (`index.php`), portfolio pages, Email Verifier API. Requires PHP/Apache hosting.
2. **Static GitHub Pages site (`docs/`)** — Portfolio 4.0: typography-led professional resume, expertise, projects, architecture diagrams, insights blog, GitHub Store, contact. No PHP at runtime.

GitHub Pages URL: `https://eneelkant.github.io/ekbotix/`

## Static site layout

```text
docs/
  index.html
  about/ experience/ expertise/ projects/ architecture/ resume/
  store/ blog/ contact/
  store/<repo-slug>/
  projects/<case-slug>/
  blog/<article-slug>/
  assets/css|js|images|resume
  data/site.json|repositories.json|articles.json|projects.json|experience.json|expertise.json|diagrams.json|articles/*.md|diagrams/*.mmd
  sitemap.xml robots.txt 404.html .nojekyll
```

## Build pipeline

- `scripts/sync-github-repos/sync.py` — refresh public repo metadata into `docs/data/repositories.json` (no browser tokens).
- `scripts/build-site/build.py` — generate HTML from JSON + Markdown + Mermaid sources.
- `scripts/validate-site/validate.py` — required files + internal link checks.

Committed HTML under `docs/` is the deployable artifact so Pages never needs a private build secret for content generation.

## Design system

Portfolio 4.0: typography-led editorial layout, Apple-inspired system font stack (`-apple-system`, SF Pro where available), light monochrome foundation, restrained accents. Credibility comes from work, diagrams and writing — not a personal photograph or 3D avatar.

## Diagrams

Original Mermaid sources live in `docs/data/diagrams/`. They are rendered client-side via Mermaid ESM and linked from `/architecture/` plus related blog articles. These are original Ekbotix diagrams, not reproductions of third-party research slides.

## Security notes

- No GitHub PATs in client JavaScript.
- Store stats come from committed JSON (API refresh is build-time/offline).
- `/template/` remains read-only reference and is not referenced by Pages HTML/CSS/JS.
- Confidential research uploads stay outside the repo (`research/raw/`, local uploads) and must not be committed.
