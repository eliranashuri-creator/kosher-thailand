"""Downloads the Wikimedia images listed in tools/wm_images.json and saves each as WebP in src/wm/.
Runs in GitHub Actions (the build machine has no access to Wikimedia). Skips files that already exist.
Images keep their Wikimedia licence; the site keeps showing the credit next to each one."""
import hashlib, io, json, os, sys, time, urllib.request
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "src", "wm")
os.makedirs(OUT, exist_ok=True)
UA = "KohSherImageCache/1.0 (https://kohsher.com; site owner contact via site) python-urllib"

def name(u):
    return hashlib.sha1(u.encode()).hexdigest()[:16] + ".webp"

urls = json.load(open(os.path.join(ROOT, "tools", "wm_images.json"), encoding="utf-8"))
done = failed = 0
for u in urls:
    dst = os.path.join(OUT, name(u))
    if os.path.exists(dst):
        continue
    for attempt in range(3):
        try:
            req = urllib.request.Request(u, headers={"User-Agent": UA})
            data = urllib.request.urlopen(req, timeout=60).read()
            im = Image.open(io.BytesIO(data))
            im = im.convert("RGB")
            if im.width > 1280:
                im = im.resize((1280, round(im.height * 1280 / im.width)), Image.LANCZOS)
            im.save(dst, "WEBP", quality=72, method=6)
            done += 1
            break
        except Exception as ex:
            print("retry", attempt, u, ex, file=sys.stderr)
            time.sleep(3 * (attempt + 1))
    else:
        failed += 1
    time.sleep(0.4)  # be gentle with Wikimedia
print("downloaded", done, "failed", failed)
