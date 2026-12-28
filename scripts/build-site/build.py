#!/usr/bin/env python3
"""Build the Ekbotix static GitHub Pages site under docs/."""

from __future__ import annotations

import html
import json
import re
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


def e(text: str | None) -> str:
    return html.escape(text or "", quote=True)


def depth_prefix(path: str) -> str:
    # path like '', 'about/', 'store/projects/foo/'
    parts = [p for p in path.strip("/").split("/") if p]
    return "" if not parts else "../" * len(parts)


def abs_url(path: str) -> str:
    base = SITE["base_path"].rstrip("/")
    if path == "/" or path == "":
        return f"{SITE['canonical_origin']}{base}/"
    return f"{SITE['canonical_origin']}{base}/{path.lstrip('/')}"


def href(path: str, page_path: str = "") -> str:
    """Build a relative href from page_path (e.g. 'store/', 'blog/slug/') to site path."""
    if path.startswith("http"):
        return path
    depth = depth_prefix(page_path)
    if path == "/":
        return f"{depth}index.html" if depth else "./"
    clean = path.strip("/")
    # Files with extensions must not gain a trailing slash.
    if "." in clean.split("/")[-1]:
        return f"{depth}{clean}"
    return f"{depth}{clean}/"


def md_inline(text: str) -> str:
    text = e(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"`(.+?)`", r"<code>\1</code>", text)
    return text


def render_markdown(md: str) -> tuple[str, list[tuple[str, str]]]:
    lines = md.splitlines()
    out: list[str] = []
    toc: list[tuple[str, str]] = []
    in_ul = False
    in_ol = False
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

    for raw in lines:
        line = raw.rstrip()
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
    return "\n".join(out), toc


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
    canonical = abs_url(path if path.endswith("/") or path == "" else path + "/")
    if path in ("", "/"):
        canonical = abs_url("/")
    og_image = abs_url("/assets/images/profile/neelkant-portrait.webp")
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
  <meta name="twitter:card" content="summary_large_image">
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
        <a href="{e(href('/store/', path))}">GitHub Store</a>
        <a href="{e(href('/blog/', path))}">Blog</a>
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


