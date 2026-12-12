# -*- coding: utf-8 -*-
import os, re, shutil, html, json, hashlib, datetime
import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
ASSETS = os.path.join(DOCS, "assets")
SITE = "https://yuancao1996.github.io/dsh-agent-course/"
TODAY = datetime.date.today().isoformat()
MERMAID_DIR = os.path.join(ROOT, "assets", "mermaid")
MERMAID_MANIFEST = {}
try:
    MERMAID_MANIFEST = json.load(open(os.path.join(MERMAID_DIR, "manifest.json"), encoding="utf-8"))
except FileNotFoundError:
    pass

chapter_dirs = sorted(
    d for d in os.listdir(os.path.join(ROOT, "course"))
    if os.path.isdir(os.path.join(ROOT, "course", d))
)
chapters = []
for slug in chapter_dirs:
    path = os.path.join(ROOT, "course", slug, "README.md")
    if not os.path.exists(path):
        continue
    text = open(path, encoding="utf-8").read()
    title = next((line[2:].strip() for line in text.splitlines() if line.startswith("# ")), slug)
    chapters.append({"slug": slug, "title": title, "path": path})

if os.path.exists(DOCS):
    shutil.rmtree(DOCS)
os.makedirs(os.path.join(DOCS, "chapters"), exist_ok=True)
os.makedirs(ASSETS, exist_ok=True)
if os.path.exists(ASSETS):
    shutil.rmtree(ASSETS)
shutil.copytree(os.path.join(ROOT, "assets"), ASSETS)
open(os.path.join(DOCS, ".nojekyll"), "w", encoding="utf-8").write("")

md = markdown.Markdown(extensions=["extra", "tables", "fenced_code", "toc", "sane_lists"])

def rewrite_links(text, prefix, page_kind):
    def repl(m):
        target = m.group(1)
        if re.match(r"^(https?:|mailto:|#)", target):
            return m.group(0)
        if target == "translations/en/README.md":
            return "](" + prefix + "en/index.html)"
        if target == "course/README.md":
            return "](" + prefix + "course.html)"
        # chapter links
        mm = re.search(r"(?:\.\./)*([a-z0-9-]+)/README\.md$", target)
        if mm:
            slug = mm.group(1)
            return "](" + (prefix + "chapters/" + slug + ".html" if page_kind == "root" else slug + ".html") + ")"
        # root-relative docs
        base_map = {
            "../../learning-paths.md": prefix + "learning-paths.html",
            "../../glossary.md": prefix + "glossary.html",
            "../../templates/chapter-template.md": prefix + "chapter-template.html",
            "../../SECURITY.md": prefix + "security.html",
            "../learning-paths.md": prefix + "learning-paths.html",
            "../glossary.md": prefix + "glossary.html",
            "../templates/chapter-template.md": prefix + "chapter-template.html",
            "../SECURITY.md": prefix + "security.html",
            "learning-paths.md": prefix + "learning-paths.html",
            "glossary.md": prefix + "glossary.html",
            "CONTRIBUTING.md": prefix + "contributing.html",
            "SECURITY.md": prefix + "security.html",
            "CHANGELOG.md": prefix + "changelog.html",
            "../templates/chapter-template.md": prefix + "chapter-template.html",
            "references/papers.md": prefix + "references-papers.html",
            "references/projects.md": prefix + "references-projects.html",
            "appendices/dsh-compatibility.md": prefix + "dsh-compatibility.html",
            "../references/papers.md": prefix + "references-papers.html",
            "../references/projects.md": prefix + "references-projects.html",
            "../appendices/dsh-compatibility.md": prefix + "dsh-compatibility.html",
            "appendices/prompt-injection-security.md": prefix + "prompt-injection-security.html",
            "../appendices/prompt-injection-security.md": prefix + "prompt-injection-security.html",
            "appendices/lumine2-case-study.md": prefix + "lumine2-case-study.html",
            "../appendices/lumine2-case-study.md": prefix + "lumine2-case-study.html",
            "dsh-source-audit.md": prefix + "dsh-source-audit.html",
            "appendices/dsh-source-audit.md": prefix + "dsh-source-audit.html",
            "../../appendices/dsh-source-audit.md": prefix + "dsh-source-audit.html",
            "../appendices/dsh-source-audit.md": prefix + "dsh-source-audit.html",
            "appendices/interview-questions.md": prefix + "interview-questions.html",
            "../../appendices/interview-questions.md": prefix + "interview-questions.html",
            "../appendices/interview-questions.md": prefix + "interview-questions.html",
            "appendices/research-frontier.md": prefix + "research-frontier.html",
            "../../appendices/research-frontier.md": prefix + "research-frontier.html",
            "../appendices/research-frontier.md": prefix + "research-frontier.html",
        }
        if target in base_map:
            return "](" + base_map[target] + ")"
        if target.startswith("assets/"):
            return "](" + prefix + target + ")"
        if target.startswith("../assets/"):
            return "](" + prefix + target[3:] + ")"
        if target.startswith("../../assets/"):
            return "](" + prefix + target[6:] + ")"
        return m.group(0)
    return re.sub(r"\]\(([^)]+)\)", repl, text)

