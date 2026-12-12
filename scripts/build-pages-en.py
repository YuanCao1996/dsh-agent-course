# -*- coding: utf-8 -*-
import os, re, html, json, hashlib, datetime
import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "translations", "en")
OUT = os.path.join(ROOT, "docs", "en")
DOCS = os.path.join(ROOT, "docs")
SITE = "https://yuancao1996.github.io/dsh-agent-course/"
TODAY = datetime.date.today().isoformat()
MERMAID_DIR = os.path.join(ROOT, "assets", "mermaid")
MERMAID_MANIFEST = {}
try:
    MERMAID_MANIFEST = json.load(open(os.path.join(MERMAID_DIR, "manifest.json"), encoding="utf-8"))
except FileNotFoundError:
    pass
os.makedirs(OUT, exist_ok=True)

chapter_dirs = sorted(d for d in os.listdir(os.path.join(SRC, "course")) if os.path.isdir(os.path.join(SRC, "course", d)))
chapters = []
for slug in chapter_dirs:
    path = os.path.join(SRC, "course", slug, "README.md")
    if not os.path.exists(path):
        continue
    text = open(path, encoding="utf-8").read()
    title = next(line[2:].strip() for line in text.splitlines() if line.startswith("# "))
    chapters.append({"slug": slug, "title": title, "path": path})

md = markdown.Markdown(extensions=["extra", "tables", "fenced_code", "toc", "sane_lists"])

def rewrite(text):
    def repl(m):
        target = m.group(1)
        if re.match(r"^(https?:|mailto:|#)", target):
            return m.group(0)
        if target == "../../README.md":
            return "](../index.html)"
        if target == "learning-paths.md":
            return "](learning-paths.html)"
        if target == "glossary.md":
            return "](glossary.html)"
        if target == "appendices/prompt-injection-security.md":
            return "](prompt-injection-security.html)"
        if target == "appendices/lumine2-case-study.md":
            return "](lumine2-case-study.html)"
        if target == "appendices/dsh-source-audit.md":
            return "](dsh-source-audit.html)"
        if target in ("appendices/interview-questions.md", "../../appendices/interview-questions.md"):
            return "](interview-questions.html)"
        if target in ("appendices/research-frontier.md", "../../appendices/research-frontier.md"):
            return "](research-frontier.html)"
        mm = re.search(r"(?:\.\./)*([a-z0-9-]+)/README\.md$", target)
        if mm:
            return "](" + mm.group(1) + ".html)"
        if target.startswith("../../../../assets/"):
            return "](../assets/" + target[len("../../../../assets/"):] + ")"
        if target.startswith("../../../assets/"):
            return "](../assets/" + target[len("../../../assets/"):] + ")"
        return m.group(0)
    return re.sub(r"\]\(([^)]+)\)", repl, text)

def mermaidize(text):
    return re.sub(
        r'<pre><code class="language-mermaid">(.*?)</code></pre>',
        lambda m: '<div class="mermaid">' + html.unescape(m.group(1)) + '</div>',
        text,
        flags=re.S,
    )

def static_mermaid(text):
    def repl(m):
        src = m.group(1)
        h = hashlib.sha1(src.encode("utf-8")).hexdigest()[:16]
        fn = MERMAID_MANIFEST.get(h)
        if fn:
            svg = open(os.path.join(MERMAID_DIR, fn), encoding="utf-8").read()
            return '<div class="mermaid-static">' + svg + '</div>'
        return m.group(0)
    return re.sub(r'<div class="mermaid">(.*?)</div>', repl, text, flags=re.S)

def optimize_media(html_text):
    def repl(m):
        tag = m.group(0)
        alt_m = re.search(r'alt="([^"]*)"', tag)
        src_m = re.search(r'src="([^"]+)"', tag)
        if not src_m:
            return tag
        src = src_m.group(1)
        alt = alt_m.group(1) if alt_m else ''
        if src.endswith('.gif'):
            rel = src
            while rel.startswith('../'):
                rel = rel[3:]
            base = os.path.join(DOCS, rel)[:-4]
            if os.path.exists(base + '.mp4') and os.path.exists(base + '-poster.jpg'):
                mp4 = src[:-4] + '.mp4'
                poster = src[:-4] + '-poster.jpg'
                return (
                    f'<video class="diagram-video" autoplay loop muted playsinline preload="metadata" '
                    f'poster="{poster}" aria-label="{alt}">'
                    f'<source src="{mp4}" type="video/mp4">'
                    f'<img alt="{alt}" src="{src}" loading="lazy" decoding="async">'
                    f'</video>'
                )
        return tag.replace('<img ', '<img loading="lazy" decoding="async" ', 1)
    return re.sub(r'<img[^>]+>', repl, html_text)

