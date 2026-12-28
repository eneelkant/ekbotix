# Blog publishing guide

1. Add a Markdown file under `docs/data/articles/` (approximately 1,500–2,500 words for substantial technical guides).
2. Register it in `docs/data/articles.json` with slug, title, subtitle, category, tags, dates, reading time, excerpt, and `file` name.
3. Optionally map the slug to a Mermaid diagram id in `scripts/build-site/build.py` (`ARTICLE_DIAGRAMS`).
4. Run:

```bash
python3 scripts/build-site/build.py
python3 scripts/validate-site/validate.py
python3 tests/test_static_site.py
```

5. Commit the Markdown, JSON, generated `docs/blog/<slug>/index.html`, and sitemap.
6. Merge to `main` to publish via GitHub Pages.

## Rules

- Write from consulting practice: architecture, trade-offs, governance and operational risks.
- Do not invent client results, revenue, or testimonials.
- Do not republish proprietary research (including Gartner) text, diagrams or screenshots.
- Keep categories aligned with `articles.json`.
- Label LinkedIn-stated metrics as pending verification when used.
