"""Hebrew -> English page translation by segments (dictionary in data/en.json)."""
import re, json
from bs4 import BeautifulSoup, NavigableString, Tag, Comment
from urllib.parse import unquote, quote

HE = re.compile(r'[֐-׿]')
CONTAINER = {'div','section','article','header','footer','nav','ul','ol','table','tr','tbody','thead','details','figure','main','aside','form',
             'li','p','h1','h2','h3','h4','h5','td','th','dd','dt','dl','summary','label','button','a','blockquote','figcaption','caption','legend','select','option'}
ATTRS = ('title','alt','aria-label','placeholder','content','data-title','data-name','data-label','data-text','value','data-msg')
SKIP = {'script','style','svg','template'}

def norm(s):
    return re.sub(r'\s+', ' ', s).strip()

def has_he(x):
    return bool(HE.search(x.get_text() if isinstance(x, Tag) else str(x)))

def is_block_he(n):
    return isinstance(n, Tag) and n.name in CONTAINER and has_he(n)

def segments(el, cb):
    """cb(kind, text, setter). Walks body content, calls cb on each translatable unit."""
    for n in list(el.children):
        pass
    kids = list(el.children)
    if not any(is_block_he(k) or (isinstance(k, Tag) and k.find(lambda d: is_block_he(d))) for k in kids):
        # leaf: whole inner html
        if el.name not in SKIP and has_he(el):
            inner = ''.join(str(k) for k in kids if not isinstance(k, Comment))
            def setter(v, el=el):
                el.clear()
                frag = BeautifulSoup('<x>%s</x>' % v, 'html.parser').x
                for c in list(frag.children):
                    el.append(c.extract())
            cb('html', norm(inner), setter)
        return
    run = []
    def flush():
        if run and any(has_he(r) for r in run):
            html = norm(''.join(str(r) for r in run))
            first = run[0]
            nodes = list(run)
            def setter(v, nodes=nodes):
                frag = BeautifulSoup('<x> %s </x>' % v, 'html.parser').x
                anchor = nodes[0]
                for c in list(frag.children):
                    anchor.insert_before(c.extract())
                for nd in nodes:
                    nd.extract()
            cb('html', html, setter)
        run.clear()
    for k in kids:
        if isinstance(k, Comment):
            continue
        if isinstance(k, Tag) and (k.name in SKIP):
            flush(); continue
        if isinstance(k, Tag) and (is_block_he(k) or k.find(lambda d: is_block_he(d))):
            flush(); segments(k, cb)
        else:
            run.append(k)
    flush()

TAG = re.compile(r'<[^>]+>')
def mask(html):
    tags = []
    def rep(m):
        t = m.group(0)
        if t.startswith('</'):
            # closing: find matching open index
            name = t[2:-1].strip()
            for i in range(len(tags) - 1, -1, -1):
                if tags[i][1] == name and tags[i][2]:
                    tags[i] = (tags[i][0], name, False)
                    tags.append((t, name, None))
                    return '</%d>' % i
            tags.append((t, name, None))
            return '<%d/>' % (len(tags) - 1)
        name = re.match(r'<\s*([a-zA-Z0-9]+)', t).group(1).lower()
        void = t.endswith('/>') or name in ('img','br','hr','input','meta','link','source','wbr')
        tags.append((t, name, not void))
        return '<%d/>' % (len(tags) - 1) if void else '<%d>' % (len(tags) - 1)
    m = TAG.sub(rep, html)
    return m, [t[0] for t in tags]

def unmask(m, tags):
    opens = {}
    def rep(mm):
        tok = mm.group(0)
        n = int(re.search(r'\d+', tok).group(0))
        if tok.startswith('</'):
            # closing tag for open n: find the closing tag recorded after it
            name = re.match(r'<\s*([a-zA-Z0-9]+)', tags[n]).group(1)
            return '</%s>' % name
        return tags[n]
    return re.sub(r'</?\d+/?>', rep, m)

def walk_doc(soup, cb):
    """cb(kind, text, setter) for: body html, title, attributes, ld+json strings."""
    def hcb(kind, html, setter):
        m, tags = mask(html)
        cb('html', m, lambda v: setter(unmask(v, tags)))
    segments(soup.body, hcb)
    if soup.title and soup.title.string and HE.search(soup.title.string):
        t = soup.title
        cb('text', norm(t.string), lambda v, t=t: t.string.replace_with(v))
    for el in soup.find_all(True):
        for a in ATTRS:
            v = el.get(a)
            if isinstance(v, str) and HE.search(v):
                cb('text', norm(v), lambda nv, el=el, a=a: el.__setitem__(a, nv))
    for sc in soup.find_all('script', type='application/ld+json'):
        data = json.loads(sc.string)
        out = {}
        def tr(o):
            if isinstance(o, str):
                if HE.search(o):
                    res = []
                    cb('text', norm(o), lambda nv, res=res: res.append(nv))
                    return res[0] if res else o
                return o
            if isinstance(o, list): return [tr(x) for x in o]
            if isinstance(o, dict): return {k: tr(v) for k, v in o.items()}
            return o
        new = tr(data)
        sc.string = json.dumps(new, ensure_ascii=False)

NUM = re.compile(r'(<[^>]*>)|(\d+)')
def nmask(s):
    nums = []
    def rep(m):
        if m.group(1): return m.group(1)
        nums.append(m.group(2)); return '{n%d}' % (len(nums) - 1)
    return NUM.sub(rep, s), nums

def nunmask(s, nums):
    return re.sub(r'\{n(\d+)\}', lambda m: nums[int(m.group(1))] if int(m.group(1)) < len(nums) else m.group(0), s)

def translate_doc(soup, table, missing):
    def cb(kind, text, setter):
        key, nums = nmask(text)
        v = table.get(key)
        if v is None:
            missing.add(key); return
        setter(nunmask(v, nums))
    walk_doc(soup, cb)