def mermaidize(html_text):
    pattern = re.compile(r'<pre><code class="language-mermaid">(.*?)</code></pre>', re.S)
    return pattern.sub(lambda m: '<div class="mermaid">' + html.unescape(m.group(1)) + '</div>', html_text)

def static_mermaid(html_text):
    def repl(m):
        src = m.group(1)
        h = hashlib.sha1(src.encode("utf-8")).hexdigest()[:16]
        fn = MERMAID_MANIFEST.get(h)
        if fn:
            svg = open(os.path.join(MERMAID_DIR, fn), encoding="utf-8").read()
            return '<div class="mermaid-static">' + svg + '</div>'
        return m.group(0)
    return re.sub(r'<div class="mermaid">(.*?)</div>', repl, html_text, flags=re.S)

def optimize_media(html_text):
    """Use short MP4 loops for chapter diagrams; lazy-load all images."""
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

def render(markdown_text, prefix, page_kind):
    md.reset()
    text = rewrite_links(markdown_text, prefix, page_kind)
    return optimize_media(static_mermaid(mermaidize(md.convert(text))))

def sidebar(prefix, active=None):
    links = [
        ("index.html", "课程首页"),
        ("course.html", "课程总览"),
        ("learning-paths.html", "学习路径"),
        ("glossary.html", "术语表"),
        ("references-papers.html", "参考文献索引"),
        ("references-projects.html", "高赞项目索引"),
        ("interview-questions.html", "面试题索引"),
        ("research-frontier.html", "科研前沿"),
        ("dsh-compatibility.html", "DSH 兼容矩阵"),
        ("prompt-injection-security.html", "Prompt Injection 与数据安全"),
        ("lumine2-case-study.html", "Lumine 2 案例"),
        ("dsh-source-audit.html", "DSH 源码审计"),
        ("media.html", "视频导读"),
        ("chapter-template.html", "章节模板"),
    ]
    links += [("chapters/" + c["slug"] + ".html", c["title"]) for c in chapters]
    links += [("security.html", "安全边界"), ("contributing.html", "贡献指南"), ("changelog.html", "更新记录")]
    out = ['<aside class="sidebar">']
    out.append('<div class="brand"><a href="' + prefix + 'index.html"><span class="brand-mark">DSH</span><span>Agent Course</span></a></div>')
    out.append('<div class="nav-label">课程导航</div><nav class="nav">')
    for href, label in links:
        cls = ' class="active"' if active == href else ''
        out.append(f'<a href="{prefix}{href}"{cls}>{html.escape(label)}</a>')
    out.append('</nav>')
    out.append('<div class="search-box"><input id="course-search" type="search" placeholder="搜索章节…" autocomplete="off"><div id="search-results"></div></div>')
    out.append('<div class="sidebar-foot">阅读型课程<br>不提供可运行示例</div></aside>')
    return "".join(out)

