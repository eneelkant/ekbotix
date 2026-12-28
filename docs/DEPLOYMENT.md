# Deployment

## GitHub Pages

1. Repository Settings → Pages → Source: **GitHub Actions**.
2. Workflow: `.github/workflows/pages.yml`.
3. Deploys the `docs/` directory on pushes to `main` that touch `docs/**`, `scripts/**`, or the workflow.
4. Manual run: Actions → Deploy GitHub Pages → Run workflow.

Live URL: https://eneelkant.github.io/ekbotix/

Key 4.0 routes: `/experience/`, `/resume/`, `/expertise/`, `/projects/`, `/architecture/`, `/blog/`, `/store/`.
Portrait and 3D avatar assets must not be reintroduced.

## Local static preview

```bash
python3 scripts/build-site/build.py
python3 scripts/validate-site/validate.py
python3 -m http.server 8765 --directory docs
```

Note: local preview is at `/` while production is under `/ekbotix/`. Links are relative, so nested routes work in both modes.

## Refresh repository catalogue

```bash
python3 scripts/sync-github-repos/sync.py
python3 scripts/build-site/build.py
```

## PHP application

Unaffected by Pages deploys. See root `README.md` for `php -S 0.0.0.0:8080 router-dev.php`.
