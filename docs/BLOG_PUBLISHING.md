# Blog publishing guide

1. Add a Markdown file under `docs/data/articles/` (approximately 1,000–1,500 words for long-form posts).
2. Register it in `docs/data/articles.json` with slug, title, subtitle, category, tags, dates, reading time, excerpt, and `file` name.
3. Run:

```bash
python3 scripts/build-site/build.py
python3 scripts/validate-site/validate.py
```

4. Commit the Markdown, JSON, and generated `docs/blog/<slug>/index.html` (plus sitemap).
5. Merge to `main` to publish via GitHub Pages.

## Rules

- Label demonstration content clearly when it is not an externally published paper.
- Do not invent client results, revenue, or testimonials.
- Keep categories aligned with `articles.json`.
