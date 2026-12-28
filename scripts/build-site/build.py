#!/usr/bin/env python3
"""Build the Ekbotix 4.0 static GitHub Pages site under docs/."""

from __future__ import annotations

import html
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
DATA = DOCS / "data"


def load_json(name: str):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


SITE = load_json("site.json")
REPOS = load_json("repositories.json")
ARTICLES = load_json("articles.json")
PROJECTS = load_json("projects.json")
EXPERIENCE = load_json("experience.json")
EXPERTISE = load_json("expertise.json")
DIAGRAMS = load_json("diagrams.json")


def e(text: str | None) -> str:
    return html.escape(text or "", quote=True)


def depth_prefix(path: str) -> str:
    parts = [p for p in path.strip("/").split("/") if p]
    return "" if not parts else "../" * len(parts)


def abs_url(path: str) -> str:
    base = SITE["base_path"].rstrip("/")
    if path == "/" or path == "":
        return f"{SITE['canonical_origin']}{base}/"
    return f"{SITE['canonical_origin']}{base}/{path.lstrip('/')}"


def href(path: str, page_path: str = "") -> str:
    if path.startswith("http"):
        return path
    depth = depth_prefix(page_path)
    if path == "/":
        return f"{depth}index.html" if depth else "./"
    clean = path.strip("/")
    if "." in clean.split("/")[-1]:
        return f"{depth}{clean}"
    return f"{depth}{clean}/"


def md_inline(text: str) -> str:
    text = e(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"`(.+?)`", r"<code>\1</code>", text)
    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^)]+)\)",
        r'<a href="\2" rel="noopener noreferrer" target="_blank">\1</a>',
        text,
    )
    return text


def render_markdown(md: str) -> tuple[str, list[tuple[str, str]]]:
    lines = md.splitlines()
    out: list[str] = []
    toc: list[tuple[str, str]] = []
    in_ul = False
    in_ol = False
    in_code = False
    code_lang = ""
    code_buf: list[str] = []
    para: list[str] = []

    def flush_para():
        nonlocal para
        if para:
            out.append("<p>" + md_inline(" ".join(para)) + "</p>")
            para = []

    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    def flush_code():
        nonlocal in_code, code_lang, code_buf
        raw = "\n".join(code_buf)
        if code_lang == "mermaid":
            out.append(f'<div class="diagram-card"><pre class="mermaid">{e(raw)}</pre></div>')
        else:
            out.append(f"<pre><code>{e(raw)}</code></pre>")
        in_code = False
        code_lang = ""
        code_buf = []

    for raw in lines:
        line = raw.rstrip("\n")
        if in_code:
            if line.strip().startswith("```"):
                flush_code()
            else:
                code_buf.append(line)
            continue
        if line.strip().startswith("```"):
            flush_para()
            close_lists()
            in_code = True
            code_lang = line.strip()[3:].strip().lower()
            code_buf = []
            continue
        if not line.strip():
            flush_para()
            close_lists()
            continue
        if line.startswith("## "):
            flush_para()
            close_lists()
            title = line[3:].strip()
            slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
            toc.append((slug, title))
            out.append(f'<h2 id="{e(slug)}">{e(title)}</h2>')
            continue
        if line.startswith("### "):
            flush_para()
            close_lists()
            title = line[4:].strip()
            slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
            out.append(f'<h3 id="{e(slug)}">{e(title)}</h3>')
            continue
        if line.startswith("---"):
            flush_para()
            close_lists()
            out.append("<hr>")
            continue
        m = re.match(r"^(\d+)\.\s+(.*)$", line)
        if m:
            flush_para()
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            out.append(f"<li>{md_inline(m.group(2))}</li>")
            continue
        if line.startswith("- "):
            flush_para()
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{md_inline(line[2:])}</li>")
            continue
        close_lists()
        para.append(line.strip())
    flush_para()
    close_lists()
    if in_code:
        flush_code()
    return "\n".join(out), toc


def mermaid_scripts() -> str:
    return """
  <script type="module">
    import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';
    mermaid.initialize({ startOnLoad: true, theme: 'neutral', securityLevel: 'strict' });
  </script>
"""


