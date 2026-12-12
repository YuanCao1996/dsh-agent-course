# -*- coding: utf-8 -*-
"""Submit the course sitemap URLs to IndexNow (Bing/Yandex/Seznam/Naver).
Google does not support IndexNow; use Search Console for Google.
"""
import os, re, json, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
SITE = "https://yuancao1996.github.io/dsh-agent-course/"
HOST = "yuancao1996.github.io"

key_file = None
for name in os.listdir(ROOT):
    if re.fullmatch(r"[0-9a-f]{32}\.txt", name):
        key_file = name
        break
if not key_file:
    raise SystemExit("No IndexNow key file (<32 hex>.txt) found at repo root")
key = open(os.path.join(ROOT, key_file), encoding="utf-8").read().strip()
sitemap = open(os.path.join(DOCS, "sitemap.xml"), encoding="utf-8").read()
urls = re.findall(r"<loc>([^<]+)</loc>", sitemap)
if not urls:
    raise SystemExit("No URLs found in docs/sitemap.xml")

payload = {
    "host": HOST,
    "key": key,
    "keyLocation": SITE + key_file,
    "urlList": urls,
}
req = urllib.request.Request(
    "https://api.indexnow.org/indexnow",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json; charset=utf-8"},
    method="POST",
)
try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        print("IndexNow status:", resp.status, "urls:", len(urls))
except urllib.error.HTTPError as e:
    print("IndexNow HTTP error:", e.code, e.read().decode("utf-8", "replace")[:300])
except Exception as e:
    print("IndexNow request failed:", e)
