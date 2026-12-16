"""Run python _catalog/build.py to refresh all static project lists."""
from pathlib import Path
from html import escape
import json

ROOT = Path(__file__).resolve().parents[1]
items = json.loads((ROOT / "_catalog/projects.json").read_text(encoding="utf8"))
base = "https://apon-the-bot.github.io"
icons = {
    "image": "M3 4h18v16H3z M3 16l6-6 5 5 3-3 4 4 M15 8h1",
    "leaf": "M4 20L15 9 M6 18C-1 6 14 6 20 3c1 12-4 19-14 15Z",
    "shop": "M4 8h16l1 13H3z M8 10V7a4 4 0 0 1 8 0v3",
    "heart": "M12 21L3 12C-2 5 7 0 12 7c5-7 14-2 9 5Z M5 13h4l2-4 2 6 2-2h4",
    "book": "M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14",
    "wifi": "M2 8q10-9 20 0 M5 12q7-6 14 0 M8.5 16q3.5-3 7 0 M12 20h.1",
    "wallet": "M20 9V6H4v15h16v-5 M4 6l13-4v4 M22 10h-7v6h7z M17 13h.2",
    "phone": "M6 2h12v20H6z M10 18h4",
    "box": "M12 2L2 7v10l10 5 10-5V7z M2 7l10 5 10-5 M12 12v10 M7 5l10 5",
    "code": "M7 6L1 12l6 6 M17 6l6 6-6 6 M14 3l-4 18",
    "dial": "M3 18a10 10 0 1 1 18 0Z M12 15l5-7 M5 12h2 M12 6v2"
}


def status(p):
    if p.get("archive"):
        return "Archived"
    return "Live" if p.get("site") else "Release" if p.get("release") else "Source"


def link(url, label):
    return f'<a href="{escape(url)}" target="_blank" rel="noopener noreferrer">{label} <span aria-hidden="true">↗</span></a>'


def card(p):
    state = status(p)
    links = []
    if state == "Live":
        links.append(link(p["site"], "Visit Site"))
    if state == "Release":
        links.append(link("https://github.com/Apon-The-Bot/" + p["repo"] + "/releases/latest", "View Release"))
    if p.get("repo"):
        links.append(link("https://github.com/Apon-The-Bot/" + p["repo"], "GitHub"))
    return f"""<article class="entry {state.lower()}">
  <div class="entry-top"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{icons[p['icon']]}"/></svg><span>{state}</span></div>
  <h3>{escape(p["name"])}</h3>
  <p>{escape(p["text"])}</p>
  <small>{escape(p["stack"])}</small>
  <div class="entry-actions">{' '.join(links) or 'No public link'}</div>
</article>"""


def grid(rows):
    return '<div class="entry-grid">' + '\n'.join(map(card, rows)) + '</div>'


def write(name, content):
    path = ROOT / name
    path.parent.mkdir(exist_ok=True)
    path.write_text(content, encoding="utf8", newline="\n")


active = [p for p in items if status(p) in ("Live", "Release")]
for name in ["index.html", "index-variant-b.html"]:
    html = (ROOT / name).read_text(encoding="utf8")
    start = html.index('<section class="section" id="work">')
    end = html.index("</section>", start) + len("</section>")
    block = f"""<section class="section" id="work">
      <div class="container">
        <div class="section-heading reveal">
          <span class="section-tag">Portfolio</span>
          <h2>Active Projects</h2>
          <span class="heading-underline"></span>
        </div>
        {grid(active)}
        <div class="all-work"><a class="btn btn-primary" href="/projects/">View All Projects <span aria-hidden="true">→</span></a></div>
      </div>
    </section>"""
    html = html[:start] + block + html[end:]
    if 'css/catalog.css' not in html:
        html = html.replace('</head>', '  <link rel="stylesheet" href="/css/catalog.css" />\n</head>', 1)
    footer = '<div class="footer-links">'
    if 'href="/tools/"' not in html.split(footer)[1]:
        html = html.replace(footer, footer + '\n          <a href="/projects/">All Projects</a>\n          <a href="/tools/">Tools</a>', 1)
    write(name, html)


def page(slug, title, summary, rows):
    tools = slug == "tools"
    groups = list(dict.fromkeys(p["group"] for p in rows))
    blocks = []
    for phase, states in ([("Browser tools", ["Live"]), ("Downloads", ["Release"])] if tools else
                          [("Active projects", ["Live", "Release"]), ("Source code", ["Source"]), ("Archive", ["Archived"])]):
        sub = [p for p in rows if status(p) in states]
        parts = []
        for group in ([None] if tools else groups):
            subset = [p for p in sub if group is None or p["group"] == group]
            if subset:
                label = f'<h3 class="group-label">{escape(group)}</h3>' if group else ""
                parts.append(f'<div class="group" data-group="{escape(group or phase)}">{label}{grid(subset)}</div>')
        if parts:
            blocks.append(f'<section class="phase"><h2>{phase}</h2>{"".join(parts)}</section>')
    filters = "" if tools else '<div class="filters" aria-label="Filter projects" role="group" hidden>' + ''.join(
        f'<button aria-pressed="{str(g=="All").lower()}">{escape(g)}</button>' for g in ["All", *groups]) + '</div>'
    nav = ''.join(f'<a href="/{path}/"' + (' aria-current="page"' if slug == path else '') + f'>{text}</a>'
                  for path, text in [('projects','Projects'),('tools','Tools')])
    write(slug + "/index.html", f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{title} | MD Amanullah Sheikh Apon</title>
  <meta name="description" content="{escape(summary)}">
  <link rel="canonical" href="{base}/{slug}/">
  <meta property="og:title" content="{title} | Apon">
  <meta property="og:description" content="{escape(summary)}">
  <meta property="og:url" content="{base}/{slug}/">
  <link rel="icon" href="/assets/apon.png">
  <link rel="stylesheet" href="/css/style.css">
  <link rel="stylesheet" href="/css/catalog.css">
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&amp;family=Plus+Jakarta+Sans:wght@600;700;800&amp;display=swap">
</head>
<body class="directory">
  <header class="container bar">
    <a href="/" class="logo" aria-label="Apon home">Apon<span class="logo-badge">DEV</span></a>
    <nav aria-label="Primary">{nav}<button id="mode" aria-label="Toggle dark mode" hidden>◐</button></nav>
  </header>
  <main class="container">
    <div class="intro"><h1>{title}<span>.</span></h1><p>{escape(summary)}</p></div>
{filters}
    <output aria-live="polite">{len(rows)} {slug}</output>
    {''.join(blocks)}
  </main>
  <footer class="container bar"><a href="/">← Portfolio</a><a href="/#contact">Contact Apon →</a></footer>
  <script src="/js/catalog.js"></script>
</body>
</html>
""")


page("projects", "All Projects", "Browse my live sites, app releases and source code by category. Older projects are collected in the archive.", items)
page("tools", "Tools", "Open a tool in your browser or download a release for Android or your own server.", [p for p in items if p.get("tool") and p in active])