def layout(
    title: str,
    description: str,
    path: str,
    body: str,
    *,
    og_type: str = "website",
    extra_head: str = "",
    extra_scripts: str = "",
    schema: dict | None = None,
) -> str:
    depth = depth_prefix(path)
    page_title = title if title.endswith("Ekbotix") else f"{title} | Ekbotix"
    if path in ("", "/"):
        canonical = abs_url("/")
    else:
        clean = path if path.endswith("/") else path + "/"
        canonical = abs_url(clean)
    og_image = abs_url("/assets/images/favicon.svg")
    nav_html = []
    for item in SITE["nav"]:
        current = item["href"].rstrip("/") == ("/" + path.strip("/")).rstrip("/") or (
            item["href"] == "/" and path in ("", "/")
        )
        aria = ' aria-current="page"' if current else ""
        nav_html.append(
            f'<a href="{e(href(item["href"], path))}"{aria}>{e(item["label"])}</a>'
        )
    nav_html.append(
        f'<a class="nav-github" href="{e(SITE["github"])}" rel="noopener noreferrer" target="_blank">GitHub ↗</a>'
    )
    schema_tag = ""
    if schema:
        schema_tag = f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>'
    breadcrumb = None
    if path not in ("", "/"):
        crumbs = [{"@type": "ListItem", "position": 1, "name": "Home", "item": abs_url("/")}]
        parts = [p for p in path.strip("/").split("/") if p]
        acc = []
        for i, part in enumerate(parts, start=2):
            acc.append(part)
            crumbs.append(
                {
                    "@type": "ListItem",
                    "position": i,
                    "name": part.replace("-", " ").title(),
                    "item": abs_url("/".join(acc) + "/"),
                }
            )
        breadcrumb = {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": crumbs,
        }
    if breadcrumb:
        schema_tag += f'<script type="application/ld+json">{json.dumps(breadcrumb, ensure_ascii=False)}</script>'
    footer_nav = "".join(
        f'<a href="{e(href(i["href"], path))}">{e(i["label"])}</a>' for i in SITE["nav"]
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(page_title)}</title>
  <meta name="description" content="{e(description)}">
  <link rel="canonical" href="{e(canonical)}">
  <meta property="og:title" content="{e(page_title)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:type" content="{e(og_type)}">
  <meta property="og:url" content="{e(canonical)}">
  <meta property="og:image" content="{e(og_image)}">
  <meta property="og:site_name" content="Ekbotix">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{e(page_title)}">
  <meta name="twitter:description" content="{e(description)}">
  <meta name="twitter:image" content="{e(og_image)}">
  <link rel="icon" href="{depth}assets/images/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{depth}assets/css/site.css">
  {extra_head}
  {schema_tag}
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header">
    <div class="container nav-wrap">
      <a class="brand" href="{e(href('/', path))}" aria-label="Ekbotix home"><span class="brand-mark">E<span>.</span></span> Ekbotix</a>
      <button class="menu-toggle" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="site-nav"><span></span><span></span><span></span></button>
      <nav class="nav-links" id="site-nav" aria-label="Primary">{''.join(nav_html)}</nav>
    </div>
  </header>
  <main id="main">
  {body}
  </main>
  <footer class="site-footer">
    <div class="container footer-grid">
      <div>
        <a class="brand" href="{e(href('/', path))}"><span class="brand-mark">E<span>.</span></span> Ekbotix</a>
        <p style="margin-top:0.75rem">{e(SITE['person'])} — {e(SITE['title'])}. {e(SITE['tagline'])}</p>
      </div>
      <div><h3>Explore</h3>{footer_nav}</div>
      <div>
        <h3>Elsewhere</h3>
        <a href="{e(SITE['github'])}" rel="noopener noreferrer" target="_blank">GitHub profile</a>
        <a href="{e(SITE.get('linkedin', '#'))}" rel="noopener noreferrer" target="_blank">LinkedIn</a>
        <a href="{e(href('/store/', path))}">GitHub Store</a>
        <a href="{e(href('/resume/', path))}">Resume</a>
      </div>
    </div>
    <div class="container footer-bottom">
      <span>© <span id="year"></span> Ekbotix · {e(SITE['person'])}</span>
      <span>{e(SITE.get('location', ''))}</span>
    </div>
  </footer>
  <script defer src="{depth}assets/js/site.js"></script>
  {extra_scripts}