def build_home():
    featured = [r for r in REPOS["repositories"] if r.get("featured")][:6]
    articles = ARTICLES["articles"][:3]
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
    evolution = [
        "Digital Marketing",
        "Marketing Automation",
        "CRM & MarTech",
        "Data & Analytics",
        "AI Automation",
        "AI Agents",
    ]
    evo = []
    for i, step in enumerate(evolution):
        evo.append(f"<li>{e(step)}</li>")
        if i < len(evolution) - 1:
            evo.append('<li aria-hidden="true">→</li>')
    skills = {
        "Marketing Automation": ["HubSpot", "Salesforce Account Engagement", "Campaign automation", "Lead routing"],
        "CRM & MarTech": ["Salesforce", "CRM sync", "Lifecycle ops", "Preference centres"],
        "AI & Agent Development": ["MCP", "LLM workflows", "Agent tooling", "Human-in-the-loop"],
        "Data Analytics": ["GA4", "GTM", "BigQuery", "Looker Studio"],
        "API Integrations": ["REST APIs", "Webhooks", "Apps Script", "n8n / Zapier"],
        "Developer Tools": ["PHP", "Python", "JavaScript", "TypeScript", "GitHub"],
    }
    skill_html = []
    for title, tags in skills.items():
        skill_html.append(
            "<div class='skill-group'><h3>"
            + e(title)
            + "</h3><div class='tags'>"
            + "".join(f"<span class='tag'>{e(t)}</span>" for t in tags)
            + "</div></div>"
        )
    body = f"""
    <section class="hero" aria-label="Introduction">
      <div class="hero-grid">
        <div>
          <div class="hero-brand">Ekbotix · {e(SITE['person'])}</div>
          <h1>Building intelligent systems. Automating what matters.</h1>
          <p class="hero-roles">Marketing Automation · MarTech · CRM Architecture · AI Agents · MCP · Developer Tools</p>
          <p class="hero-lead">I'm Neelkant — a technology and marketing automation specialist building intelligent workflows, AI-powered tools, CRM integrations and developer systems.</p>
          <p class="hero-support">{e(SITE['description'])}</p>
          <div class="btn-row">
            <a class="btn btn-primary" href="{e(href('/work/', ''))}">Explore My Work</a>
            <a class="btn btn-accent" href="{e(href('/store/', ''))}">Explore GitHub Store</a>
            <button class="btn btn-secondary" type="button" data-avatar-talk-proxy>Talk to My Avatar</button>
          </div>
          <div class="scroll-hint" aria-hidden="true"><span></span> Scroll</div>
        </div>
        <aside class="avatar-panel" data-avatar-panel aria-label="Interactive 3D speaking avatar of Neelkant">
          <div class="avatar-stage">
            <div id="avatar-mount" data-asset-base="">
              <img data-avatar-poster src="assets/images/profile/neelkant-avatar-poster.webp" width="720" height="720" alt="Portrait of Neelkant E. — cinematic monochrome studio photograph used as the avatar identity reference">
            </div>
          </div>
          <div class="avatar-controls">
            <div class="avatar-status" data-avatar-status>Idle · WebGL avatar</div>
            <p class="avatar-caption" data-avatar-caption>Hi, I'm Neelkant. Welcome to Ekbotix.</p>
            <div class="btn-row" style="margin-top:0">
              <button class="btn btn-primary" type="button" data-avatar-talk>Talk to my AI Avatar</button>
              <button class="btn btn-secondary" type="button" data-avatar-stop hidden>Stop</button>
            </div>
            <div class="avatar-prompts" data-avatar-prompts aria-label="Suggested questions"></div>
          </div>
        </aside>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <p class="section-kicker">Personal introduction</p>
        <h2>Systems that connect data, tools, and teams</h2>
        <p>Ekbotix is my personal technology brand — not an agency site. I design and ship automation that stays inspectable: clear ownership, honest uncertainty, and code you can open on GitHub.</p>
        <ul class="evolution">{''.join(evo)}</ul>
      </div>
    </section>
    <section class="section" style="padding-top:0">
      <div class="container">
        <p class="section-kicker">What I build</p>
        <h2>Practical automation for marketing systems</h2>
        <div class="skill-groups" style="margin-top:1.25rem">{''.join(skill_html)}</div>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <p class="section-kicker">Featured projects</p>
        <h2>Selected repositories</h2>
        <p>Verified from the public GitHub profile. Stars and dates come from committed repository metadata.</p>
        <div class="card-grid" style="margin-top:1.25rem">{''.join(cards)}</div>
        <div class="btn-row"><a class="btn btn-secondary" href="{e(href('/store/', ''))}">Browse the Store</a></div>
      </div>
    </section>
    <section class="section" style="padding-top:0">
      <div class="container">
        <p class="section-kicker">GitHub Store preview</p>
        <h2>Developer tools as a catalogue</h2>
        <p>Search and filter public repositories by category and language — including MCP servers, marketing automation, SEO tooling, and experiments.</p>
        <div class="btn-row"><a class="btn btn-primary" href="{e(href('/store/', ''))}">Open the Store</a></div>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <p class="section-kicker">Latest writing</p>
        <h2>Insights from the work</h2>
        <div class="card-grid" style="margin-top:1.25rem">{''.join(article_cards)}</div>
        <div class="btn-row"><a class="btn btn-secondary" href="{e(href('/blog/', ''))}">Visit the Blog</a></div>
      </div>
    </section>
    <section class="section" style="padding-top:0">
      <div class="container">
        <p class="section-kicker">Professional timeline</p>
        <h2>Career evolution</h2>
        <div class="timeline" style="margin-top:1.25rem">
          <article><h3>Digital Marketing</h3><p>Campaigns and channel execution as the foundation.</p></article>
          <article><h3>Marketing Automation</h3><p>Lifecycle programs, scoring, and orchestration.</p></article>
          <article><h3>CRM &amp; MarTech</h3><p>HubSpot, Salesforce, sync design, and data quality.</p></article>
          <article><h3>Data &amp; Analytics</h3><p>GA4, GTM, and warehouse-friendly reporting.</p></article>
          <article><h3>AI Automation</h3><p>n8n/API workflows with production discipline.</p></article>
          <article><h3>AI Agent Development</h3><p>MCP tools, human review, and open repositories.</p></article>
        </div>
      </div>
    </section>
    <section class="cta-band">
      <div class="container">
        <h2>Let's build something accountable</h2>
        <p>Explore the work, talk to the avatar, or start a conversation.</p>
        <div class="btn-row" style="justify-content:center">
          <a class="btn btn-primary" href="{e(href('/contact/', ''))}">Contact</a>
          <a class="btn btn-secondary" href="{e(SITE['github'])}" target="_blank" rel="noopener noreferrer">GitHub profile</a>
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
        "image": abs_url("/assets/images/profile/neelkant-portrait.webp"),
        "sameAs": [SITE["github"]],
    }
    avatar_scripts = """
  <script type="importmap">
  {
    "imports": {
      "three": "https://unpkg.com/three@0.170.0/build/three.module.js",
      "three/addons/": "https://unpkg.com/three@0.170.0/examples/jsm/"
    }
  }
  </script>
  <script defer src="assets/js/avatar/avatar-scene.js"></script>
  <script defer src="assets/js/avatar/avatar-controller.js"></script>
  <script>
    document.addEventListener('DOMContentLoaded', function () {
      document.querySelectorAll('[data-avatar-talk-proxy]').forEach(function (btn) {
        btn.addEventListener('click', function () {
          var real = document.querySelector('[data-avatar-talk]');
          if (real) real.click();
          document.querySelector('[data-avatar-panel]')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
        });
      });
    });
  </script>