def render(text):
    md.reset()
    return optimize_media(static_mermaid(mermaidize(md.convert(rewrite(text)))))

def sidebar(prefix="", active=None):
    links = [
        ("index.html", "Home"),
        ("course.html", "Course overview"),
        ("learning-paths.html", "Learning paths"),
        ("glossary.html", "Glossary"),
        ("prompt-injection-security.html", "Prompt injection and data security"),
        ("lumine2-case-study.html", "Lumine 2 case study"),
        ("dsh-source-audit.html", "DSH source audit"),
        ("interview-questions.html", "Interview questions"),
        ("research-frontier.html", "Research frontier"),
        ("media.html", "Video overview"),
    ] + [(c["slug"] + ".html", c["title"]) for c in chapters]
    out = ['<aside class="sidebar">']
    out.append('<div class="brand"><a href="' + prefix + 'index.html"><span class="brand-mark">DSH</span><span>Agent Course</span></a></div>')
    out.append('<div class="nav-label">English edition</div><nav class="nav">')
    for href, label in links:
        cls = ' class="active"' if active == href else ''
        out.append(f'<a href="{prefix}{href}"{cls}>{html.escape(label)}</a>')
    out.append('</nav>')
    out.append('<div class="search-box"><input id="course-search" type="search" placeholder="Search chapters…" autocomplete="off"><div id="search-results"></div></div>')
    out.append('<div class="sidebar-foot">Reading-first course<br>No runnable examples</div></aside>')
    return "".join(out)

def derive_description(content, title):
    text = re.sub(r"<[^>]+>", " ", content)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    if text.startswith(title):
        text = text[len(title):].strip()
    return (text or title)[:160].rstrip()

def page(title, content, active, description="DSH Agent Course English edition"):
    path = "" if active in (None, "index.html") else active
    canonical = SITE + "en/" + path
    is_chapter = bool(active and re.match(r"^\d{2}-", active))
    alt_zh = SITE + ("chapters/" + active if is_chapter else path)
    desc = description if description and description != "DSH Agent Course English edition" else derive_description(content, title)
    desc = html.escape(desc)
    image = SITE + "assets/social-preview.png"
    schema = {
        "@context": "https://schema.org",
        "@type": "Course" if active in (None, "index.html") else "TechArticle",
        "name" if active in (None, "index.html") else "headline": ("DSH Agent Course" if active in (None, "index.html") else title),
        "description": html.unescape(desc),
        "url": canonical,
        "inLanguage": "en",
        "dateModified": TODAY,
        "isPartOf": {"@type": "Course", "name": "DSH Agent Course", "url": SITE},
        "provider": {"@type": "Organization", "name": "DSH Agent Course", "url": SITE},
        "author": {"@type": "Person", "name": "YuanCao1996", "url": "https://github.com/YuanCao1996"},
        "sameAs": "https://github.com/YuanCao1996/dsh-agent-course",
    }
    schema_json = json.dumps(schema, ensure_ascii=False).replace("</", "<\\/")
    mermaid_script = '<script defer src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"></script>' if 'class="mermaid"' in content else ''
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · DSH Agent Course</title>
<meta name="description" content="{desc}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="en" href="{canonical}">
<link rel="alternate" hreflang="zh-CN" href="{alt_zh}">
<link rel="alternate" hreflang="x-default" href="{canonical}">
<meta property="og:site_name" content="DSH Agent Course">
<meta property="og:type" content="{'article' if is_chapter else 'website'}">
<meta property="og:title" content="{html.escape(title)} · DSH Agent Course">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)} · DSH Agent Course">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{image}">
<script type="application/ld+json">{schema_json}</script>
<link rel="stylesheet" href="../assets/style.css">
</head>
<body data-root="">
<button class="menu-toggle" type="button" aria-label="Open navigation">☰</button>
<div class="layout">
{sidebar("", active)}
<main class="main">
<div class="topbar">
  <div class="breadcrumb"><a href="../index.html">DSH Agent Course</a></div>
  <div class="toplinks"><a class="lang" href="../index.html">中文</a><a class="github" href="https://github.com/YuanCao1996/dsh-agent-course" target="_blank" rel="noreferrer">GitHub ↗</a></div>