</body>
</html>
"""


def write_page(rel_dir: str, html_doc: str):
    if rel_dir in ("", "."):
        path = DOCS / "index.html"
    else:
        path = DOCS / rel_dir / "index.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html_doc, encoding="utf-8")
    print("wrote", path.relative_to(ROOT))


def article_by_slug(slug: str):
    return next((a for a in ARTICLES["articles"] if a["slug"] == slug), None)


def diagram_block(diagram_id: str, page_path: str = "") -> str:
    d = next((x for x in DIAGRAMS["diagrams"] if x["id"] == diagram_id), None)
    if not d:
        return ""
    mmd = (DATA / "diagrams" / d["file"]).read_text(encoding="utf-8")
    return f"""
    <div class="diagram-card" id="{e(d['id'])}">
      <h3>{e(d['title'])}</h3>
      <p>{e(d['summary'])}</p>
      <pre class="mermaid" role="img" aria-label="{e(d['title'])}: {e(d['summary'])}">{e(mmd)}</pre>
      <p style="margin:0.75rem 0 0;font-size:0.85rem"><a href="{e(href('/architecture/#' + d['id'], page_path))}">Open in Architecture library</a>
      · <a href="{e(href('/data/diagrams/' + d['file'], page_path))}" download>Download Mermaid source</a></p>
    </div>"""


def build_home():
    featured = [r for r in REPOS["repositories"] if r.get("featured")][:6]
    articles = ARTICLES["articles"][:3]
    roles = EXPERIENCE["roles"][:3]
    cases = PROJECTS.get("cases", [])[:3]
    cards = []
    for r in featured:
        cards.append(
            f"""<article class="card">
          <div class="card-meta"><span class="pill">{e(r['category'])}</span><span class="pill pill-muted">{e(r['language'])}</span></div>
          <h3><a href="{e(href('/store/' + r['slug'] + '/', ''))}">{e(r['name'])}</a></h3>
          <p>{e(r['summary'])}</p>
          <div class="card-stats"><span>★ {r['stars']}</span><span>Forks {r['forks']}</span><span>Updated {e((r.get('updated_at') or '')[:10])}</span></div>
        </article>"""
        )
    article_cards = []
    for a in articles:
        article_cards.append(
            f"""<article class="card">
          <div class="card-meta"><span class="pill">{e(a['category'])}</span></div>
          <h3><a href="{e(href('/blog/' + a['slug'] + '/', ''))}">{e(a['title'])}</a></h3>
          <p>{e(a['excerpt'])}</p>
          <div class="card-stats"><span>{e(a['published'])}</span><span>{a['reading_minutes']} min</span></div>
        </article>"""
        )
    role_cards = []
    for r in roles:
        role_cards.append(
            f"""<article class="card">
          <div class="card-meta"><span class="pill">{e(r['period'])}</span></div>
          <h3>{e(r['title'])}</h3>
          <p><strong>{e(r['company'])}</strong> · {e(r.get('location', ''))}</p>
          <p>{e(r['overview'])}</p>
        </article>"""
        )
    case_cards = []
    for c in cases:
        case_cards.append(
            f"""<article class="card">
          <div class="card-meta"><span class="pill">{e(c['company'])}</span></div>
          <h3><a href="{e(href('/projects/' + c['slug'] + '/', ''))}">{e(c['title'])}</a></h3>
          <p>{e(c['problem'])}</p>
        </article>"""
        )
    domains = "".join(
        f"""<article class="card"><h3><a href="{e(href('/expertise/#' + d['slug'], ''))}">{e(d['title'])}</a></h3><p>{e(d['overview'])}</p></article>"""
        for d in EXPERTISE["domains"]
    )
    evo_steps = [
        "Digital Marketing",
        "Marketing Automation",
        "CRM & MarTech",
        "Data & Analytics",
        "AI Automation",
        "AI Agents & MCP",
    ]
    evo = []
    for i, step in enumerate(evo_steps):
        evo.append(f"<li>{e(step)}</li>")
        if i < len(evo_steps) - 1:
            evo.append('<li aria-hidden="true">→</li>')
    specs = " · ".join(
        [
            "Marketing Automation",
            "CRM Architecture",
            "MarTech",
            "Revenue Operations",
            "AI Agents",
            "MCP",
        ]
    )
    body = f"""
    <section class="hero" aria-label="Introduction">
      <div class="hero-inner">
        <div class="hero-brand">Ekbotix · {e(SITE['person'])}</div>
        <h1>{e(SITE['tagline'])}</h1>
        <p class="hero-roles">{e(specs)}</p>
        <p class="hero-lead">{e(SITE['description'])}</p>
        <div class="btn-row">
          <a class="btn btn-primary" href="{e(href('/experience/', ''))}">Explore Experience</a>
          <a class="btn btn-accent" href="{e(href('/blog/', ''))}">View Technical Insights</a>
          <a class="btn btn-secondary" href="{e(href('/store/', ''))}">Explore GitHub Projects</a>
        </div>
        <div class="scroll-hint" aria-hidden="true"><span></span> Scroll</div>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <p class="section-kicker">Professional introduction</p>
        <h2>Systems that connect strategy, CRM, data and automation</h2>
        <p>{e(EXPERIENCE['summary'])}</p>
        <p style="font-size:0.9rem">Experience duration (LinkedIn): {e(EXPERIENCE.get('total_experience',''))} · Source: <a href="{e(EXPERIENCE['linkedin'])}" rel="noopener noreferrer" target="_blank">LinkedIn</a></p>
        <ul class="evolution">{''.join(evo)}</ul>
      </div>
    </section>
    <section class="section" style="padding-top:0">
      <div class="container">
        <p class="section-kicker">Experience highlights</p>
        <h2>Recent roles</h2>
        <div class="card-grid" style="margin-top:1.25rem">{''.join(role_cards)}</div>
        <div class="btn-row"><a class="btn btn-secondary" href="{e(href('/experience/', ''))}">Full experience</a>
        <a class="btn btn-secondary" href="{e(href('/resume/', ''))}">Download resume</a></div>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <p class="section-kicker">Core expertise</p>
        <h2>Consulting domains</h2>
        <div class="card-grid" style="margin-top:1.25rem">{domains}</div>
      </div>
    </section>
    <section class="section" style="padding-top:0">
      <div class="container">
        <p class="section-kicker">Selected projects</p>
        <h2>Case studies from verified work</h2>
        <div class="card-grid" style="margin-top:1.25rem">{''.join(case_cards)}</div>
        <div class="btn-row"><a class="btn btn-secondary" href="{e(href('/projects/', ''))}">All projects</a></div>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <p class="section-kicker">Architecture &amp; engineering</p>
        <h2>Original reference diagrams</h2>
        <p>Eight maintainable Mermaid diagrams covering automation, ICP scoring, intent, AI context, CRM sync, lifecycle, RevOps and attribution.</p>
        {diagram_block('01-enterprise-marketing-automation', '')}
        <div class="btn-row"><a class="btn btn-primary" href="{e(href('/architecture/', ''))}">Architecture library</a></div>
      </div>
    </section>
    <section class="section" style="padding-top:0">
      <div class="container">
        <p class="section-kicker">Featured technical articles</p>
        <h2>Insights from implementation</h2>
        <div class="card-grid" style="margin-top:1.25rem">{''.join(article_cards)}</div>
        <div class="btn-row"><a class="btn btn-secondary" href="{e(href('/blog/', ''))}">All insights</a></div>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <p class="section-kicker">Professional timeline</p>
        <h2>Career progression</h2>
        <div class="timeline" style="margin-top:1.25rem">
          {''.join(f"<article><p class='period'>{e(r['period'])}</p><h3>{e(r['title'])}</h3><p>{e(r['company'])} — {e(r['overview'])}</p></article>" for r in EXPERIENCE['roles'])}
        </div>
      </div>
    </section>
    <section class="section" style="padding-top:0">
      <div class="container">
        <p class="section-kicker">GitHub Store</p>
        <h2>Open tools and MCP projects</h2>
        <p>Browse public repositories — MCP servers, marketing automation, SEO tooling and experiments.</p>
        <div class="card-grid" style="margin-top:1.25rem">{''.join(cards)}</div>
        <div class="btn-row"><a class="btn btn-primary" href="{e(href('/store/', ''))}">Open the Store</a></div>
      </div>
    </section>
    <section class="cta-band">
      <div class="container">
        <h2>Let's build accountable marketing systems</h2>
        <p>Experience, architecture and open tooling — without invented metrics.</p>
        <div class="btn-row" style="justify-content:center">
          <a class="btn btn-primary" href="{e(href('/contact/', ''))}">Contact</a>
          <a class="btn btn-secondary" href="{e(SITE['linkedin'])}" target="_blank" rel="noopener noreferrer">LinkedIn</a>
          <a class="btn btn-secondary" href="{e(SITE['github'])}" target="_blank" rel="noopener noreferrer">GitHub</a>
        </div>
      </div>
    </section>
    """
    schema = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": SITE["person_full"],
        "jobTitle": SITE["title"],
        "url": abs_url("/"),
        "sameAs": [SITE["github"], SITE["linkedin"]],
        "address": {"@type": "PostalAddress", "addressLocality": SITE.get("location", "")},
    }
    write_page(
        "",
        layout(
            f"{SITE['person']} — {SITE['title']}",
            SITE["description"],
            "",
            body,
            schema=schema,
            extra_scripts=mermaid_scripts(),
        ),
    )


def build_about():
    body = f"""
    <section class="page-hero"><div class="container">
      <p class="section-kicker">About</p>
      <h1>Professional story</h1>
      <p class="hero-lead">{e(SITE['tagline'])}</p>
    </div></section>
    <section class="section" style="padding-top:0"><div class="container">
      <div class="prose">
        <p>{e(EXPERIENCE['summary'])}</p>
        <h2>Positioning</h2>
        <p>{e(SITE['title'])}. The practice connects marketing strategy, CRM systems, data and automation engineering so lead capture, qualification, routing, campaigns and reporting stay operable under growth.</p>
        <h2>Career evolution</h2>
        <p>Digital Marketing → Marketing Automation → CRM &amp; MarTech → Data &amp; Analytics → AI Automation → AI Agents &amp; MCP Engineering.</p>
        <h2>Philosophy</h2>
        <p>Useful automation is constrained: clear ownership, measurable operational improvement, and honest uncertainty. Unknown is better than a false “safe.” Products should be inspectable — which is why Ekbotix ships code, not only slides.</p>
        <h2>Education</h2>
        <ul>{''.join(f"<li>{e(ed['degree'])}, {e(ed['school'])} ({e(ed['period'])})</li>" for ed in EXPERIENCE.get('education', []))}</ul>
        <h2>Certifications</h2>
        <ul>{''.join(f"<li><a href='{e(c.get('url','#'))}' rel='noopener noreferrer' target='_blank'>{e(c['name'])}</a> — {e(c['issuer'])} ({e(c.get('issued',''))})</li>" for c in EXPERIENCE.get('certifications', []))}</ul>
        <div class="note">Employers, dates and metrics follow the public LinkedIn profile and verified project evidence. Unverified claims are omitted or marked for verification rather than invented. This site does not display a personal photograph or 3D avatar.</div>
        <div class="btn-row">
          <a class="btn btn-primary" href="{e(href('/experience/', 'about/'))}">Experience</a>
          <a class="btn btn-secondary" href="{e(href('/resume/', 'about/'))}">Resume</a>
          <a class="btn btn-secondary" href="{e(SITE['linkedin'])}" target="_blank" rel="noopener noreferrer">LinkedIn</a>
        </div>
      </div>
    </div></section>
    """
    write_page("about", layout("About", "About Neelkant E. and the Ekbotix practice.", "about/", body))


def build_experience():
    roles_html = []
    for r in EXPERIENCE["roles"]:
        techs = "".join(f"<span class='tag'>{e(t)}</span>" for t in r.get("technologies") or [])
        resp = "".join(f"<li>{e(x)}</li>" for x in r.get("responsibilities") or [])
        outs = "".join(f"<li>{e(x)}</li>" for x in r.get("outcomes") or [])
        projs = "".join(f"<li>{e(x)}</li>" for x in r.get("projects") or [])
        roles_html.append(
            f"""
        <article class="role-card" id="{e(re.sub(r'[^a-z0-9]+', '-', r['company'].lower()).strip('-'))}">
          <p class="period">{e(r['period'])} · {e(r.get('location',''))}</p>
          <h2>{e(r['title'])}</h2>
          <p class="role-meta">{e(r['company'])}</p>
          <p>{e(r['overview'])}</p>
          <h3>Responsibilities</h3><ul>{resp}</ul>
          <h3>Platforms &amp; technologies</h3><div class="tags">{techs}</div>
          <h3>Projects</h3><ul>{projs}</ul>
          <h3>Outcomes</h3><ul>{outs}</ul>
        </article>"""
        )
    timeline = "".join(
        f"<article><p class='period'>{e(r['period'])}</p><h3>{e(r['title'])}</h3><p>{e(r['company'])}</p><p>{e('; '.join((r.get('projects') or [])[:3]))}</p></article>"
        for r in EXPERIENCE["roles"]
    )
    body = f"""
    <section class="page-hero"><div class="container">
      <p class="section-kicker">Experience</p>
      <h1>Online professional resume</h1>
      <p class="hero-lead">{e(EXPERIENCE['summary'])}</p>
      <p style="font-size:0.9rem">Source of truth: <a href="{e(EXPERIENCE['linkedin'])}" rel="noopener noreferrer" target="_blank">LinkedIn</a> · {e(EXPERIENCE.get('total_experience',''))}</p>
      <div class="btn-row"><a class="btn btn-primary" href="{e(href('/resume/', 'experience/'))}">Printable / PDF resume</a></div>
    </div></section>
    <section class="section" style="padding-top:0"><div class="container">
      <p class="section-kicker">Career timeline</p>
      <h2>Progression</h2>
      <div class="timeline" style="margin-top:1.25rem">{timeline}</div>
    </div></section>
    <section class="section"><div class="container">
      <p class="section-kicker">Roles</p>
      <h2>Detailed employment history</h2>
      {''.join(roles_html)}
    </div></section>
    """
    write_page(
        "experience",
        layout(
            "Experience",
            "Professional experience for Neelkant E. — marketing automation, CRM, MarTech and AI automation.",
            "experience/",
            body,
        ),
    )


def build_expertise():
    blocks = []
    for d in EXPERTISE["domains"]:
        problems = "".join(f"<li>{e(p)}</li>" for p in d.get("problems") or [])
        tech = "".join(f"<span class='tag'>{e(t)}</span>" for t in d.get("technologies") or [])
        arts = []
        for slug in d.get("related_articles") or []:
            a = article_by_slug(slug)
            if a:
                arts.append(
                    f'<li><a href="{e(href("/blog/" + a["slug"] + "/", "expertise/"))}">{e(a["title"])}</a></li>'
                )
        diag = diagram_block(d.get("diagram", ""), "expertise/") if d.get("diagram") else ""
        blocks.append(
            f"""
        <article class="role-card" id="{e(d['slug'])}">
          <h2>{e(d['title'])}</h2>
          <p>{e(d['overview'])}</p>
          <h3>Business problems</h3><ul>{problems}</ul>
          <h3>Technical approach</h3><p>{e(d['approach'])}</p>
          <h3>Technologies</h3><div class="tags">{tech}</div>
          <h3>Related articles</h3><ul>{''.join(arts) or '<li>See Insights.</li>'}</ul>
          {diag}
        </article>"""
        )
    body = f"""
    <section class="page-hero"><div class="container">
      <p class="section-kicker">Expertise</p>
      <h1>Consulting domains</h1>
      <p>Architecture and operating models — not a logo wall. Each domain explains problems, approach and related writing.</p>
    </div></section>
    <section class="section" style="padding-top:0"><div class="container">{''.join(blocks)}</div></section>
    """
    write_page(
        "expertise",
        layout(
            "Expertise",
            "Marketing automation, CRM, RevOps, analytics and AI workflow consulting domains.",
            "expertise/",
            body,
            extra_scripts=mermaid_scripts(),
        ),
    )


def build_projects():
    cases = PROJECTS.get("cases") or []
    cards = []
    for c in cases:
        cards.append(
            f"""<article class="card">
          <div class="card-meta"><span class="pill">{e(c['company'])}</span></div>
          <h3><a href="{e(href('/projects/' + c['slug'] + '/', 'projects/'))}">{e(c['title'])}</a></h3>
          <p>{e(c['problem'])}</p>
          <div class="tags" style="margin-top:0.6rem">{''.join(f"<span class='tag'>{e(t)}</span>" for t in (c.get('tech') or [])[:6])}</div>
        </article>"""
        )
    body = f"""
    <section class="page-hero"><div class="container">
      <p class="section-kicker">Projects</p>
      <h1>Case studies</h1>
      <p>Verified professional and open-source work. Client-confidential detail is omitted; LinkedIn-stated metrics are labelled for verification.</p>
    </div></section>
    <section class="section" style="padding-top:0"><div class="container"><div class="card-grid">{''.join(cards)}</div></div></section>
    """
    write_page("projects", layout("Projects", "Ekbotix project case studies.", "projects/", body))

    repo_index = {r["slug"]: r for r in REPOS["repositories"]}
    for c in cases:
        objs = "".join(f"<li>{e(o)}</li>" for o in c.get("objectives") or [])
        tech = "".join(f"<span class='tag'>{e(t)}</span>" for t in c.get("tech") or [])
        gh = []
        for slug in c.get("github") or []:
            r = repo_index.get(slug)
            if r:
                gh.append(
                    f'<li><a href="{e(href("/store/" + slug + "/", "projects/" + c["slug"] + "/"))}">{e(r["name"])}</a> · <a href="{e(r["html_url"])}" target="_blank" rel="noopener noreferrer">GitHub ↗</a></li>'
                )
            else:
                gh.append(f"<li>{e(slug)}</li>")
        body = f"""
        <section class="page-hero"><div class="container">
          <p class="section-kicker">{e(c['company'])}</p>
          <h1>{e(c['title'])}</h1>
          <p>{e(c['context'])}</p>
        </div></section>
        <section class="section" style="padding-top:0"><div class="container prose">
          <h2>Business problem</h2><p>{e(c['problem'])}</p>
          <h2>Objectives</h2><ul>{objs}</ul>
          <h2>Architecture</h2><p>{e(c['architecture'])}</p>
          <h2>Technologies</h2><div class="tags">{tech}</div>
          <h2>Results</h2><p>{e(c.get('results',''))}</p>
          <h2>Lessons learned</h2><p>{e(c.get('lessons',''))}</p>
          {"<h2>Related GitHub repositories</h2><ul>" + "".join(gh) + "</ul>" if gh else ""}
          <div class="note">Confidential client data, credentials and proprietary internals are not published. Quantitative claims from LinkedIn remain marked for verification unless independently audited.</div>
          <div class="btn-row"><a class="btn btn-secondary" href="{e(href('/projects/', 'projects/' + c['slug'] + '/'))}">All projects</a></div>
        </div></section>
        """
        write_page(
            f"projects/{c['slug']}",
            layout(c["title"], c["problem"], f"projects/{c['slug']}/", body),
        )


def build_architecture():
    cats: dict[str, list] = {}
    for d in DIAGRAMS["diagrams"]:
        cats.setdefault(d["category"], []).append(d)
    sections = []
    for cat, items in cats.items():
        blocks = "".join(diagram_block(d["id"], "architecture/") for d in items)
        sections.append(f"<h2>{e(cat)}</h2>{blocks}")
    body = f"""
    <section class="page-hero"><div class="container">
      <p class="section-kicker">Architecture</p>
      <h1>Original reference diagrams</h1>
      <p>Ekbotix design-system diagrams inspired by consulting practice themes. They are original Mermaid sources — not reproductions of third-party slides.</p>
    </div></section>
    <section class="section" style="padding-top:0"><div class="container">{''.join(sections)}</div></section>
    """
    write_page(
        "architecture",
        layout(
            "Architecture",
            "Original Ekbotix architecture diagrams for marketing automation, CRM, RevOps and AI.",
            "architecture/",
            body,
            extra_scripts=mermaid_scripts(),
        ),
    )


def build_resume():
    roles = []
    for r in EXPERIENCE["roles"]:
        roles.append(
            f"""
        <section style="margin-bottom:1.25rem">
          <h3 style="margin:0">{e(r['title'])} — {e(r['company'])}</h3>
          <p style="margin:0.2rem 0 0.5rem;font-size:0.9rem;color:var(--muted)">{e(r['period'])} · {e(r.get('location',''))}</p>
          <p style="margin:0 0 0.5rem">{e(r['overview'])}</p>
          <ul>{''.join(f'<li>{e(x)}</li>' for x in (r.get('responsibilities') or [])[:4])}</ul>
        </section>"""
        )
    comps = [
        "Marketing automation architecture",
        "CRM & HubSpot / Salesforce integration",
        "Revenue operations & lead intelligence",
        "GA4 / GTM attribution",
        "AI agents & MCP engineering",
        "n8n / API workflow orchestration",
    ]
    projects = "".join(
        f"<li><strong>{e(c['title'])}</strong> — {e(c['company'])}</li>" for c in (PROJECTS.get("cases") or [])
    )
    body = f"""
    <section class="page-hero"><div class="container">
      <p class="section-kicker">Resume</p>
      <h1>{e(SITE['person_full'])}</h1>
      <p class="hero-lead">{e(SITE['title'])}</p>
      <div class="btn-row">
        <a class="btn btn-primary" href="{e(href('/assets/resume/neelkant-ekbote-resume.pdf', 'resume/'))}" download>Download PDF</a>
        <button class="btn btn-secondary" type="button" onclick="window.print()">Print</button>
        <a class="btn btn-secondary" href="{e(SITE['linkedin'])}" target="_blank" rel="noopener noreferrer">LinkedIn</a>
      </div>
    </div></section>
    <section class="section" style="padding-top:0"><div class="container">
      <div class="resume-sheet">
        <p><strong>{e(SITE['location'])}</strong> · <a href="{e(SITE['linkedin'])}">{e(SITE['linkedin'])}</a> · <a href="{e(SITE['github'])}">{e(SITE['github'])}</a> · <a href="{e(abs_url('/'))}">{e(abs_url('/'))}</a></p>
        <h2>Executive summary</h2>
        <p>{e(EXPERIENCE['summary'])}</p>
        <h2>Core competencies</h2>
        <div class="tags">{''.join(f'<span class="tag">{e(c)}</span>' for c in comps)}</div>
        <h2 style="margin-top:1.5rem">Professional experience</h2>
        {''.join(roles)}
        <h2>Selected projects</h2>
        <ul>{projects}</ul>
        <h2>Education</h2>
        <ul>{''.join(f"<li>{e(ed['degree'])}, {e(ed['school'])} ({e(ed['period'])})</li>" for ed in EXPERIENCE.get('education', []))}</ul>
        <h2>Certifications</h2>
        <ul>{''.join(f"<li>{e(c['name'])} — {e(c['issuer'])} ({e(c.get('issued',''))})</li>" for c in EXPERIENCE.get('certifications', []))}</ul>
        <div class="note">Metrics quoted from LinkedIn remain subject to independent verification before use in external marketing claims.</div>
      </div>
    </div></section>
    """
    write_page(
        "resume",
        layout(
            "Resume",
            "Downloadable professional resume for Neelkant Ekbote — MarTech, CRM and AI automation.",
            "resume/",
            body,
        ),
    )


def build_contact():
    body = f"""
    <section class="page-hero"><div class="container">
      <p class="section-kicker">Contact</p>
      <h1>Let's connect</h1>
      <p>Professional conversations about marketing automation architecture, CRM integration, RevOps design, analytics plumbing and AI agents.</p>
    </div></section>
    <section class="section" style="padding-top:0"><div class="container">
      <div class="card" style="max-width:40rem">
        <h2 style="font-size:1.35rem">Preferred channels</h2>
        <p>Use LinkedIn for professional introductions and GitHub for technical collaboration. Personal phone numbers are not published on this site.</p>
        <div class="btn-row">
          <a class="btn btn-primary" href="{e(SITE['linkedin'])}" target="_blank" rel="noopener noreferrer">LinkedIn</a>
          <a class="btn btn-secondary" href="{e(SITE['github'])}" target="_blank" rel="noopener noreferrer">GitHub profile</a>
          <a class="btn btn-secondary" href="{e(SITE['github'] + '/ekbotix')}" target="_blank" rel="noopener noreferrer">Ekbotix repository</a>
        </div>
        <div class="note" style="margin-top:1.25rem">The PHP contact form remains available on PHP hosting. GitHub Pages is static and does not execute server-side mailers.</div>
      </div>
    </div></section>
    """
    write_page("contact", layout("Contact", "Contact Neelkant E. / Ekbotix.", "contact/", body))


def build_store():
    repos = REPOS["repositories"]
    categories = sorted({r["category"] for r in repos})
    languages = sorted({r["language"] for r in repos if r.get("language")})
    cards = []
    for r in repos:
        search = " ".join([r["name"], r.get("description") or "", r["category"], r["language"]])
        cards.append(
            f"""
        <article class="card" data-repo-card data-category="{e(r['category'])}" data-language="{e(r['language'])}" data-stars="{r['stars']}" data-updated="{e(r.get('updated_at') or '')}" data-search="{e(search)}">
          <div class="card-meta">
            <span class="pill">{e(r['category'])}</span>
            <span class="pill pill-muted">{e(r['language'])}</span>
            <span class="pill pill-muted">{e(r.get('status') or 'Open source')}</span>
          </div>
          <h3><a href="{e(href('/store/' + r['slug'] + '/', 'store/'))}">{e(r['name'])}</a></h3>
          <p>{e(r.get('description') or r['summary'])}</p>
          <div class="tags" style="margin-top:0.6rem">{''.join(f"<span class='tag'>{e(t)}</span>" for t in (r.get('tags') or [])[:6])}</div>
          <div class="card-stats">
            <span>★ {r['stars']}</span>
            <span>Forks {r['forks']}</span>
            <span>Updated {e((r.get('updated_at') or '')[:10])}</span>
            <span>{e(r.get('visibility') or 'public')}</span>
          </div>
          <div class="card-actions">
            <a href="{e(r['html_url'])}" target="_blank" rel="noopener noreferrer">GitHub ↗</a>
            <a href="{e(href('/store/' + r['slug'] + '/', 'store/'))}">View details</a>
          </div>
        </article>"""
        )
    cat_opts = "".join(f'<option value="{e(c)}">{e(c)}</option>' for c in categories)
    lang_opts = "".join(f'<option value="{e(l)}">{e(l)}</option>' for l in languages)
    body = f"""
    <section class="page-hero"><div class="container">
      <p class="section-kicker">GitHub Store</p>
      <h1>The Ekbotix Store. Tools, systems and experiments I've built.</h1>
      <p>Explore open-source projects, automation tools, integrations, developer utilities and AI-powered systems. This is a catalogue — not a shopping cart.</p>
    </div></section>
    <section class="section" style="padding-top:0" data-store>
      <div class="container">
        <div class="filters">
          <div class="filters-row">
            <div class="field"><label for="store-q">Search</label><input id="store-q" type="search" placeholder="Name or description"></div>
            <div class="field"><label for="store-category">Category</label><select id="store-category"><option value="">All categories</option>{cat_opts}</select></div>
            <div class="field"><label for="store-language">Language</label><select id="store-language"><option value="">All languages</option>{lang_opts}</select></div>
            <div class="field"><label for="store-sort">Sort</label><select id="store-sort"><option value="updated">Recently updated</option><option value="stars">Popularity (stars)</option></select></div>
            <div class="field" style="flex:0"><label>&nbsp;</label><button class="btn btn-secondary" id="store-clear" type="button">Clear filters</button></div>
          </div>
          <p style="margin:0;font-size:0.9rem">Showing <strong data-store-count>{len(repos)}</strong> repositories · metadata generated {e(REPOS.get('generated_at',''))}</p>
        </div>
        <div class="card-grid" data-store-grid>{''.join(cards)}</div>
      </div>
    </section>
    """
    write_page("store", layout("Store", "Ekbotix GitHub Store — open-source tools and experiments.", "store/", body))

    for r in repos:
        related = []
        for slug in r.get("related") or []:
            match = next((x for x in repos if x["slug"] == slug), None)
            if match:
                related.append(
                    f'<li><a href="{e(href("/store/" + match["slug"] + "/", "store/" + r["slug"] + "/"))}">{e(match["name"])}</a></li>'
                )
        caps = "".join(f"<li>{e(c)}</li>" for c in r.get("capabilities") or [])
        body = f"""
        <section class="page-hero"><div class="container">
          <p class="section-kicker">{e(r['category'])}</p>
          <h1>{e(r['name'])}</h1>
          <p>{e(r['summary'])}</p>
          <div class="btn-row">
            <a class="btn btn-primary" href="{e(r['html_url'])}" target="_blank" rel="noopener noreferrer">View on GitHub</a>
            <a class="btn btn-secondary" href="{e(href('/store/', 'store/' + r['slug'] + '/'))}">Back to Store</a>
          </div>
        </div></section>
        <section class="section" style="padding-top:0"><div class="container prose">
          <h2>Overview</h2><p>{e(r.get('description') or r['summary'])}</p>
          <h2>Problem</h2><p>{e(r.get('problem'))}</p>
          <h2>Key capabilities</h2><ul>{caps}</ul>
          <h2>Architecture</h2><p>{e(r.get('architecture'))}</p>
          <h2>Technology stack</h2>
          <div class="tags">{''.join(f"<span class='tag'>{e(t)}</span>" for t in (r.get('tags') or [r['language']]))}</div>
          <h2>Installation</h2><p>{e(r.get('install'))}</p>
          <h2>Usage</h2><p>{e(r.get('usage'))}</p>
          <h2>Repository activity</h2>
          <ul>
            <li>Stars: {r['stars']}</li>
            <li>Forks: {r['forks']}</li>
            <li>Primary language: {e(r['language'])}</li>
            <li>Last updated: {e((r.get('updated_at') or '')[:10])}</li>
            <li>Visibility: {e(r.get('visibility'))}</li>
            <li>Status: {e(r.get('status'))}</li>
          </ul>
          <h2>Source</h2>
          <p><a href="{e(r['html_url'])}" target="_blank" rel="noopener noreferrer">{e(r['html_url'])}</a></p>
          {"<h2>Related projects</h2><ul>" + "".join(related) + "</ul>" if related else ""}
          <div class="note">Screenshots and diagrams appear when committed to the repository. This page does not invent product imagery.</div>
        </div></section>
        """
        write_page(
            f"store/{r['slug']}",
            layout(r["name"], r["summary"], f"store/{r['slug']}/", body),
        )


ARTICLE_DIAGRAMS = {
    "enterprise-ready-marketing-automation-architecture": "01-enterprise-marketing-automation",
    "icp-account-prioritisation-framework": "02-icp-account-scoring",
    "buying-intent-to-revenue-abm": "03-buying-intent-signals",
    "lead-scoring-fit-intent-engagement": "02-icp-account-scoring",
    "hubspot-salesforce-integration-governance": "05-hubspot-salesforce-integration",
    "ai-marketing-intelligence-context-centre": "04-ai-marketing-context-centre",
    "enterprise-marketing-automation-workflows": "06-lead-lifecycle",
    "marketing-attribution-ga4-gtm-crm": "08-marketing-attribution",
    "building-ai-agents-with-mcp": "04-ai-marketing-context-centre",
    "modern-revenue-operations-architecture": "07-revenue-operations",
}


def build_blog():
    articles = ARTICLES["articles"]
    featured = next((a for a in articles if a.get("featured")), articles[0])
    cats = ARTICLES["categories"]
    cards = []
    for a in articles:
        search = " ".join([a["title"], a["excerpt"], a["category"], " ".join(a.get("tags") or [])])
        cards.append(
            f"""
        <article class="card" data-article-card data-category="{e(a['category'])}" data-search="{e(search)}">
          <div class="card-meta"><span class="pill">{e(a['category'])}</span></div>
          <h3><a href="{e(href('/blog/' + a['slug'] + '/', 'blog/'))}">{e(a['title'])}</a></h3>
          <p>{e(a['excerpt'])}</p>
          <div class="article-meta"><span>{e(SITE['person'])}</span><span>{e(a['published'])}</span><span>{a['reading_minutes']} min read</span></div>
        </article>"""
        )
    cat_opts = "".join(f'<option value="{e(c)}">{e(c)}</option>' for c in cats)
    body = f"""
    <section class="page-hero"><div class="container">
      <p class="section-kicker">Insights</p>
      <h1>Technical writing on MarTech, RevOps and AI automation</h1>
      <p>Implementation-oriented guides grounded in consulting practice. Original diagrams; no republished proprietary research.</p>
    </div></section>
    <section class="section" style="padding-top:0" data-blog><div class="container">
      <article class="card" style="margin-bottom:1.5rem">
        <div class="card-meta"><span class="pill">Featured</span><span class="pill pill-muted">{e(featured['category'])}</span></div>
        <h2 style="font-size:1.75rem"><a href="{e(href('/blog/' + featured['slug'] + '/', 'blog/'))}" style="color:inherit;text-decoration:none">{e(featured['title'])}</a></h2>
        <p>{e(featured['subtitle'])}</p>
        <div class="btn-row"><a class="btn btn-primary" href="{e(href('/blog/' + featured['slug'] + '/', 'blog/'))}">Read article</a></div>
      </article>
      <div class="filters">
        <div class="filters-row">
          <div class="field"><label for="blog-q">Search</label><input id="blog-q" type="search" placeholder="Title or topic"></div>
          <div class="field"><label for="blog-category">Category</label><select id="blog-category"><option value="">All categories</option>{cat_opts}</select></div>
        </div>
        <p style="margin:0;font-size:0.9rem"><strong data-blog-count>{len(articles)}</strong> articles</p>
      </div>
      <div class="card-grid">{''.join(cards)}</div>
    </div></section>
    """
    write_page("blog", layout("Insights", "Ekbotix insights — automation, MarTech, MCP, and analytics.", "blog/", body))

    for a in articles:
        md_path = DATA / "articles" / a["file"]
        md = md_path.read_text(encoding="utf-8") if md_path.exists() else f"## Coming soon\n\n{a['excerpt']}"
        content, toc = render_markdown(md)
        diag_id = ARTICLE_DIAGRAMS.get(a["slug"])
        if diag_id:
            content = diagram_block(diag_id, f"blog/{a['slug']}/") + content
        toc_html = "".join(f'<a href="#{e(slug)}">{e(title)}</a>' for slug, title in toc)
        related = [x for x in articles if x["slug"] != a["slug"] and x["category"] == a["category"]][:2]
        if len(related) < 2:
            related += [x for x in articles if x["slug"] != a["slug"] and x not in related][: 2 - len(related)]
        related_html = "".join(
            f'<li><a href="{e(href("/blog/" + x["slug"] + "/", "blog/" + a["slug"] + "/"))}">{e(x["title"])}</a></li>'
            for x in related
        )
        share = abs_url(f"blog/{a['slug']}/")
        schema = {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": a["title"],
            "datePublished": a["published"],
            "dateModified": a.get("updated") or a["published"],
            "author": {"@type": "Person", "name": SITE["person_full"], "url": abs_url("/")},
            "mainEntityOfPage": share,
            "description": a["excerpt"],
        }
        body = f"""
        <section class="page-hero"><div class="container prose" style="max-width:48rem">
          <p class="section-kicker">{e(a['category'])}</p>
          <h1>{e(a['title'])}</h1>
          <p>{e(a['subtitle'])}</p>
          <div class="article-meta">
            <span>By {e(SITE['person'])}</span>
            <span>Published {e(a['published'])}</span>
            <span>Updated {e(a.get('updated') or a['published'])}</span>
            <span>{a['reading_minutes']} min read</span>
          </div>
          <div class="tags">{''.join(f"<span class='tag'>{e(t)}</span>" for t in a.get('tags') or [])}</div>
        </div></section>
        <section class="section" style="padding-top:0"><div class="container">
          <div class="toc"><strong>Table of contents</strong>{toc_html}</div>
          <article class="prose">{content}</article>
          <div class="card" style="margin-top:2rem;max-width:44rem">
            <h2 style="font-size:1.2rem">Share</h2>
            <p><a href="https://www.linkedin.com/sharing/share-offsite/?url={e(share)}" target="_blank" rel="noopener noreferrer">LinkedIn</a> ·
            <a href="https://twitter.com/intent/tweet?url={e(share)}&text={e(a['title'])}" target="_blank" rel="noopener noreferrer">X / Twitter</a> ·
            <a href="{e(share)}">Canonical link</a></p>
            <h2 style="font-size:1.2rem;margin-top:1rem">Related</h2>
            <ul>{related_html}</ul>
          </div>
        </div></section>
        """
        write_page(
            f"blog/{a['slug']}",
            layout(
                a["title"],
                a["excerpt"],
                f"blog/{a['slug']}/",
                body,
                og_type="article",
                schema=schema,
                extra_scripts=mermaid_scripts(),
            ),
        )


def build_seo_files():
    urls = [
        "/",
        "/about/",
        "/experience/",
        "/expertise/",
        "/projects/",
        "/architecture/",
        "/resume/",
        "/store/",
        "/blog/",
        "/contact/",
    ]
    for r in REPOS["repositories"]:
        urls.append(f"/store/{r['slug']}/")
    for c in PROJECTS.get("cases") or []:
        urls.append(f"/projects/{c['slug']}/")
    for a in ARTICLES["articles"]:
        urls.append(f"/blog/{a['slug']}/")
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    body = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        body.append("  <url>")
        body.append(f"    <loc>{e(abs_url(u))}</loc>")
        body.append(f"    <lastmod>{today}</lastmod>")
        body.append("  </url>")
    body.append("</urlset>")
    (DOCS / "sitemap.xml").write_text("\n".join(body) + "\n", encoding="utf-8")
    (DOCS / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {abs_url('/sitemap.xml')}\n",
        encoding="utf-8",
    )
    not_found = layout(
        "Page not found",
        "The requested Ekbotix page could not be found.",
        "",
        f"""<section class="section"><div class="container" style="text-align:center">
        <h1>Page not found</h1>
        <p>That route is not part of the published site.</p>
        <div class="btn-row" style="justify-content:center"><a class="btn btn-primary" href="./">Back home</a></div>
        </div></section>""",
    )
    (DOCS / "404.html").write_text(not_found, encoding="utf-8")
    print("wrote docs/sitemap.xml, docs/robots.txt, docs/404.html")


def build_favicon():
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#1d1d1f"/><text x="14" y="44" font-family="-apple-system, Helvetica, Arial, sans-serif" font-size="36" font-weight="700" fill="#fff">E</text><circle cx="46" cy="42" r="5" fill="#d2d2d7"/></svg>"""
    path = DOCS / "assets" / "images" / "favicon.svg"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg, encoding="utf-8")


def cleanup_old_pages():
    for name in ("work", "research", "case-studies", "stack"):
        p = DOCS / name
        if p.exists():
            shutil.rmtree(p)
            print("removed", name)
    for legacy in [
        DOCS / "assets" / "site.css",
        DOCS / "assets" / "site.js",
        DOCS / "assets" / "favicon.svg",
    ]:
        if legacy.exists():
            legacy.unlink()
            print("removed", legacy.name)
    # Ensure avatar directories are gone
    for path in [
        DOCS / "assets" / "js" / "avatar",
        DOCS / "assets" / "models",
        DOCS / "assets" / "images" / "profile",
        ROOT / "scripts" / "build-avatar",
    ]:
        if path.exists():
            shutil.rmtree(path)
            print("removed", path.relative_to(ROOT))


def main():
    cleanup_old_pages()
    build_favicon()
    build_home()
    build_about()
    build_experience()
    build_expertise()
    build_projects()
    build_architecture()
    build_resume()
    build_contact()
    build_store()
    build_blog()
    build_seo_files()
    print("Build complete")


if __name__ == "__main__":
    main()
