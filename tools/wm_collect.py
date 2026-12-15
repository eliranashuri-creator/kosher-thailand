"""Collects every Wikimedia image URL used in <img src/srcset> and <source srcset> across the built site
into tools/wm_images.json. The "Localize Wikimedia images" workflow downloads them as WebP into src/wm/."""
import glob, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ATTR = re.compile(r'\b(?:src|srcset)="([^"]+)"')
out = os.path.join(ROOT, "tools", "wm_images.json")
urls = set(json.load(open(out, encoding="utf-8"))) if os.path.exists(out) else set()
for f in glob.glob(os.path.join(ROOT, "docs", "**", "*.html"), recursive=True):
    h = open(f, encoding="utf-8").read()
    for m in ATTR.finditer(h):
        for part in html.unescape(m.group(1)).split(","):
            u = part.strip().split(" ")[0]
            if u.startswith("https://upload.wikimedia.org/"):
                urls.add(u)
json.dump(sorted(urls), open(out, "w", encoding="utf-8"), indent=0)
print(len(urls), "Wikimedia image URLs ->", out)