def derive_description(content, title):
    text = re.sub(r"<[^>]+>", " ", content)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    if text.startswith(title):
        text = text[len(title):].strip()
    return (text or title)[:160].rstrip()

def page_html(title, content, prefix, active=None, description="DSH Agent Course"):
    path = "" if active in (None, "index.html") else active
    canonical = SITE + path
    is_article = bool(active and active.startswith("chapters/"))
    if is_article:
        alt_en = SITE + "en/" + os.path.basename(active)
    else:
        alt_en = SITE + "en/" + ("" if not active or active == "index.html" else active)
    alt_zh = canonical
    ogtype = "article" if is_article else "website"
    desc = description if description and description != "DSH Agent Course" else derive_description(content, title)
    desc = html.escape(desc)
    image = SITE + "assets/social-preview.png"
    schema = {
        "@context": "https://schema.org",
        "@type": "Course" if active in (None, "index.html") else "TechArticle",
        "name" if active in (None, "index.html") else "headline": ("DSH Agent Course" if active in (None, "index.html") else title),
        "description": html.unescape(desc),
        "url": canonical,
        "inLanguage": "zh-CN",
        "dateModified": TODAY,
        "isPartOf": {"@type": "Course", "name": "DSH Agent Course", "url": SITE},
        "provider": {"@type": "Organization", "name": "DSH Agent Course", "url": SITE},
        "author": {"@type": "Person", "name": "YuanCao1996", "url": "https://github.com/YuanCao1996"},
        "sameAs": "https://github.com/YuanCao1996/dsh-agent-course",
    }
    schema_json = json.dumps(schema, ensure_ascii=False).replace("</", "<\\/")
    mermaid_script = '<script defer src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"></script>' if 'class="mermaid"' in content else ''
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · DSH Agent Course</title>
<meta name="description" content="{desc}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="zh-CN" href="{alt_zh}">
<link rel="alternate" hreflang="en" href="{alt_en}">
<link rel="alternate" hreflang="x-default" href="{alt_zh}">
<meta property="og:site_name" content="DSH Agent Course">
<meta property="og:type" content="{ogtype}">
<meta property="og:title" content="{html.escape(title)} · DSH Agent Course">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)} · DSH Agent Course">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{image}">
<script type="application/ld+json">{schema_json}</script>
<link rel="stylesheet" href="{prefix}assets/style.css">
</head>
<body data-root="{prefix}">
<button class="menu-toggle" type="button" aria-label="打开导航">☰</button>
<div class="layout">
{sidebar(prefix, active)}
<main class="main">
<div class="topbar">
  <div class="breadcrumb"><a href="{prefix}index.html">DSH Agent Course</a></div>
  <div class="toplinks"><a class="lang" href="{prefix}en/index.html">English</a><a class="github" href="https://github.com/YuanCao1996/dsh-agent-course" target="_blank" rel="noreferrer">GitHub ↗</a></div>
</div>
<article class="markdown">
{content}
</article>
<footer class="footer">
  <p>DSH Agent Course · 阅读型课程 · MIT License</p>
  <p><a href="https://github.com/YuanCao1996/dsh-game-jinbao" target="_blank" rel="noreferrer">本项目：金宝游戏 Agent</a></p>
