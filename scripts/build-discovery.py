# -*- coding: utf-8 -*-
"""Generate sitemap.xml, robots.txt and llms-full.txt for the course site."""
import os, re, html, datetime, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
SITE = "https://yuancao1996.github.io/dsh-agent-course/"
TODAY = datetime.date.today().isoformat()

pages = []
for base, _, files in os.walk(DOCS):
    for name in files:
        if not name.endswith(".html"):
            continue
        path = os.path.relpath(os.path.join(base, name), DOCS).replace("\\", "/")
        if path.startswith("en/"):
            loc = SITE + "en/" + ("" if path == "en/index.html" else path[3:])
            priority = "0.6"
        elif path == "index.html":
            loc = SITE
            priority = "1.0"
        elif path.startswith("chapters/"):
            loc = SITE + path
            priority = "0.9"
        elif path in ("interview-questions.html", "research-frontier.html", "course.html"):
            loc = SITE + path
            priority = "0.9"
        else:
            loc = SITE + path
            priority = "0.7"
        pages.append((loc, priority))

lines = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for loc, priority in sorted(pages, key=lambda x: (x[0].count("/"), x[0])):
    lines.append("  <url>")
    lines.append(f"    <loc>{html.escape(loc)}</loc>")
    lines.append(f"    <lastmod>{TODAY}</lastmod>")
    lines.append(f"    <changefreq>weekly</changefreq>")
    lines.append(f"    <priority>{priority}</priority>")
    lines.append("  </url>")
lines.append("</urlset>")
open(os.path.join(DOCS, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(lines) + "\n")

robots = f"""User-agent: *
Allow: /
Sitemap: {SITE}sitemap.xml

# AI and research agents are welcome.
User-agent: GPTBot
Allow: /
User-agent: OAI-SearchBot
Allow: /
User-agent: ChatGPT-User
Allow: /
User-agent: ClaudeBot
Allow: /
User-agent: Claude-SearchBot
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: Google-Extended
Allow: /
User-agent: CCBot
Allow: /
User-agent: Applebot-Extended
Allow: /
User-agent: Bytespider
Allow: /
"""
open(os.path.join(DOCS, "robots.txt"), "w", encoding="utf-8").write(robots)

# Compact machine-readable course inventory.
try:
    search = json.load(open(os.path.join(DOCS, "search-index.json"), encoding="utf-8"))
except FileNotFoundError:
    search = []
out = ["# DSH Agent Course — full inventory", "", f"Canonical: {SITE}", "Language: zh-CN, en", ""]
out.append("## Chinese chapters")
for item in search:
    out.append(f"- {item['title']}: {SITE}{item['url']}")
out.append("")
out.append("## Key pages")
for path in ["interview-questions.html", "research-frontier.html", "course.html", "learning-paths.html", "glossary.html"]:
    out.append(f"- {SITE}{path}")
out.append("")
out.append("## English edition")
out.append(f"- {SITE}en/")
out.append(f"- {SITE}en/interview-questions.html")
out.append(f"- {SITE}en/research-frontier.html")
out.append("")
out.append("## Citation")
out.append("- CITATION.cff: https://github.com/YuanCao1996/dsh-agent-course/blob/main/CITATION.cff")
out.append("- Repository: https://github.com/YuanCao1996/dsh-agent-course")
open(os.path.join(DOCS, "llms-full.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")

print("wrote sitemap, robots, llms-full", len(pages), "pages")