"""
    write_page(
        "",
        layout(
            f"{SITE['person']} — {SITE['title']}",
            SITE["description"],
            "",
            body,
            schema=schema,
            extra_scripts=avatar_scripts,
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
      <div class="about-split">
        <img class="portrait-inline" src="{e(href('/assets/images/profile/neelkant-portrait.webp', 'about/'))}" width="440" height="440" alt="Studio portrait of Neelkant E. in monochrome — eyeglasses, moustache, thoughtful pose">
        <div class="prose">
          <p>{e(SITE['description'])}</p>
          <h2>Career evolution</h2>
          <p>The path runs from digital marketing into marketing automation, CRM and MarTech architecture, data and analytics, AI automation, and AI agents. Each stage added a systems layer: not only campaigns, but pipelines, integrations, and decision logic.</p>
          <h2>Philosophy</h2>
          <p>Useful automation is constrained: clear ownership, measurable operational improvement, and honest uncertainty. Unknown is better than a false “safe.” Products should be inspectable — which is why Ekbotix ships code, not only slides.</p>
          <h2>Specialisation</h2>
          <ul>
            <li>Marketing automation and lifecycle operations (HubSpot, Salesforce, Marketo/Pardot where relevant to stack work)</li>
            <li>CRM / MarTech architecture and integrations</li>
            <li>Analytics plumbing (GA4, GTM, warehouse-friendly reporting)</li>
            <li>AI agents and MCP tooling with human review</li>
            <li>Developer tools, APIs, n8n, and Zapier-style orchestration</li>
          </ul>
          <div class="note">Employers, degrees, certifications, awards, and client metrics are only listed when verified. Missing personal details remain omitted rather than invented. The homepage 3D avatar uses this photograph as its identity reference.</div>
          <div class="btn-row">
            <a class="btn btn-primary" href="{e(href('/work/', 'about/'))}">View work</a>
            <a class="btn btn-secondary" href="{e(href('/contact/', 'about/'))}">Contact</a>
          </div>
        </div>
      </div>
    </div></section>
    """
    write_page("about", layout("About", "About Neelkant E. and the Ekbotix practice.", "about/", body))


def build_work():
    cards = []
    for p in PROJECTS["work"]:
        cards.append(f"""
        <article class="card">
          <div class="card-meta"><span class="pill">{e(p['category'])}</span></div>
          <h3>{e(p['title'])}</h3>
          <p><strong>Problem.</strong> {e(p['problem'])}</p>
          <p><strong>Approach.</strong> {e(p['approach'])}</p>
          <p><strong>Architecture.</strong> {e(p['architecture'])}</p>
          <div class="tags">{''.join(f"<span class='tag'>{e(t)}</span>" for t in p['technology'])}</div>
          <p style="margin-top:0.85rem"><strong>Outcome.</strong> {e(p['outcome'])}</p>
          <div class="card-actions">
            <a href="{e(p['github'])}" target="_blank" rel="noopener noreferrer">GitHub ↗</a>
            <a href="{e(href('/store/' + p['store_slug'] + '/', 'work/'))}">Store details</a>
          </div>
        </article>""")
    body = f"""
    <section class="page-hero"><div class="container">
      <p class="section-kicker">Work</p>
      <h1>Selected projects</h1>
      <p>Problem, approach, architecture, and GitHub links — without fabricated adoption metrics.</p>
    </div></section>
    <section class="section" style="padding-top:0"><div class="container"><div class="card-grid">{''.join(cards)}</div></div></section>
    """
    write_page("work", layout("Work", "Selected Ekbotix projects and systems.", "work/", body))


