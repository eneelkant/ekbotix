# Ekbotix Architecture

## Two surfaces

1. **PHP application (repository root)** — front controller (`index.php`), portfolio pages, Email Verifier API. Requires PHP/Apache hosting.
2. **Static GitHub Pages site (`docs/`)** — Portfolio 2.0 presentation: Home, About, Work, Store, Blog, Research, Contact. No PHP at runtime.

GitHub Pages URL: `https://eneelkant.github.io/ekbotix/`

## Static site layout

```text
docs/
  index.html
  about/ work/ store/ blog/ research/ contact/
  store/<repo-slug>/
  blog/<article-slug>/
  assets/css|js|images
  data/site.json|repositories.json|articles.json|projects.json|articles/*.md
  sitemap.xml robots.txt 404.html .nojekyll
```

## Build pipeline

- `scripts/sync-github-repos/sync.py` — refresh public repo metadata into `docs/data/repositories.json` (no browser tokens).
- `scripts/build-site/build.py` — generate HTML from JSON + Markdown.
- `scripts/validate-site/validate.py` — required files + internal link checks.

Committed HTML under `docs/` is the deployable artifact so Pages never needs a private build secret for content generation.

## Design system

Portfolio 3.0: monochrome editorial inspired by Neelkant’s studio portrait, Apple-inspired system font stack (`-apple-system`, SF Pro where available), restrained accents. Structure inspired by premium personal sites — not a copy of third-party branding or assets.

## 3D avatar

- Runtime: `docs/assets/js/avatar/avatar-scene.js` + `avatar-controller.js`
- Model: `docs/assets/models/neelkant-avatar.glb` (replaceable; morph targets `mouthOpen`, `eyeBlink`, `smile`)
- Identity textures from the real portrait under `docs/assets/images/profile/`
- Lazy-loaded near viewport; IntersectionObserver pauses work off-screen; reduced-motion respected

## Security notes

- No GitHub PATs in client JavaScript.
- Store stats come from committed JSON (API refresh is build-time/offline).
- `/template/` remains read-only reference and is not referenced by Pages HTML/CSS/JS.
