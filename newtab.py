"""כל קישור לאתר אחר נפתח בלשונית חדשה, והאתר שלנו נשאר פתוח. רץ אחרון ב-build.py, ואפשר גם לבד: python3 newtab.py"""
import re, os
DOMAIN = "kohsher.com"
N = {"he": "נפתח בלשונית חדשה", "en": "Opens in a new tab", "fr": "S’ouvre dans un nouvel onglet"}
_D = DOMAIN.replace(".", r"\.")
# מאזין אחד לקישורים שנוצרים ב-JS
JS = ("<script id=\"ntj\">document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');"
      "if(a&&/^https?:/.test(a.href)&&a.host!=location.host&&!/(^|\\.)" + _D + "$/.test(a.host)){a.target='_blank';"
      "if(!/noopener/.test(a.rel))a.rel=(a.rel+' noopener').trim()}},true)</script>")
_A = re.compile(r'<a\s[^>]*?href="https?://(?!(?:[\w-]+\.)?' + _D + r')[^"]*"[^>]*>')

def _fix(m):
    t = m[0]
    if re.search(r'\starget=', t): return t
    r = re.search(r'\srel="([^"]*)"', t)
    if not r: t = t[:-1] + ' rel="noopener">'
    elif "noopener" not in r[1]: t = t.replace(r[0], ' rel="%s"' % (r[1] + " noopener").strip())
    return t[:-1] + ' target="_blank"' + ("" if "aria-describedby" in t else ' aria-describedby="nt"') + ">"

def run(root):
    n = 0
    for r, _, fs in os.walk(root):
        for f in fs:
            if not f.endswith(".html"): continue
            p = os.path.join(r, f); s = open(p, encoding="utf-8", newline="").read()
            if 'id="ntj"' in s or "</body>" not in s: continue
            parts = re.split(r"(<script.*?</script>)", s, flags=re.S)
            s = "".join(x if x.startswith("<script") else _A.sub(_fix, x) for x in parts)
            l = re.search(r'<html[^>]*\slang="(\w+)', s); l = l[1] if l else "he"
            i = s.rindex("</body>")
            s = s[:i] + '<p id="nt" hidden>%s</p>' % N.get(l, N["he"]) + JS + s[i:]
            open(p, "w", encoding="utf-8", newline="").write(s); n += 1
    print("newtab", n)

if __name__ == "__main__":
    run(os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs"))