def build_research():
    cards = []
    for r in PROJECTS["research"]:
        links = "".join(
            f'<a href="{e(l["url"])}" target="_blank" rel="noopener noreferrer">{e(l["label"])} ↗</a>'
            for l in r.get("links", [])
        )
        cards.append(f"""
        <article class="card">
          <div class="card-meta"><span class="pill">{e(r['status'])}</span></div>
          <h3>{e(r['title'])}</h3>
          <p>{e(r['summary'])}</p>
          <div class="card-actions">{links}</div>
        </article>""")
    body = f"""
    <section class="page-hero"><div class="container">
      <p class="section-kicker">Research</p>
      <h1>Experiments &amp; technical notes</h1>
      <p>MCP development, verification pipelines, and automation research — labelled by maturity.</p>
    </div></section>
    <section class="section" style="padding-top:0"><div class="container"><div class="card-grid">{''.join(cards)}</div></div></section>
    """
    write_page("research", layout("Research", "Ekbotix research experiments and MCP explorations.", "research/", body))


def build_contact():
    body = f"""
    <section class="page-hero"><div class="container">
      <p class="section-kicker">Contact</p>
      <h1>Let's connect</h1>
      <p>Professional conversations about automation systems, MarTech architecture, analytics plumbing, and AI agents.</p>
    </div></section>
    <section class="section" style="padding-top:0"><div class="container">
      <div class="card" style="max-width:40rem">
        <h2 style="font-size:1.35rem">Preferred channel</h2>
        <p>Use GitHub for technical collaboration and repository discussions. Personal phone numbers are not published on this site.</p>
        <div class="btn-row">
          <a class="btn btn-primary" href="{e(SITE['github'])}" target="_blank" rel="noopener noreferrer">GitHub profile</a>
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
        cards.append(f"""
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
        </article>""")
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


def build_blog():
    articles = ARTICLES["articles"]
    featured = next((a for a in articles if a.get("featured")), articles[0])
    cats = ARTICLES["categories"]
    cards = []
    for a in articles:
        search = " ".join([a["title"], a["excerpt"], a["category"], " ".join(a.get("tags") or [])])
        cards.append(f"""
        <article class="card" data-article-card data-category="{e(a['category'])}" data-search="{e(search)}">
          <div class="card-meta"><span class="pill">{e(a['category'])}</span></div>
          <h3><a href="{e(href('/blog/' + a['slug'] + '/', 'blog/'))}">{e(a['title'])}</a></h3>
          <p>{e(a['excerpt'])}</p>
          <div class="article-meta"><span>{e(SITE['person'])}</span><span>{e(a['published'])}</span><span>{a['reading_minutes']} min read</span></div>
        </article>""")
    cat_opts = "".join(f'<option value="{e(c)}">{e(c)}</option>' for c in cats)
    body = f"""
    <section class="page-hero"><div class="container">
      <p class="section-kicker">Blog</p>
      <h1>Insights on automation, MarTech, and agents</h1>
      <p>Demonstration articles for the Ekbotix publication — useful technical writing, not fabricated case studies.</p>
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
    write_page("blog", layout("Blog", "Ekbotix blog — automation, MarTech, MCP, and analytics.", "blog/", body))

    for a in articles:
        md = (DATA / "articles" / a["file"]).read_text(encoding="utf-8")
        content, toc = render_markdown(md)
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
            "author": {"@type": "Person", "name": SITE["person_full"]},
            "mainEntityOfPage": share,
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
            layout(a["title"], a["excerpt"], f"blog/{a['slug']}/", body, og_type="article", schema=schema),
        )


def build_seo_files():
    urls = ["/", "/about/", "/work/", "/store/", "/blog/", "/research/", "/contact/"]
    for r in REPOS["repositories"]:
        urls.append(f"/store/{r['slug']}/")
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
    # 404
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
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#12141A"/><text x="14" y="44" font-family="Georgia, serif" font-size="36" font-weight="700" fill="#fff">E</text><circle cx="46" cy="42" r="5" fill="#5EEAD4"/></svg>"""
    path = DOCS / "assets" / "images" / "favicon.svg"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg, encoding="utf-8")


def cleanup_old_pages():
    # Remove superseded multi-page folders from earlier static site
    for name in ("expertise", "case-studies", "stack"):
        p = DOCS / name
        if p.exists():
            for f in p.rglob("*"):
                if f.is_file():
                    f.unlink()
            for d in sorted(p.rglob("*"), reverse=True):
                if d.is_dir():
                    d.rmdir()
            p.rmdir()
            print("removed", name)
    # Remove legacy flat assets if present
    for legacy in [DOCS / "assets" / "site.css", DOCS / "assets" / "site.js", DOCS / "assets" / "favicon.svg"]:
        if legacy.exists():
            legacy.unlink()
            print("removed", legacy.name)


def main():
    cleanup_old_pages()
    build_favicon()
    build_home()
    build_about()
    build_work()
    build_research()
    build_contact()
    build_store()
    build_blog()
    build_seo_files()
    print("Build complete")


if __name__ == "__main__":
    main()