</footer>
</main>
</div>
{mermaid_script}
<script src="{prefix}assets/search.js"></script>
<script src="{prefix}assets/site.js"></script>
</body>
</html>
"""

# --- landing ---
readme = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
landing_body = render(readme, "", "root")
landing_body = re.sub(r'<h1([^>]*)>', r'<h1\1 class="hero-title">', landing_body, count=1)
landing_body = f'<section class="hero">{landing_body.split("</h1>", 1)[0]}</h1></section>' + landing_body.split("</h1>", 1)[1]
cards = "\n".join(
    f'<a class="chapter-card" href="chapters/{c["slug"]}.html"><span class="chapter-num">{c["slug"][:2]}</span><span class="chapter-name">{html.escape(c["title"])}</span><span class="chapter-arrow">→</span></a>'
    for c in chapters
)
landing_content = landing_body + f'<h2 id="all-chapters">全部章节</h2><div class="chapter-grid">{cards}</div>'
open(os.path.join(DOCS, "index.html"), "w", encoding="utf-8").write(
    page_html("课程首页", landing_content, "", "index.html", "从 0 到 1 学习 Agent 开发与 DSH 插件")
)

# --- course overview ---
course_md = open(os.path.join(ROOT, "course", "README.md"), encoding="utf-8").read()
open(os.path.join(DOCS, "course.html"), "w", encoding="utf-8").write(
    page_html("课程总览", render(course_md, "", "root"), "", "course.html")
)

# --- chapters ---
for index, c in enumerate(chapters):
    text = open(c["path"], encoding="utf-8").read()
    content = render(text, "../", "chapter")
    prev_link = next_link = ""
    if index > 0:
        prev_link = f'<a class="prevnext prev" href="{chapters[index-1]["slug"]}.html">← {html.escape(chapters[index-1]["title"])}</a>'
    if index + 1 < len(chapters):
        next_link = f'<a class="prevnext next" href="{chapters[index+1]["slug"]}.html">{html.escape(chapters[index+1]["title"])} →</a>'
    content += f'<div class="prevnext-row">{prev_link}{next_link}</div>'
    open(os.path.join(DOCS, "chapters", c["slug"] + ".html"), "w", encoding="utf-8").write(
        page_html(c["title"], content, "../", "chapters/" + c["slug"] + ".html")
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
        "url": "chapters/" + c["slug"] + ".html",
        "headings": headings,
        "text": body,
    })
open(os.path.join(DOCS, "search-index.json"), "w", encoding="utf-8").write(json.dumps(search_items, ensure_ascii=False))

# --- simple pages ---
simple = [
    ("learning-paths", "学习路径", "learning-paths.md"),
    ("glossary", "术语表", "glossary.md"),
    ("security", "安全边界", "SECURITY.md"),
    ("contributing", "贡献指南", "CONTRIBUTING.md"),
    ("changelog", "更新记录", "CHANGELOG.md"),
    ("chapter-template", "章节模板", "templates/chapter-template.md"),
    ("references-papers", "参考文献索引", "references/papers.md"),
    ("references-projects", "高赞项目索引", "references/projects.md"),
    ("interview-questions", "面试题索引", "appendices/interview-questions.md"),
    ("research-frontier", "科研前沿", "appendices/research-frontier.md"),
    ("dsh-compatibility", "DSH 兼容矩阵", "appendices/dsh-compatibility.md"),
    ("prompt-injection-security", "Prompt Injection 与数据安全", "appendices/prompt-injection-security.md"),
    ("lumine2-case-study", "Lumine 2 案例拆解", "appendices/lumine2-case-study.md"),
    ("dsh-source-audit", "DSH 源码对照审计", "appendices/dsh-source-audit.md"),
    ("media", "视频与 GIF 导读", "media.md"),
]
for slug, title, rel in simple:
    path = os.path.join(ROOT, rel)
    text = open(path, encoding="utf-8").read()
    content = render(text, "", "root")
    open(os.path.join(DOCS, slug + ".html"), "w", encoding="utf-8").write(
        page_html(title, content, "", slug + ".html")
    )

# --- copy raw text for discovery ---
for name in ["llms.txt", "LICENSE"]:
    shutil.copyfile(os.path.join(ROOT, name), os.path.join(DOCS, name))
# IndexNow key file: <32 hex>.txt at repo root, served at site root.
for name in os.listdir(ROOT):
    if re.fullmatch(r"[0-9a-f]{32}\.txt", name):
        shutil.copyfile(os.path.join(ROOT, name), os.path.join(DOCS, name))
print("built docs:", len(chapters) + 7, "html pages")