</div>
<article class="markdown">
{content}
</article>
<footer class="footer">
  <p>DSH Agent Course · English edition · MIT License</p>
  <p><a href="https://github.com/YuanCao1996/dsh-game-jinbao" target="_blank" rel="noreferrer">Project: Jinbao game agent</a></p>
</footer>
</main>
</div>
{mermaid_script}
<script src="../assets/search.js"></script>
<script src="../assets/site.js"></script>
</body>
</html>
"""

# landing
readme = open(os.path.join(SRC, "README.md"), encoding="utf-8").read()
body = render(readme)
body = re.sub(r'<h1([^>]*)>', r'<h1\1 class="hero-title">', body, count=1)
body = f'<section class="hero">{body.split("</h1>", 1)[0]}</h1></section>' + body.split("</h1>", 1)[1]
cards = "\n".join(
    f'<a class="chapter-card" href="{c["slug"]}.html"><span class="chapter-num">{c["slug"][:2]}</span><span class="chapter-name">{html.escape(c["title"])}</span><span class="chapter-arrow">→</span></a>'
    for c in chapters
)
body += f'<h2 id="all-chapters">All chapters</h2><div class="chapter-grid">{cards}</div>'
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(page("Course home", body, "index.html"))

# course overview
open(os.path.join(OUT, "course.html"), "w", encoding="utf-8").write(
    page("Course overview", render(open(os.path.join(SRC, "course", "README.md"), encoding="utf-8").read()), "course.html")
)

# chapters
for i, c in enumerate(chapters):
    content = render(open(c["path"], encoding="utf-8").read())
    prev_link = next_link = ""
    if i > 0:
        prev_link = f'<a class="prevnext prev" href="{chapters[i-1]["slug"]}.html">← {html.escape(chapters[i-1]["title"])}</a>'
    if i + 1 < len(chapters):
        next_link = f'<a class="prevnext next" href="{chapters[i+1]["slug"]}.html">{html.escape(chapters[i+1]["title"])} →</a>'
    content += f'<div class="prevnext-row">{prev_link}{next_link}</div>'
    open(os.path.join(OUT, c["slug"] + ".html"), "w", encoding="utf-8").write(
        page(c["title"], content, c["slug"] + ".html")
    )

# --- search index ---
search_items = []
for c in chapters:
    raw = open(c["path"], encoding="utf-8").read()
    headings = [line[2:].strip() for line in raw.splitlines() if line.startswith("## ")]
    body = re.sub(r"```.*?```", " ", raw, flags=re.S)
    body = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", body)
    body = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", body)
    body = re.sub(r"[#>*_`|-]", " ", body)
    body = re.sub(r"\s+", " ", body).strip()[:2400]
    search_items.append({
        "title": c["title"],
        "url": c["slug"] + ".html",
        "headings": headings,
        "text": body,
    })
open(os.path.join(OUT, "search-index.json"), "w", encoding="utf-8").write(json.dumps(search_items, ensure_ascii=False))

# simple pages
for slug, title, rel in [
    ("learning-paths", "Learning paths", "learning-paths.md"),
    ("glossary", "Glossary", "glossary.md"),
    ("prompt-injection-security", "Prompt injection and data security", "appendices/prompt-injection-security.md"),
    ("lumine2-case-study", "Lumine 2 case study", "appendices/lumine2-case-study.md"),
    ("dsh-source-audit", "DSH source audit", "appendices/dsh-source-audit.md"),
    ("interview-questions", "Interview questions", "appendices/interview-questions.md"),
    ("research-frontier", "Research frontier", "appendices/research-frontier.md"),
    ("media", "Video overview", "media.md"),
]:
    open(os.path.join(OUT, slug + ".html"), "w", encoding="utf-8").write(
        page(title, render(open(os.path.join(SRC, rel), encoding="utf-8").read()), slug + ".html")
    )

print("built English pages", len(chapters) + 6)
