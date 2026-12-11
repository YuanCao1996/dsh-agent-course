# -*- coding: utf-8 -*-
"""Render Mermaid blocks in the built course pages to static SVG.

Requires a local mermaid.min.js (default: ../.tmp/mermaid.js) and Chrome.
The output is stored in assets/mermaid plus a hash manifest. Build scripts
replace <div class="mermaid"> with the saved SVG, so Pages need no CDN JS.
"""
import os, re, hashlib, subprocess, json, html, sys, glob
import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
OUT = os.path.join(ROOT, "assets", "mermaid")
MERMAID = os.environ.get("MERMAID_JS", r"D:\work\DSH\.tmp\mermaid.js")
CHROME = os.environ.get("CHROME", r"C:\Program Files\Google\Chrome\Application\chrome.exe")
os.makedirs(OUT, exist_ok=True)

md = markdown.Markdown(extensions=["extra", "tables", "fenced_code", "toc", "sane_lists"])
pat = re.compile(r'<pre><code class="language-mermaid">(.*?)</code></pre>', re.S)
sources = {}
for path in glob.glob(os.path.join(ROOT, "**", "*.md"), recursive=True):
    if "/docs/" in path.replace("\\", "/") or "/node_modules/" in path.replace("\\", "/"):
        continue
    try:
        raw = open(path, encoding="utf-8").read()
    except UnicodeDecodeError:
        continue
    md.reset()
    rendered = md.convert(raw)
    for block in pat.findall(rendered):
        src = html.unescape(block)
        h = hashlib.sha1(src.encode("utf-8")).hexdigest()[:16]
        sources[h] = src
print("unique diagrams", len(sources))
if not sources:
    print("ERROR: no Mermaid blocks found; refusing to overwrite manifest", file=sys.stderr)
    sys.exit(1)

blocks = []
for h, src in sources.items():
    blocks.append(f'<div class="mermaid" id="d-{h}">{html.unescape(src)}</div>')
page = """<!doctype html><html><head><meta charset="utf-8">
<style>body{background:#fff;color:#000;font-family:sans-serif}</style></head><body>
""" + "\n".join(blocks) + """
<script src="file:///""" + MERMAID.replace("\\", "/") + """"></script>
<script>
mermaid.initialize({startOnLoad:false, theme:'dark'});
(async () => {
  await mermaid.run({querySelector: '.mermaid'});
  document.body.setAttribute('data-rendered','1');
})();
</script></body></html>"""
render_path = os.path.join(OUT, "_render.html")
open(render_path, "w", encoding="utf-8").write(page)
print("render page", render_path)

dump_path = os.path.join(OUT, "_dump.html")
cmd = [CHROME, "--headless=new", "--disable-gpu", "--allow-file-access-from-files",
       "--virtual-time-budget=60000", "--dump-dom",
       "file:///" + render_path.replace("\\", "/")]
with open(dump_path, "wb") as f:
    subprocess.run(cmd, stdout=f, stderr=subprocess.DEVNULL, timeout=180)
dump = open(dump_path, encoding="utf-8").read()
print("dump bytes", len(dump), "rendered", 'data-rendered="1"' in dump)

svgs = re.findall(r'<svg\b.*?</svg>', dump, re.S)
print("svg count", len(svgs))
if len(svgs) != len(sources):
    print("WARNING: svg count differs; mapping by order may be wrong", file=sys.stderr)

manifest = {}
for (h, _), svg in zip(sources.items(), svgs):
    # drop transient tooltip ids? keep as-is; each SVG is self-contained
    fn = h + ".svg"
    open(os.path.join(OUT, fn), "w", encoding="utf-8").write(svg)
    manifest[h] = fn
open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8").write(json.dumps(manifest, indent=2))
print("wrote", len(manifest), "svgs")
