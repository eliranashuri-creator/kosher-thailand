#!/usr/bin/env python3
"""בונה את האתר הסטטי 'KohSher' לתיקיית docs/ (GitHub Pages)."""
import json, os, re, shutil, html
from urllib.parse import quote_plus, unquote_plus

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "docs")
CFG = json.load(open(os.path.join(ROOT, "data/config.json"), encoding="utf-8"))
DESTS = json.load(open(os.path.join(ROOT, "data/destinations.json"), encoding="utf-8"))
P = json.load(open(os.path.join(ROOT, "data/places.json"), encoding="utf-8"))
P["hotels"] = [h for h in P["hotels"] if h.get("booking_slug")]  # עובדים רק עם Booking
AREAS = json.load(open(os.path.join(ROOT, "data/areas.json"), encoding="utf-8"))
BASE = CFG["base_path"].rstrip("/")
URL = CFG["base_url"].rstrip("/")
AFF = CFG["affiliate"]
UPD = CFG["updated"]
UPD_HE = "{}.{}.{}".format(*reversed(UPD.split("-")))
# שנה בכותרות: מדצמבר כבר השנה הבאה (מתכננים קדימה)
YEAR = int(UPD[:4]) + (1 if UPD[5:7] == "12" else 0)
# תרגומים שנבנים יחד עם הטקסט: L3(עברית, אנגלית, צרפתית) מחזיר עברית ורושם את התרגום
AUTO = {}
def L3(he, en, fr):
    AUTO[he] = (en, fr)
    return he
def L3J(parts, sep=" "):
    """מחבר כמה מחרוזות L3 למשפט אחד ורושם גם את התרגום המחובר."""
    parts = [p for p in parts if p]
    return L3(sep.join(parts), sep.join(AUTO.get(p, (p, p))[0] for p in parts), sep.join(AUTO.get(p, (p, p))[1] for p in parts))
def REG(key, en, fr):
    AUTO[key] = (en, fr)
import sys as _sys
_sys.path.insert(0, os.path.join(ROOT, "tools"))
from i18n import nmask as _nmask, nunmask as _nunmask
_TBL = {L: json.load(open(os.path.join(ROOT, "data/%s.json" % L), encoding="utf-8")) for L in ("en", "fr")}
def TRL(x, L):
    """תרגום מחרוזת קיימת (שמות, כתובות) מהמילון, לשימוש בתוך L3."""
    if not x: return x
    k, nums = _nmask(x.strip())
    return _nunmask(_TBL[L][k], nums) if k in _TBL[L] else x
import hashlib
ASSET_V = hashlib.md5(b"".join(open(os.path.join(ROOT, f), "rb").read() for f in ["src/style.css", "src/chat.css", "src/chat.js", "src/app.js", "src/guide.js", "src/pack.js", "data/places.json", "data/destinations.json"] + sorted("src/illus/" + x for x in os.listdir(os.path.join(ROOT, "src/illus")) if not x.startswith(".")))).hexdigest()[:8]

def ltr(t):
    return re.sub(r"(\+?\d[\d ]{7,}\d)", r'<bdi dir="ltr">\1</bdi>', t)

def e(s):
    return html.escape(str(s if s is not None else ""), quote=True)

REGIONS = {
    "north":   {"name": "הצפון", "color": "var(--north)", "fill": "#7FA58B",
                "blurb": "הרים ירוקים, מקדשים, שווקי לילה ומזג אוויר נעים יותר. כאן עושים טרקים, נוסעים על אופנוע בכבישים מפותלים ונחים בעיירות קטנות.",
                "season": "עונה מומלצת: נובמבר עד פברואר"},
    "central": {"name": "המרכז", "color": "var(--central)", "fill": "#E3A94E",
                "blurb": "בנגקוק היא שער הכניסה לתאילנד ובה התשתית היהודית הגדולה במדינה. פטאיה, עיר החוף הקרובה, נמצאת שעתיים נסיעה משם.",
                "season": "עונה מומלצת: נובמבר עד מרץ"},
    "gulf":    {"name": "מפרץ תאילנד", "color": "var(--gulf)", "fill": "#6FAFB3",
                "blurb": "האיים של הצד המזרחי: קוסמוי עם התשתית הכשרה העשירה ביותר בתאילנד, וקופנגן במרחק שייט קצר. העונה כאן הפוכה לאנדמן, והגשם מגיע בעיקר באוקטובר-נובמבר.",
                "season": "עונה מומלצת: ינואר עד ספטמבר"},
    "andaman": {"name": "ים אנדמן", "color": "var(--andaman)", "fill": "#C97A63",
                "blurb": "החוף המערבי: פוקט הגדולה וקראבי עם צוקי הגיר והאיים. שייט לאיי פי פי, שנורקלינג ושקיעות לים הפתוח.",
                "season": "עונה מומלצת: נובמבר עד אפריל"},
}
REGION_ORDER = ["north", "central", "gulf", "andaman"]
LV = {
    "mehadrin": ("מהדרין - חב״ד", "mehadrin"),
    "igud": ("רגילה - איגוד הרבנים", "igud"),
    "verify": ("לאימות", "verify"),
    "products": ("מוצרים בהכשר", "igud"),
}
HERO = {
    "u": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/70/Railay%2C_Krabi%2C_Boat%2C_Thailand.jpg/1920px-Railay%2C_Krabi%2C_Boat%2C_Thailand.jpg",
    "alt": "סירת לונגטייל בחוף ריילי, קראבי", "by": "Argenberg", "lic": "CC BY 4.0",
    "src": "https://commons.wikimedia.org/wiki/File:Railay,_Krabi,_Boat,_Thailand.jpg",
}

# הסרט בדף הבית (src/film, src/film.js): תמונת הסירה נטענת עם הדף, הווידאו רק כשמתחילים לנגן
FILM_V = hashlib.md5(b"".join(open(os.path.join(ROOT, "src", f), "rb").read() for f in ["film.js", "film/film-wide.mp4", "film/film-tall.mp4", "film/boat-1600.webp", "film/boat-m720.webp"])).hexdigest()[:8]
FILM_TALL = "(max-width:700px) and (orientation:portrait)"
FILM = lambda f: "%s/assets/film/%s?v=%s" % (BASE, f, FILM_V)

def _wm_name(u):
    return hashlib.sha1(u.encode()).hexdigest()[:16] + ".webp"

def localize_wm_images():
    """תמונות ויקימדיה שכבר הורדו ל-src/wm (ב-GitHub Actions) מוגשות מהאתר עצמו כ-WebP.
    מחליף רק src/srcset של תמונות; og:image ו-JSON-LD נשארים עם הכתובת המקורית."""
    src = os.path.join(ROOT, "src", "wm")
    if not os.path.isdir(src) or os.environ.get("WM_LOCAL") == "0":
        return
    have = set(os.listdir(src))
    shutil.copytree(src, os.path.join(OUT, "assets", "wm"), dirs_exist_ok=True)
    attr = re.compile(r'\b(src|srcset)="([^"]+)"')
    def fix_val(v):
        parts = []
        for part in v.split(","):
            bits = part.strip().split(" ", 1)
            u = bits[0].replace("&amp;", "&")
            if u.startswith("https://upload.wikimedia.org/") and _wm_name(u) in have:
                bits[0] = "%s/assets/wm/%s" % (BASE, _wm_name(u))
            parts.append(" ".join(bits))
        return ", ".join(parts)
    n = 0
    for r, _, fs in os.walk(OUT):
        for f in fs:
            if not f.endswith(".html"):
                continue
            p = os.path.join(r, f)
            t = open(p, encoding="utf-8").read()
            if "upload.wikimedia.org" not in t:
                continue
            t2 = attr.sub(lambda m: '%s="%s"' % (m.group(1), fix_val(m.group(2))), t)
            if t2 != t:
                if "upload.wikimedia.org/wikipedia" not in re.sub(r'<meta[^>]*>|<script type="application/ld\+json">.*?</script>', "", t2, flags=re.S):
                    t2 = t2.replace('<link rel="preconnect" href="https://upload.wikimedia.org">\n', "")
                open(p, "w", encoding="utf-8").write(t2)
                n += 1
    print("localized Wikimedia images in", n, "pages")

def thumb(u, w):
    """Wikimedia thumbnail URL ברוחב אחר. upload.wikimedia.org מגיש thumbnails."""
    u = u.replace("://thumb.wikimedia.org/", "://upload.wikimedia.org/")
    return re.sub(r"/\d+px-", "/%dpx-" % w, u)

for d in DESTS:
    d["img"]["u"] = thumb(d["img"]["u"], 1280)

# ---------- affiliate links ----------
def booking(q):
    u = "https://www.booking.com/searchresults.he.html?ss=" + quote_plus(q)
    return u + ("&aid=" + AFF["booking_aid"] if AFF["booking_aid"] else "")
def agoda(q):
    u = "https://www.agoda.com/he-il/search?textToSearch=" + quote_plus(q)
    return u + ("&cid=" + AFF["agoda_cid"] if AFF["agoda_cid"] else "")
def klook(q):
    u = "https://www.klook.com/he/search/result/?query=" + quote_plus(q)
    return u + ("&aid=" + AFF["klook_aid"] if AFF["klook_aid"] else "")
TP = CFG.get("travelpayouts", {})
def tp(prog, u):
    """קישור שותפים של Travelpayouts (tp.media) ליעד מדויק."""
    pr = TP[prog]
    return "https://tp.media/r?campaign_id=%d&marker=%s&p=%d&trs=%s&u=%s" % (pr["campaign_id"], TP["marker"], pr["p"], TP["trs"], quote_plus(u))
def klook_activity(aid):
    return tp("klook", "https://www.klook.com/en-US/activity/%d/" % aid)
def klook_airport(code):
    return tp("klook", "https://www.klook.com/en-US/airport-transfers/service/%s/" % code)
YESIM = tp("yesim", "https://yesim.tech/he/country/thailand/") if TP else ""
AIRPORT = {"bangkok": "bkk-suvarnabhumi-airport", "pattaya": "bkk-suvarnabhumi-airport", "phuket": "hkt-phuket-international-airport",
           "koh-samui": "usm-samui-airport", "chiang-mai": "cnx-chiang-mai-international-airport", "krabi": "kbv-krabi-airport"}
def gyg(q):
    u = "https://www.getyourguide.com/s/?q=" + quote_plus(q)
    return u + ("&partner_id=" + AFF["gyg_partner_id"] if AFF["gyg_partner_id"] else "")
# שפת אתרי השותפים: עברית כשיש (Booking, Yesim), אחרת אנגלית; בדפי en/fr - בשפת הדף
PARTNER_LANG = {
    "en": [("yesim.tech/he/", "yesim.tech/")],
    "fr": [("yesim.tech/he/", "yesim.tech/fr/"), ("klook.com/en-US/", "klook.com/fr/"), ("kiwitaxi.com/en/", "kiwitaxi.com/fr/"),
           ("bikesbooking.com/en/", "bikesbooking.com/fr/"), ("12go.asia/en", "12go.asia/fr")],
}
def partner_lang(h, L):
    if not h or L not in PARTNER_LANG: return h
    def sw(u):
        for a, b in PARTNER_LANG[L]: u = u.replace(a, b)
        return u
    if "tp.media/r?" in h and "&u=" in h:
        base, u = h.split("&u=", 1)
        return base + "&u=" + quote_plus(sw(unquote_plus(u)))
    return sw(h)
def twelvego(frm=None, to=None):
    """כל קישורי 12Go עוברים כאן. כשהתוכנית תאושר ב-Travelpayouts מוסיפים 'twelvego' ל-config וכולם עוברים אוטומטית."""
    slug = lambda s: s.lower().replace(" ", "-")
    u = "https://12go.asia/en/travel/%s/%s" % (slug(frm), slug(to)) if frm else "https://12go.asia/en"
    if TP.get("twelvego"): return tp("twelvego", u)
    return u + ("?z=" + AFF["twelvego_z"] if AFF["twelvego_z"] else "")
def tp_tpl(prog):
    """תבנית tp.media עם {url} - ה-JS משלים את הקישור עם התאריכים שהמטייל בחר."""
    pr = TP[prog]
    return "https://tp.media/r?campaign_id=%d&marker=%s&p=%d&trs=%s&u={url}" % (pr["campaign_id"], TP["marker"], pr["p"], TP["trs"])
def flights(route):
    """route: 'TLV-BKK-r' (הלוך-חזור) או 'BKK-HKT' (כיוון אחד). ה-href הבסיסי נפתח בעוד 30 יום; ה-JS מחליף לתאריכים שנבחרו."""
    import datetime
    p = route.split("-"); t = datetime.date.fromisoformat(UPD) + datetime.timedelta(days=30)
    while t.weekday() in (4, 5): t += datetime.timedelta(days=1)  # לא בשישי או בשבת
    r = t + datetime.timedelta(days=14)
    path = p[0] + t.strftime("%d%m") + p[1] + (r.strftime("%d%m") if len(p) > 2 else "") + "2"
    return tp("aviasales", "https://www.aviasales.com/search/" + path)
KIWI = {"bangkok": "suvarnabhumi-airport", "pattaya": "suvarnabhumi-airport", "phuket": "phuket/routes", "krabi": "krabi/routes",
        "koh-samui": "ko-samui-city/routes", "koh-phangan": "ko-samui-city/routes"}
def kiwitaxi(slug):
    return tp("kiwitaxi", "https://kiwitaxi.com/en/thailand/" + KIWI.get(slug, ""))
BIKES = {"bangkok": "Bangkok", "pattaya": "Pattaya", "phuket": "Phuket", "krabi": "Krabi", "koh-samui": "Ko-Samui", "chiang-mai": "Chiang-Mai"}
CARS = {"phuket": "phuket", "krabi": "krabi", "koh-samui": "samui", "chiang-mai": "chiangmai", "pai": "chiangmai", "pattaya": "pattaya"}
def cars(slug):
    return tp("localrent", "https://localrent.com/en/thailand/%s/" % CARS[slug])
def bikes(slug):
    return tp("bikesbooking", "https://bikesbooking.com/en/rent-a-motorcycle-in-%s/" % BIKES[slug])
FLY = {"bangkok": ("TLV-BKK-r", "טיסות מישראל לבנגקוק", "ישירות ובקונקשן. משווים מחירים בין כל החברות ונפתח ישר על התאריכים שבחרתם."),
       "pattaya": ("TLV-BKK-r", "טיסות מישראל לבנגקוק", "פטאיה נמצאת כשעתיים נסיעה משדה סוברנבהומי. משווים מחירים בין כל החברות."),
       "phuket": ("BKK-HKT", "טיסה מבנגקוק לפוקט", "כשעה וחצי טיסה, הרבה טיסות ביום. משווים מחירים בין כל החברות."),
       "krabi": ("BKK-KBV", "טיסה מבנגקוק לקראבי", "כשעה וחצי טיסה לשדה של קראבי. משווים מחירים בין כל החברות."),
       "koh-samui": ("BKK-USM", "טיסה מבנגקוק לקוסמוי", "כשעה טיסה. הטיסות לקוסמוי יקרות יחסית, כדאי להשוות מוקדם."),
       "koh-phangan": ("BKK-USM", "טיסה מבנגקוק לקוסמוי", "אין שדה בקופנגן. טסים לקוסמוי וממשיכים במעבורת."),
       "chiang-mai": ("BKK-CNX", "טיסה מבנגקוק לצ'יאנג מאי", "כשעה ורבע טיסה. משווים מחירים בין כל החברות."),
       "pai": ("BKK-CNX", "טיסה מבנגקוק לצ'יאנג מאי", "אין שדה בפאי. טסים לצ'יאנג מאי וממשיכים במיניוואן."),
       }
def klook_city(en):
    return tp("klook", "https://www.klook.com/en-US/search/result/?query=" + quote_plus(en + " Thailand"))
def transfer_url(slug):
    return kiwitaxi(slug) if slug in KIWI else (klook_airport(AIRPORT[slug]) if slug in AIRPORT else "")
def fly_attr(route):
    return 'href="%s" data-fly="%s" data-tpl="%s"' % (e(flights(route)), route, e(tp_tpl("aviasales")))
APTS = [("BKK", "בנגקוק - סוברנבהומי", "Bangkok - Suvarnabhumi", "Bangkok - Suvarnabhumi"), ("DMK", "בנגקוק - דון מואנג", "Bangkok - Don Mueang", "Bangkok - Don Mueang"),
        ("HKT", "פוקט", "Phuket", "Phuket"), ("USM", "קוסמוי", "Koh Samui", "Koh Samui"), ("CNX", "צ'יאנג מאי", "Chiang Mai", "Chiang Mai"),
        ("KBV", "קראבי", "Krabi", "Krabi"), ("URT", "סוראט תאני (מעבורות לקוסמוי וקופנגן)", "Surat Thani (ferries to Samui and Phangan)", "Surat Thani (ferries pour Samui et Phangan)"),
        ("CEI", "צ'יאנג ראי", "Chiang Rai", "Chiang Rai"), ("UTP", "פטאיה - אוטפאו", "Pattaya - U-Tapao", "Pattaya - U-Tapao")]
def fly_search(frm="BKK", to="HKT"):
    REG("תאריך<0/>", "Date<0/>", "Date<0/>")
    REG("נוסעים<0><1>{n0}</1><3>{n1}</3><5>{n2}</5><7>{n3}</7><9>{n4}</9><11>{n5}</11></0>", "Passengers<0><1>{n0}</1><3>{n1}</3><5>{n2}</5><7>{n3}</7><9>{n4}</9><11>{n5}</11></0>", "Passagers<0><1>{n0}</1><3>{n1}</3><5>{n2}</5><7>{n3}</7><9>{n4}</9><11>{n5}</11></0>")
    opt = lambda sel: "".join('<option value="%s"%s>%s</option>' % (c, " selected" if c == sel else "", e(L3(h, en, fr))) for c, h, en, fr in APTS)
    return (f'<form class="flysearch card" data-flysearch data-tpl="{e(tp_tpl("aviasales"))}"><h3 class="ic ic-flight">' + L3("חיפוש טיסות פנים בתאילנד", "Search domestic flights in Thailand", "Rechercher des vols intérieurs en Thaïlande") + '</h3>'
            + '<div class="fsgrid"><label>' + L3("מ-", "From", "De") + f'<select name="f">{opt(frm)}</select></label><label>' + L3("אל", "To", "Vers") + f'<select name="t">{opt(to)}</select></label>'
            + '<label>' + L3("תאריך", "Date", "Date") + '<input type="date" name="d"></label><label>' + L3("נוסעים", "Passengers", "Passagers") + '<select name="a">' + "".join('<option%s>%d</option>' % (" selected" if i == 2 else "", i) for i in range(1, 7)) + '</select></label></div>'
            + '<button class="btn pri" type="submit">' + L3("להשוואת מחירים", "Compare prices", "Comparer les prix") + '</button><p class="small muted">' + L3("משווים בין כל חברות התעופה, כולל לואו-קוסט. שימו לב לתוספת על מזוודה.", "Compare every airline, including low-cost. Watch out for baggage fees.", "Comparez toutes les compagnies, low-cost comprises. Attention aux frais de bagages.") + '</p></form>')
def attr_url(x):
    return klook_activity(x["klook"]) if x.get("klook") else tp("klook", "https://www.klook.com/en-US/search/result/?query=" + quote_plus(x.get("q") or x["name"]))
def hotel_img(h):
    if h.get("photo"): return h["photo"]
    ar = AREAS.get(h.get("area") or "")
    return thumb(ar["u"], 500) if ar else ""
def kit_data(slug):
    return {"fly": FLY[slug][0], "tpl": tp_tpl("aviasales"), "transfer": transfer_url(slug), "bikes": bikes(slug) if slug in BIKES else "", "esim": YESIM}
KIT_IC = {"טיסות": "flight", "הסעה מהשדה": "transfer", "להתנייד בעצמכם": "scooter", "רכב שכור": "car", "אינטרנט": "esim", "אוטובוס, רכבת ומעבורת": "ticket"}
def kit(eyebrow, title, text, href, brand, fly=None):
    extra = (' data-fly="%s" data-tpl="%s"' % (fly, e(tp_tpl("aviasales")))) if fly else ""
    return f'<a class="card linkcard kit" href="{e(href)}" {SP}{extra}><span class="eyebrow ic ic-{KIT_IC.get(eyebrow, "tours")}">{eyebrow}</span><h3>{title}</h3><p>{text}</p><span class="more">ל-<bdi>{brand}</bdi> ←</span></a>'

def booking_hotel(slug):
    u = "https://www.booking.com/hotel/th/%s.he.html" % slug
    return u + ("?aid=" + AFF["booking_aid"] if AFF["booking_aid"] else "")
def agoda_hotel(hid, path=None):
    """עמוד המלון עצמו ב-Agoda כשיש נתיב מאומת; אחרת קישור השותפים הרשמי (hid) שמציג את המלון ראשון."""
    if path:
        u = "https://www.agoda.com" + path + "?hotel_id=%d" % hid
        return u + ("&cid=" + AFF["agoda_cid"] if AFF["agoda_cid"] else "")
    u = "https://www.agoda.com/he-il/partners/partnersearch.aspx?hid=%d" % hid
    return u + ("&cid=" + AFF["agoda_cid"] if AFF["agoda_cid"] else "")
def aff_wrap(u):
    """עוטף קישור Agoda בתבנית CJ כשהיא מוגדרת."""
    w = AFF.get("agoda_wrap")
    return w.replace("{url}", quote_plus(u)) if w and "agoda.com" in u else u
def aff_data(u):
    return (' data-raw="%s" data-wrap="%s"' % (e(u), e(AFF["agoda_wrap"]))) if AFF.get("agoda_wrap") and "agoda.com" in u else ""
# Stay22 קורא לחיפוש ב-Booking על שם המקום הקרוב לנקודה. בקראבי זה יצא הוסטל מסיבות, אז הנקודה זזה כ-170 מ' ויוצא "Ao Nang"
NEAR_FIX = {(8.035723, 98.833289): (8.0369, 98.8323)}
def booking_near(lat, lon, meters=1000):
    """חיפוש Booking סביב נקודה מדויקת, מסונן לרדיוס וממוין לפי מרחק."""
    lat, lon = NEAR_FIX.get((round(lat, 6), round(lon, 6)), (lat, lon))
    u = ("https://www.booking.com/searchresults.he.html?dest_type=latlong&latitude=%.6f&longitude=%.6f"
         "&order=distance_from_search&nflt=distance%%3D%d" % (lat, lon, meters))
    return u + ("&aid=" + AFF["booking_aid"] if AFF["booking_aid"] else "")
def map_near(lat, lon, camp="kohsher-map"):
    """מפת Stay22 (קישור שותפים) של המלונות סביב נקודה מדויקת. חיפוש Booking דרך Stay22 מאבד את הסינון לפי מרחק, המפה לא."""
    lat, lon = NEAR_FIX.get((round(lat, 6), round(lon, 6)), (lat, lon))
    return ("https://www.stay22.com/embed/gm?aid=kosherguides&campaign=%s&lat=%.5f&lng=%.5f&zoom=15&showhotels=true&maincolor=0b6e5b&hidelanguage=true&viewmode=map&ljs=en&currency=ILS" % (camp, lat, lon))
def dist_m(a, b, c, d):
    import math
    R = 6371000; p1, p2 = math.radians(a), math.radians(c)
    x = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(d - b) / 2) ** 2
    return 2 * R * math.asin(math.sqrt(x))

def gmaps(q):
    return "https://www.google.com/maps/search/?api=1&hl=iw&query=" + quote_plus(q)
SP = 'target="_blank" rel="sponsored nofollow noopener"'
EXT = 'target="_blank" rel="noopener"'

def tel(p):
    return "tel:" + re.sub(r"[^\d+]", "", p)
WA_HELLO = "היי, הגעתי אליכם דרך אתר KohSher.com"
WA_ICON = ('<svg class="waic" width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path fill="#25D366" d="M12 2a10 10 0 00-8.6 15.1L2 22l5-1.3A10 10 0 1012 2z"/>'
           '<path fill="#fff" d="M17.3 14.6c-.3-.1-1.7-.8-1.9-.9-.3-.1-.5-.1-.7.1l-.9 1.1c-.2.2-.3.2-.6.1a7.6 7.6 0 01-3.8-3.3c-.3-.5.3-.5.8-1.6.1-.2 0-.4 0-.5l-.9-2.1c-.2-.5-.4-.5-.6-.5h-.5a1 1 0 00-.7.3 3 3 0 00-.9 2.2 5.2 5.2 0 001.1 2.8 11.9 11.9 0 004.6 4c1.7.7 2.4.8 3.2.7.5-.1 1.7-.7 1.9-1.4.2-.7.2-1.2.2-1.4-.1-.1-.3-.2-.6-.3z"/></svg>')

def wa_link(p, text=WA_HELLO):
    w = wa(p)
    return (w + "?text=" + quote_plus(text)) if w else None

def wa(p):
    digits = re.sub(r"\D", "", p)
    # מספרי סלולר תאילנדיים: 66 + 6/8/9
    if digits.startswith("66") and len(digits) >= 11 and digits[2] in "689":
        return "https://wa.me/" + digits
    return None

# ---------- SVG ----------
LOGO_SVG = open(os.path.join(ROOT, "src/brand/logo.svg"), encoding="utf-8").read()
LOGO = LOGO_SVG.replace('<svg xmlns="http://www.w3.org/2000/svg" ', '<svg width="44" height="44" aria-hidden="true" ', 1).replace(' role="img" aria-label="תאילנד כשרה - Kosher Thailand"', '')
ICON = {
    "home": '<path d="M3 9.5L10 4l7 5.5V17H12v-5H8v5H3z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
    "map": '<path d="M2 5l5-2 6 2 5-2v12l-5 2-6-2-5 2z M7 3v12 M13 5v12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
    "candle": '<path d="M10 2c1.6 2 1.6 3.4 0 4.6-1.6-1.2-1.6-2.6 0-4.6z M7.5 8h5v10h-5z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
    "book": '<path d="M3 4h5a2 2 0 012 2v11a2 2 0 00-2-2H3z M17 4h-5a2 2 0 00-2 2v11a2 2 0 012-2h5z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
    "menu": '<path d="M3 6h14M3 10h14M3 14h14" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    "back": '<path d="M8 4l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    "heart": '<path d="M10 16.5s-6-3.7-6-8A3.3 3.3 0 0110 6.6a3.3 3.3 0 016 1.9c0 4.3-6 8-6 8z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>',
    "filter": '<path d="M4 6h12M6.5 10h7M9 14h2" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>',
    "pin": '<path d="M10 17s5-4.6 5-8.5a5 5 0 00-10 0C5 12.4 10 17 10 17z" fill="none" stroke="currentColor" stroke-width="1.7"/><circle cx="10" cy="8.5" r="1.8" fill="currentColor"/>',
    "star": '<path d="M10 3l2.1 4.4 4.8.6-3.5 3.3.9 4.7L10 13.8 5.7 16l.9-4.7L3.1 8l4.8-.6z" fill="currentColor"/>',
    "arrow": '<path d="M15 10H5m4-4l-4 4 4 4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    "search": '<circle cx="8.5" cy="8.5" r="5.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M13 13l4 4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
}
def icon(n, s=20):
    return '<svg width="%d" height="%d" viewBox="0 0 20 20" aria-hidden="true">%s</svg>' % (s, s, ICON[n])

GEO = json.load(open(os.path.join(ROOT, "data/map.json"), encoding="utf-8"))
REGION_FILL = {"north": "#A9C4A6", "central": "#EDC683", "gulf": "#93C7C3", "andaman": "#E0A08A"}
# תוויות יעד: (צד, הזזה אנכית)
LABEL = {"pai": ("r", -2), "chiang-mai": ("r", 6), "bangkok": ("l", 4), "pattaya": ("r", 5),
         "koh-phangan": ("r", -4), "koh-samui": ("r", 10), "krabi": ("r", 4), "phuket": ("l", 4)}

MAP_PTS = {"pai": (21.32, 16.81), "chiang-mai": (26.56, 20.35), "bangkok": (41.63, 50.0), "pattaya": (45.3, 54.87),
           "koh-phangan": (36.55, 73.31), "koh-samui": (36.99, 75.15), "krabi": (25.66, 83.45), "phuket": (19.88, 83.61)}

def map_block():
    """מפה מאוירת (תמונה) עם נקודות לחיצות. השמות צרובים בתמונה, ולכן כל נקודה נושאת גם טקסט לקורא מסך ולגוגל."""
    pins = "".join('<a class="mpin mp-%s" href="%s/d/%s/" style="left:%.2f%%;top:%.2f%%"><span class="vh">%s - אוכל כשר, %s ושבת</span></a>'
                   % (d["slug"], BASE, d["slug"], MAP_PTS[d["slug"]][0], MAP_PTS[d["slug"]][1], e(d["name"]), "חב״ד" if any("חב״ד" in c["name"] for c in by_dest("chabad", d["slug"])) else "בית כנסת") for d in DESTS)
    return ('<div class="mapbox mapimg"><picture><source srcset="%s/assets/thailand-map.webp" type="image/webp">'
            '<img src="%s/assets/thailand-map.jpg" width="989" height="1591" loading="lazy" alt="מפה מאוירת של תאילנד עם שמונת היעדים: פאי, צ\'יאנג מאי, בנגקוק, פטאיה, קופנגן, קוסמוי, קראבי ופוקט"></picture>%s</div>') % (BASE, BASE, pins)

# ---------- layout ----------
NAV = [("", "בית"), ("#destinations", "יעדים"), ("kashrut/", "רמות כשרות"), ("info/", "מידע למטייל"), ("my-guide/", "המדריך שלי"), ("join/", "הוספת מקום")]

def YT(he):
    """כותרת עם שנה: מוסיף את השנה אחרי 'בתאילנד' ורושם תרגום מהמילון הקיים."""
    new = he.replace("בתאילנד", "בתאילנד %d" % YEAR, 1)
    k = he + " | KohSher"
    en = _TBL["en"].get(k, k).replace("Thailand", "Thailand %d" % YEAR, 1)
    fr = _TBL["fr"].get(k, k).replace("Thaïlande", "Thaïlande %d" % YEAR, 1)
    L3(new + " | KohSher", en, fr)
    return new
CHAT = CFG.get("chat", {})
NO_CHAT = {"privacy/", "terms/", "accessibility/", "site-info/", "404.html"}
def chat_button(path):
    """כפתור הצ'אט. הקוד והעיצוב של החלון נטענים רק בלחיצה, כדי לא להאט את הדף."""
    if not CHAT.get("on") or path in NO_CHAT: return ""
    REG("<0><1></1></0><4>שאלה על הטיול</4>", "<0><1></1></0><4>Ask about your trip</4>", "<0><1></1></0><4>Une question ?</4>")
    return ('<button type="button" class="kc-btn no-print" aria-expanded="false" aria-haspopup="dialog"><svg width="28" height="28" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h16v11H10l-5 4v-4H4zM8 10.5h.01M12 10.5h.01M16 10.5h.01" fill="none" stroke="currentColor" stroke-linecap="round" stroke-width="2" stroke-linejoin="round"/></svg>'
            + '<span>' + "שאלה על הטיול" + '</span></button>'
            + '<script>window.KCHAT=%s;(function(b){if(!b)return;var L=document.documentElement.lang,S=function(k){try{return sessionStorage.getItem(k)}catch(e){return null}},n=0;function go(){if(n++)return;b.removeEventListener("click",go);var l=document.createElement("link");l.rel="stylesheet";l.href="%s/assets/chat.css?v=%s";l.onload=l.onerror=function(){var s=document.createElement("script");s.src="%s/assets/chat.js?v=%s";document.body.appendChild(s)};document.head.appendChild(l)}b.addEventListener("click",go);if(Date.now()<Date.parse("%s")){var w=document.createElement("i");w.className="kc-new";w.textContent={he:"חדש באתר",en:"New",fr:"Nouveau"}[L]||"New";b.appendChild(w)}if(!S("kc"))[3500,20000,45000].forEach(function(t){setTimeout(function(){if(b.getAttribute("aria-expanded")=="true"||S("kc"))return;b.classList.add("kc-sh");setTimeout(function(){b.classList.remove("kc-sh")},1100)},t)});addEventListener("scroll",function(){b.classList.toggle("kc-min",scrollY>250&&!b.dataset.on)},{passive:true});if(S("kc")&&S("kc_open")){if(matchMedia("(min-width:641px)").matches){KCHAT.auto=true;go()}else{b.dataset.on=1;b.querySelector("span").textContent={he:"להמשך השיחה",en:"Continue chat",fr:"Reprendre"}[L]||"Continue chat"}}})(document.querySelector(".kc-btn"));</script>\n'
            % (json.dumps({"api": CHAT.get("api", ""), "key": CHAT.get("key", "")}), BASE, ASSET_V, BASE, ASSET_V, CHAT.get("new_until", "2027-01-27")))
ARTICLE_PATHS = {"kashrut/", "info/", "shabbat/", "etiquette/", "no-cert/", "chanukah/", "pesach/", "rosh-hashana/", "packing-list/"}
def page(path, title, desc, body, active="home", jsonld=None, extra_head="", scripts="", og_img=None):
    canon = URL + "/" + path
    full_title = "KohSher | " + CFG["tagline"] if title == CFG["site_name"] else "%s | KohSher" % title
    ld = ""
    jsonld = list(jsonld or [])
    if path not in ("", "404.html") and not any(isinstance(o, dict) and o.get("@type") == "BreadcrumbList" for o in jsonld):
        jsonld.append(breadcrumb([("בית", ""), (title, path)]))
    if (path in ARTICLE_PATHS or path.startswith("d/") or path.startswith("chabad/")) and not any(isinstance(o, dict) and o.get("@type") in ("Article", "BlogPosting") for o in jsonld):
        jsonld.append({"@context": "https://schema.org", "@type": "Article", "headline": title, "description": desc, "inLanguage": "he",
                       "dateModified": UPD, "datePublished": CFG.get("launched", "2026-11-01"), "mainEntityOfPage": URL + "/" + path,
                       "image": og_img or URL + "/assets/og.jpg", "author": {"@type": "Organization", "name": "KohSher", "url": URL + "/"},
                       "publisher": {"@type": "Organization", "name": "KohSher", "logo": {"@type": "ImageObject", "url": URL + "/assets/logo-full.png"}}})
    for obj in jsonld:
        ld += '<script type="application/ld+json">%s</script>\n' % json.dumps(obj, ensure_ascii=False)
    nav = "".join('<a href="%s/%s">%s</a>' % (BASE, h if not h.startswith("#") else h if path == "" else h and ("" + h), t) for h, t in NAV)
    # קישור "יעדים" מעמודים פנימיים מוביל לעמוד הבית
    nav = nav.replace('href="%s/#destinations"' % BASE, 'href="%s/#destinations"' % BASE)
    bn = [("home", "", "בית", "home"), ("map", "#map", "מפה", "map"), ("shabbat", "shabbat/", "שבת", "candle"), ("guide", "my-guide/", "המדריך שלי", "book")]
    bnav = "".join('<a href="%s/%s"%s>%s<span>%s</span></a>' % (BASE, h, ' class="on" aria-current="page"' if active == k else "", icon(ic), t) for k, h, t, ic in bn)
    img = og_img or HERO["u"]
    ROBOTS = "" if "noindex" in extra_head else ('<meta name="robots" content="noindex">' if path == "404.html" else '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">')
    has_en = not (path.startswith("blog/") and path != "blog/" and path not in TR_POSTS) and path not in HE_ONLY
    EN_ALT = "".join('<link rel="alternate" hreflang="%s" href="%s">' % (l, e(URL + "/" + l + "/" + path)) for l in LANGS) if has_en else ""
    EN_SW = "".join('<a class="langsw" href="%s/%s/%s" hreflang="%s" lang="%s">%s</a>' % (BASE, l, path, l, l, LANGS[l]["label"]) for l in LANGS) if has_en else ""
    return f"""<!doctype html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="msvalidate.01" content="AEF3B3418CF99A9C8C7B3C2B02ECC482">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(canon)}">
<meta name="theme-color" content="#F5F7F6">
<meta property="og:type" content="website">
<meta property="og:locale" content="he_IL"><meta property="og:locale:alternate" content="en_US"><meta property="og:locale:alternate" content="fr_FR">
<meta property="og:site_name" content="{e(CFG['site_name'])}">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(canon)}">
<meta property="og:image" content="{e(thumb(img, 1280) if og_img else URL + "/assets/og.jpg")}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{BASE}/assets/favicon-64.png" type="image/png" sizes="64x64">
<link rel="icon" href="{BASE}/assets/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="{BASE}/assets/apple-touch-icon.png">
<link rel="preconnect" href="https://upload.wikimedia.org">
<link rel="preload" href="{BASE}/assets/fonts/rubik-hebrew-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{BASE}/assets/fonts/fonts.css">
<link rel="stylesheet" href="{BASE}/assets/style.css?v={ASSET_V}">
<script defer src="{BASE}/assets/t.js?v={ASSET_V}"></script>
<link rel="alternate" type="text/plain" title="LLM summary" href="{BASE}/llms.txt">
{ROBOTS}
<link rel="alternate" hreflang="he" href="{e(canon)}">{EN_ALT}<link rel="alternate" hreflang="x-default" href="{e(canon)}">
{extra_head}{ld}</head>
<body>
<a class="skip" href="#main">דילוג לתוכן</a>
<div class="wrap">
<header class="top">
<a class="brand" href="{BASE}/" aria-label="KohSher - כל מה שכשר בתאילנד - דף הבית"><img src="{BASE}/assets/logo-mark.png" alt="KohSher" width="178" height="40"></a>
<nav class="topnav" aria-label="ראשי">{nav}</nav>
<div class="topend">{EN_SW}
<button class="iconbtn mbtn" aria-expanded="false" aria-controls="menu" aria-label="תפריט">{icon('menu')}</button></div>
</header>
<nav class="menu" id="menu" aria-label="תפריט נייד">{nav}<a href="{BASE}/about/">אודות</a></nav>
</div>
<main id="main">
{body}
</main>
<footer class="site"><div class="wrap fgrid">
<div class="fbrand"><a class="brand" href="{BASE}/"><img src="{BASE}/assets/logo-mark.png" alt="KohSher" width="178" height="40"></a><p class="tagl">{e(CFG['tagline'])}</p>
<p>מדריך עצמאי למטייל ששומר כשרות בתאילנד. לא גוף כשרות ולא בית חב״ד. לפני שאוכלים - מבקשים לראות תעודה בתוקף.</p><p class="upd">המידע עודכן ב-{UPD_HE}</p></div>
<div><h2>יעדים</h2>{''.join('<a href="%s/d/%s/">%s</a>' % (BASE, d['slug'], e(d['name'])) for d in DESTS)}</div>
<div><h2>מידע</h2><a href="{BASE}/kashrut/">רמות כשרות</a><a href="{BASE}/shabbat/">שבת וחגים</a><a href="{BASE}/hotels/">{L3("מלונות לשומרי שבת", "Shabbat-friendly hotels", "Hôtels pour Chabbat")}</a><a href="{BASE}/info/">ויזה ומידע למטייל</a><a href="{BASE}/etiquette/">כללי התנהגות</a><a href="{BASE}/my-guide/">המדריך שלי (PDF)</a><a href="{BASE}/blog/">בלוג</a></div>
<div><h2>אתרים נוספים שלנו</h2><a href="https://greekosher.com/">GreeKosher - כשר ביוון</a><a href="https://shabbatmap.com/">ShabbatMap - מלונות ליד בית חב״ד בעולם</a><a href="https://linotrip.com/">LinoTrip - מתכנן טיול לווייטנאם</a><a href="https://retreatime.co.il/">זמן לריטריט - ריטריטים בישראל ובחו״ל</a></div>
<div><h2>האתר</h2><a href="{BASE}/join/">הוספת מקום</a><a href="{BASE}/join/#report">דיווח על שינוי</a><a href="{BASE}/about/">אודות וגילוי נאות</a><a href="mailto:{CFG.get('contact_email','')}">צרו קשר</a><a href="https://www.facebook.com/profile.php?id=61597067770450" rel="me noopener">{L3("עקבו אחרינו בפייסבוק", "Follow us on Facebook", "Suivez-nous sur Facebook")}</a></div>
</div>
<div class="wrap legalbar"><a href="{BASE}/accessibility/">הצהרת נגישות</a><a href="{BASE}/privacy/">מדיניות פרטיות</a><a href="{BASE}/terms/">תנאי שימוש</a><a href="{BASE}/site-info/">{L3("פרטי מפעיל", "Legal notice", "Mentions légales")}</a><span>© 2026 KohSher</span></div></footer>
<nav class="bnav no-print" aria-label="ניווט תחתון">{bnav}</nav>
<script src="{BASE}/assets/data.js?v={ASSET_V}"></script>
<script src="{BASE}/assets/app.js?v={ASSET_V}"></script>
{scripts}{chat_button(path)}</body>
</html>"""

def page_mark(rel):
    """סימון עמוד לקישורי שותפים: d/koh-samui -> d_koh__samui"""
    rel = "" if rel == "." else rel.replace(os.sep, "/")
    return re.sub(r"[^A-Za-z0-9_]", "", rel.replace("-", "__").replace("/", "_"))[:60] or "home"
S22 = AFF.get("stay22_aid", "")
def stay22(content):
    if not S22: return content
    m = re.search(r'<html[^>]*lang="([a-z]+)', content)
    wrap = "https://www.stay22.com/allez/booking?aid=%s&campaign=kohsher&lang=%s&link={url}" % (S22, m.group(1) if m else "he")
    def s22(mm):
        u = html.unescape(mm.group(1))
        return 'href="%s" data-raw="%s" data-wrap="%s"' % (e(wrap.replace("{url}", quote_plus(u))), e(u), e(wrap))
    return re.sub(r'href="(https://www\.booking\.com/[^"]*)"(?! data-raw)', s22, content)

def write(path, content):
    fp = os.path.join(OUT, path, "index.html") if not path.endswith(".html") else os.path.join(OUT, path)
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    content = re.sub(r'<bdi dir="ltr">(\+?[\d][\d \-]{6,}\d)</bdi>', r'<bdi dir="ltr" class="nw">\1</bdi>', content)
    content = re.sub(r'<title>(.*?) \| KohSher</title>', lambda m: m.group(0) if len(html.unescape(m.group(0)[7:-8])) <= 65 else '<title>%s</title>' % m.group(1), content, count=1)
    open(fp, "w", encoding="utf-8").write(content)

def credit(img):
    return '<a class="credit" href="%s" %s>צילום: %s · %s</a>' % (e(img["src"]), EXT, e(img["by"]), e(img["lic"]))

def by_dest(kind, slug):
    return [x for x in P[kind] if x["dest"] == slug]

def food_tags(f):
    t = [f["level"]]
    k = f["kind"]
    if "בשרי" in k: t.append("meat")
    if "חלבי" in k or "מאפייה" in k or "קינוחים" in k or "קפה" in k: t.append("dairy")
    return " ".join(t)

def lvl_badge(level):
    n, c = LV[level]
    return '<span class="lvl %s">%s</span>' % (c, n)

def food_item(f, show_dest=False):
    dname = next(d["name"] for d in DESTS if d["slug"] == f["dest"])
    links = '<a href="%s" %s>ניווט</a>' % (gmaps(f["name"] + " " + f["addr"] + " Thailand"), EXT)
    if f.get("phone"):
        links += '<a dir="ltr" href="%s">%s</a>' % (tel(f["phone"]), e(f["phone"]))
        w = wa_link(f["phone"])
        if w: links += '<a class="walink" href="%s" %s>%s וואטסאפ</a>' % (w, EXT, WA_ICON)
    hours = e(f.get("hours") or "").replace(" · ", "<br>")
    note = '<span class="fnote">%s</span>' % e(f["note"]) if f.get("note") else ""
    _src = {"mehadrin": "השגחת ועד הכשרות של חב״ד, לפי מקורות ציבוריים", "igud": "השגחת איגוד הרבנים, לפי מקורות ציבוריים", "verify": "מקורות סותרים, לא אומת"}.get(f["level"], "מקורות ציבוריים")
    src_row = '<div><dt>מקור</dt><dd>%s<br><small>נבדק לאחרונה: <time>%s</time></small></dd></div>' % (e(_src), CFG.get("updated", ""))
    return f"""<article class="fitem" data-tags="{food_tags(f)}">
<div class="row"><h3>{e(f['name'])}</h3>{lvl_badge(f['level'])}</div>
<div class="fkind">{e(f['kind'])}{note}</div>
<dl class="fdl"><div><dt>כתובת</dt><dd>{e(f['addr']) if re.search('[\u0590-\u05FF]', f['addr']) else '<bdi dir="ltr">' + e(f['addr']) + '</bdi>'}</dd></div>{('<div><dt>שעות</dt><dd>' + hours + '</dd></div>') if hours else ''}<div><dt>השגחה</dt><dd>{e(f.get('sup') or '-')}</dd></div>{src_row}</dl>
<div class="links">{links}</div>
</article>"""

def chabad_block(c, dest):
    svc = "".join("<span>%s</span>" % e(s) for s in c["services"])
    links = '<a href="%s" %s>ניווט</a>' % (gmaps(c["name"] + " " + c["addr"] + " " + dest["en"]), EXT)
    btns = ""
    if c.get("phone"):
        links += '<a dir="ltr" href="%s">%s</a>' % (tel(c["phone"]), e(c["phone"]))
        w = wa(c["phone"])
        if w: links += '<a class="walink" href="%s" %s>%s וואטסאפ</a>' % (wa_link(c["phone"]), EXT, WA_ICON)
        if w:
            btns = '<a class="btn pri wabtn" href="%s" %s>%s הרשמה לסעודת שבת בוואטסאפ</a>' % (wa_link(c["phone"], WA_HELLO + ". אשמח להירשם לסעודת שבת. מספר סועדים: "), EXT, WA_ICON)
        else:
            btns = '<a class="btn pri" href="%s">התקשרו להרשמה לשבת</a>' % tel(c["phone"])
    note = '<p class="note" style="margin-top:12px">%s</p>' % e(c["note"]) if c.get("note") else ""
    return f"""<div class="panel" style="margin-top:12px">
<div class="eyebrow" style="color:var(--stamp)">העוגן היהודי</div>
<h2 style="font-size:24px;margin-top:4px">{('<a href="%s/chabad/%s/">%s</a>' % (BASE, c["slug"], e(c["name"]))) if c.get("slug") else e(c["name"])}</h2>
<p class="muted" style="margin:4px 0 0">{e(c.get('rabbi') or '')}{' · ' if c.get('rabbi') else ''}{e(c['addr'])}</p>
<div class="svc">{svc}</div>
<div class="item" style="border:0;padding:8px 0 0"><div class="links">{links}</div></div>
{note}
<div style="margin-top:14px">{btns}</div>
</div>"""

DATEBAR = ('<div class="datebar card" data-dates><div class="dhead">מתי אתם מגיעים?</div>'
           '<div class="dgrid"><label>הגעה<input type="date" name="ci"></label><label>עזיבה<input type="date" name="co"></label>'
           '<label>מבוגרים<select name="ad">' + "".join('<option%s>%d</option>' % (" selected" if i == 2 else "", i) for i in range(1, 7)) + '</select></label></div>'
           '<p class="dmsg"></p></div>')

def nearest(h):
    """בית הכנסת/חב״ד הקרוב למלון: (מרחק הליכה משוער במטרים, שם)."""
    best = None
    for c in P["chabad"]:
        if c["dest"] != h["dest"] or h.get("lat") is None: continue
        m = dist_m(h["lat"], h["lon"], c["lat"], c["lon"]) * 1.3  # תוספת לרחובות
        if best is None or m < best[0]: best = (m, c["name"])
    return best

def walk_label(h):
    n = nearest(h)
    if not n: return "מרחק לבדיקה"
    m = n[0]
    if m < 25: return "באותו בניין"
    if m < 120: return "דקה הליכה"
    if m > 2500: return "%.1f ק״מ - צריך רכב" % (m / 1000)
    return "%d דק' הליכה" % max(1, round(m / 80))

def walk_from(h):
    n = nearest(h)
    if not n: return ""
    src = n[1].replace("בית הכנסת ", "").split(" (")[0]
    return "מ%s · כ-%s מ'" % (src if src.startswith("בית") else "בית הכנסת " + src, int(round(n[0] / 10.0) * 10)) if n[0] >= 25 else src

TIER_IC = {"תקציבי": "budget", "ביניים": "mid", "יוקרה": "luxury"}
def _best_hotels():
    out = {}
    for h in P["hotels"]:
        n = nearest(h)
        if n and (h["dest"] not in out or n[0] < out[h["dest"]][0]): out[h["dest"]] = (n[0], h["name"])
    return {k: v[1] for k, v in out.items() if v[0] < 1500}
BEST_HOTEL = _best_hotels()
def hotel_card(h, dest):
    fit = '<div class="meta" style="margin-top:6px;font-weight:700;color:var(--mehadrin)">%s</div>' % e(h["fit"]) if h.get("fit") else ""
    btns = ""
    nm = e(h["name"])
    if h.get("booking_slug"): btns += '<a class="btn pri block" href="%s" %s aria-label="מחירים וזמינות ב-Booking: %s">מחירים וזמינות ב-<bdi>Booking</bdi></a>' % (booking_hotel(h["booking_slug"]), SP, nm)
    ar = AREAS.get(h.get("area") or "")
    if h.get("photo"):
        ph = '<div class="hph"><img src="%s" alt="%s" loading="lazy"></div>' % (e(h["photo"]), e(h["name"]))
    elif ar:
        ph = ('<div class="hph"><img src="%s" alt="%s" loading="lazy"><span class="area">הסביבה: %s</span>'
              '<a class="credit" href="%s" %s>%s · %s</a></div>') % (e(ar["u"]), e("הסביבה של המלון - " + ar["name"]), e(ar["name"]), e(ar["src"]), EXT, e(ar["by"]), e(ar["lic"]))
    else:
        ph = ""
    best_badge = '<div style="margin-bottom:6px"><span class="walk" style="background:var(--mehadrin,#1b7f4b);color:#fff">הכי קרוב לחב״ד</span></div>' if BEST_HOTEL.get(h["dest"]) == h["name"] else ""
    return f"""<article class="hcard">{ph}
{best_badge}<div><span class="walk">{e(walk_label(h))}</span> <span class="tier"><img src="{BASE}/assets/tier-{TIER_IC.get(h['tier'], 'mid')}.svg" alt="" width="16" height="16"><span>{e(h['tier'])}</span></span></div>
<h3>{e(h['name'])}</h3><div class="meta muted" style="font-size:12.5px;margin-top:2px">{e(walk_from(h))}</div>{fit}
<p><b>בקצרה:</b> {e(h['info'])}</p>
{('<p class="small muted" style="margin:0 0 8px">' + e(h['flag']) + '</p>') if h.get('flag') else ''}{btns}
</article>"""

# ---------- קונספט מלונות: סרגל הליכה, אייקונים, סינון, ומלונות נוספים לפי תאריכים ----------
HC_ICONS = {
 'shabbat': '<path d="M8 21h8M9 21v-9h6v9M10 12V9.5M14 12V9.5"/><path d="M10 7.5c0-1 .9-1.6 0-3-.9 1.4 0 2 0 3zM14 7.5c0-1 .9-1.6 0-3-.9 1.4 0 2 0 3z"/>',
 'key': '<circle cx="8" cy="15" r="4"/><path d="M11 12l8-8M16 7l2 2M14 9l2 2"/>',
 'kosher': '<path d="M5 3v8a2 2 0 0 0 2 2v8M5 7h4M9 3v8a2 2 0 0 1-2 2M17 21V3c-2 1.5-3 4-3 7h3"/>',
 'beach': '<path d="M3 18c1.5 0 1.5-1 3-1s1.5 1 3 1 1.5-1 3-1 1.5 1 3 1 1.5-1 3-1 1.5 1 3 1"/><path d="M12 14V7M7 9a5 5 0 0 1 10 0z"/>',
 'pool': '<path d="M7 18V5a2 2 0 0 1 4 0M13 18V5a2 2 0 0 1 4 0M7 9h6M7 13h6"/><path d="M3 20c1.5 0 1.5-1 3-1s1.5 1 3 1 1.5-1 3-1 1.5 1 3 1 1.5-1 3-1 1.5 1 3 1"/>',
 'family': '<circle cx="8" cy="6" r="2.2"/><circle cx="16" cy="8" r="1.8"/><path d="M4.5 20v-5.5a3.5 3.5 0 0 1 7 0V20M13.5 20v-4a2.5 2.5 0 0 1 5 0v4"/>',
 'adults': '<circle cx="12" cy="12" r="9"/><path d="M8 9.5l1.5-1V16M13.5 12a1.6 1.6 0 1 1 0-3.4 1.6 1.6 0 0 1 0 3.4zm0 0a1.9 1.9 0 1 1 0 3.8 1.9 1.9 0 0 1 0-3.8z"/>',
 'spa': '<path d="M12 20c-4 0-7-3-7-7 3 0 5.5 1.3 7 4 1.5-2.7 4-4 7-4 0 4-3 7-7 7zM12 17c-1.6-2-1.6-6 0-9 1.6 3 1.6 7 0 9z"/>',
 'walk': '<circle cx="13" cy="4.5" r="1.8"/><path d="M11 21l2-6-2.5-2.5 1-4.5 3 3 2.5 1M10.5 8.5 7 10v3M13 15l2 6"/>',
 'star': '<path d="M12 3l2.5 5.5L20 9l-4 4 1 6-5-3-5 3 1-6-4-4 5.5-.5z"/>',
}
def hc_ic(k, lbl=""):
    a = ' role="img" aria-label="%s"' % e(lbl) if lbl else ' aria-hidden="true"'
    return '<svg class="ico" viewBox="0 0 24 24"%s>%s</svg>' % (a, HC_ICONS[k])
HC_FEAT = [('shabbat', L3("מתאים לשומרי שבת", "Suits Shabbat observers", "Adapté aux pratiquants du Chabbat")),
           ('key', L3("מפתח רגיל (מבקשים מהמלון מראש)", "Regular key (ask the hotel in advance)", "Clé ordinaire (à demander à l'avance)")),
           ('kosher', L3("אפשרות לאוכל כשר במלון", "Kosher food option at the hotel", "Option casher à l'hôtel")),
           ('beach', L3("על החוף", "On the beach", "Sur la plage")),
           ('pool', L3("בריכה", "Pool", "Piscine")),
           ('family', L3("מתאים למשפחות", "Family-friendly", "Adapté aux familles")),
           ('adults', L3("למבוגרים בלבד", "Adults only", "Réservé aux adultes")),
           ('spa', L3("ספא", "Spa", "Spa"))]
HC_TIER = {"תקציבי": 1, "ביניים": 2, "יוקרה": 3}
def hc_feats(h):
    t = h["info"] + " " + h.get("flag", ""); f = set()
    key, hlp = SHB.get(h.get("booking_slug"), (None, None))  # מקור אחד לכל האתר: src/hotel_pages.py
    if h["fit"] == "שומרי שבת" or key in ("official", "hotel") or hlp == "hotel": f.add("shabbat")
    if key in ("official", "hotel", "reported"): f.add("key")
    if "כשר" in t or h["fit"] in ("ארוחת בוקר כשרה", "ידידותי לכשרות"): f.add("kosher")
    if "חוף" in t: f.add("beach")
    if "בריכ" in t: f.add("pool")
    if ("משפחות" in t and "לא מתאים למשפחות" not in t) or "מועדון ילדים" in t or "ילדים" in t and "לא מתאים" not in t: f.add("family")
    if "למבוגרים" in t or "מגיל 12" in t or "מגיל 18" in t: f.add("adults")
    if "ספא" in t: f.add("spa")
    if "adults" in f: f.discard("family")
    return f
def hc_dist(h, anchor=None):
    """מרחק הליכה משוער במטרים (כולל תוספת לרחובות)."""
    if anchor: return dist_m(h["lat"], h["lon"], anchor["lat"], anchor["lon"]) * 1.3
    n = nearest(h); return n[0] if n else None
def hc_walk(m):
    if m is None: return (L3("לבדיקה", "To check", "À vérifier"), "")
    if m < 25: return (L3("באותו בניין", "Same building", "Même bâtiment"), "")
    if m > 2500: return (L3("ברכב", "By car", "En voiture"), "%.1f ק״מ" % (m / 1000))
    return ("%d דק'" % max(1, round(m / 80)), "%d מ'" % (int(round(m / 10.0) * 10)))
L3("5 דק'", "5 min", "5 min"); L3("50 מ'", "50 m", "50 m"); L3("2.5 ק״מ", "2.5 km", "2,5 km")
L3("200 מ' · 3 דק'", "200 m · 3 min", "200 m · 3 min")
def ruler_levels(ps, gap=4.2):
    """לכל נקודה על הסרגל: גובה (0-2) כך שמספרים קרובים לא יעלו זה על זה."""
    out, placed = [], []
    for x in ps:
        for lv in range(3):
            if all(abs(x - px) >= gap for px, pl in placed if pl == lv): break
        out.append(lv); placed.append((x, lv))
    return out

def hotel_concept(hs, d, anchors, uid, ruler=True, tools=True):
    """hs: מלונות. anchors: בתי חב״ד (הראשון הוא נקודת הסרגל). מחזיר HTML."""
    if not hs: return ""
    A = anchors[0] if anchors else None
    one = len(anchors) <= 1
    rows = []
    for h in hs:
        m = hc_dist(h, A if one else None)
        rows.append((m if m is not None else 9e9, h))
    rows.sort(key=lambda r: r[0])
    rec = {}
    if rows and rows[0][0] < 1500: rec[rows[0][1]["name"]] = L3("הכי קרוב לבית חב״ד", "Closest to Chabad", "Le plus proche du Beth Habad")
    for lab, cond in [(L3("הכי קרוב למשפחות", "Closest for families", "Le plus proche pour les familles"), lambda h: "family" in hc_feats(h)),
                      (L3("הכי קרוב ביוקרה", "Closest luxury option", "Le plus proche en luxe"), lambda h: h["tier"] == "יוקרה"),
                      (L3("הכי קרוב עם בריכה", "Closest with a pool", "Le plus proche avec piscine"), lambda h: "pool" in hc_feats(h))]:
        for m, h in rows:
            if m > 1500: break
            if cond(h):
                if h["name"] not in rec: rec[h["name"]] = lab
                break
    near = [(m, h) for m, h in rows if m <= 1500]
    rl = ""
    if ruler and A and one and len(near) >= 2:
        mx = max(900, max(m for m, h in near) * 1.08)
        px = [max(4.5, m / mx * 100) for m, h in near]; lv = ruler_levels(px)
        dots = "".join('<span class="wr-dot l%d" data-to="%s-%d" style="inset-inline-start:%.1f%%" title="%s"><span>%d</span></span>' % (lv[k], uid, k + 1, px[k], e(h["name"]), k + 1) for k, (m, h) in enumerate(near))
        ticks = "".join('<div class="wr-tick" style="inset-inline-start:%.1f%%">%d מ\' · %d דק\'</div>' % (t / mx * 100, t, round(t / 80)) for t in (200, 400, 600, 800, 1000, 1200) if t < mx)
        rl = ('<div class="wruler"><div class="wr-head icm icm-walk"><div class="wr-t">%s</div><div class="wr-s">%s</div></div><div class="wr-track" aria-hidden="true"><span class="wr-ch" aria-hidden="true">✡</span><span class="wr-line"></span>%s%s</div></div>'
              % (e(L3("סרגל הליכה מבית חב״ד", "Walking scale from Chabad", "Échelle de marche depuis le Beth Habad")),
                 e(L3("כל מספר הוא מלון ברשימה שלמטה.", "Each number is a hotel on the list below.", "Chaque numéro correspond à un hôtel de la liste ci-dessous.")), ticks, dots))
    bar = ""
    if tools and len(rows) >= 4:
        have = set().union(*[hc_feats(h) for m, h in rows]); tiers = {HC_TIER.get(h["tier"], 2) for m, h in rows}
        chips = [("all", L3("הכל", "All", "Tous"))] + [(k, l) for k, l in [("shabbat", L3("שומרי שבת", "Shabbat", "Chabbat")), ("key", L3("מפתח רגיל", "Regular key", "Clé ordinaire")), ("family", L3("משפחות", "Families", "Familles")), ("beach", L3("על החוף", "On the beach", "Sur la plage")), ("pool", L3("בריכה", "Pool", "Piscine"))] if k in have]
        chips += [(k, l) for k, l, t in [("t1", L3("תקציבי", "Budget", "Économique"), 1), ("t3", L3("יוקרה", "Luxury", "Luxe"), 3)] if t in tiers]
        filt = '<div class="hfilt" role="group" aria-label="%s">' % e(L3("סינון מלונות", "Filter hotels", "Filtrer les hôtels")) + "".join(
            '<button type="button" data-hf="%s" aria-pressed="%s" class="%s%s">%s</button>' % (k, "true" if k == "all" else "false", "on " if k == "all" else "", ("icm icm-" + k) if k in HC_ICONS else "", e(l)) for k, l in chips) + "</div>"
        leg = '<details class="hleg"><summary>%s</summary><ul>' % e(L3("מה אומר כל אייקון?", "What does each icon mean?", "Que signifie chaque icône ?")) + "".join(
            '<li class="icm icm-%s">%s</li>' % (k, e(l)) for k, l in HC_FEAT) + '<li class="hleg-t">%s</li></ul></details>' % e(L3("₪ תקציבי · ₪₪ ביניים · ₪₪₪ יוקרה", "₪ budget · ₪₪ mid-range · ₪₪₪ luxury", "₪ économique · ₪₪ intermédiaire · ₪₪₪ luxe"))
        bar = '<div class="hbar">%s%s</div>' % (filt, leg)
    lis = ""
    for k, (m, h) in enumerate(rows):
        f = hc_feats(h); t = HC_TIER.get(h["tier"], 2)
        a, b = hc_walk(None if m >= 9e9 else m)
        hid = "%s-%d" % (uid, k + 1)
        btn = ('<a class="hc-btn" href="%s" %s aria-describedby="%s-n">%s</a>' % (booking_hotel(h["booking_slug"]), SP, hid, e(L3("מחירים", "Prices", "Prix")))) if h.get("booking_slug") else ""
        tier = '<span class="tierx" role="img" aria-label="%s"><b>%s</b>%s</span>' % (e(h["tier"]), "₪" * t, "₪" * (3 - t))
        fe = "".join(hc_ic(kk, l) for kk, l in HC_FEAT if kk in f)
        r = rec.get(h["name"])
        frm = ('<div class="hc-from">%s</div>' % e(walk_from(h))) if not one and "·" in walk_from(h) else ""
        flag = ('<p class="hc-flag">%s</p>' % e(h["flag"])) if h.get("flag") else ""
        cf = HCONF.get(h.get("booking_slug")); hp = hurl(h) if h.get("booking_slug") else None
        conf = ('<p class="hc-ok icm icm-shabbat">%s</p>' % e(L3(*cf["card"]))) if cf else ""
        if hp: conf += '<a class="hc-more" href="%s/%s" aria-label="%s">%s</a>' % (BASE, hp, e(L3("שבת במלון: %s" % h["name"], "Shabbat at the hotel: %s" % h["name"], "Chabbat à l'hôtel : %s" % h["name"])), e(L3("שבת במלון: כל הפרטים", "Shabbat at the hotel: details", "Chabbat à l'hôtel : détails")))
        cls = " ".join(["hc"] + ["f-" + x for x in sorted(f)] + ["t%d" % t])
        lis += ('<li class="%s" id="%s">%s<div class="hc-n" aria-hidden="true">%d</div><div class="hc-d"><div class="hc-w">%s</div><div class="hc-mm">%s</div></div>'
                '<div class="hc-m"><div class="hc-t"><h3 id="%s-n">%s</h3>%s</div>%s<div class="hc-f">%s</div><p>%s</p>%s</div><div class="hc-c">%s</div></li>') % (
            cls, hid, ('<div class="hc-rec icm icm-star">%s</div>' % e(r)) if r else "", k + 1, e(a), e(b), hid, e(h["name"]), tier, frm, fe, e(h["info"]), flag + conf, btn)
    empty = '<p class="hc-empty" hidden>%s</p>' % e(L3("אין מלון ברשימה שעונה על הסינון. נסו סינון אחר, או מלונות נוספים למטה.", "No hotel on the list matches this filter. Try another filter, or more hotels below.", "Aucun hôtel de la liste ne correspond à ce filtre. Essayez un autre filtre, ou d'autres hôtels plus bas."))
    return '<div class="hconcept">%s%s<ol class="hcl">%s</ol>%s</div>' % (rl, bar, lis, empty)

def hotel_more(anchors, d):
    """קופסת 'מלונות נוספים': בוחרים תאריכים ורק אז נטענת רשימת Stay22."""
    if not anchors: return DATEBAR
    a0 = anchors[0]
    sel = ""
    if len(anchors) > 1:
        sel = '<label>%s<select name="near">%s</select></label>' % (e(L3("ליד", "Near", "Près de")), "".join(
            '<option value="%.6f,%.6f">%s</option>' % (c["lat"], c["lon"], e(L3(c["name"].split(" (")[0], TRL(c["name"], "en").split(" (")[0], TRL(c["name"], "fr").split(" (")[0]))) for c in anchors))
    nm = a0["name"].split(" (")[0]
    title = L3("מלונות נוספים עד קילומטר מבית חב״ד", "More hotels within 1 km of Chabad", "Plus d'hôtels à moins d'1 km du Beth Habad")
    return f"""<div class="hmore card" data-dates data-hmore data-lat="{a0['lat']:.6f}" data-lng="{a0['lon']:.6f}"><h3>{e(title)}</h3>
<p class="hm-sub">{e(L3("בוחרים תאריכים ורואים מלונות פנויים, עם תמונות ומחירים לתאריכים שלכם.", "Pick your dates to see available hotels, with photos and prices for your stay.", "Choisissez vos dates pour voir les hôtels disponibles, avec photos et prix pour votre séjour."))}</p>
<div class="dgrid"><label>הגעה<input type="date" name="ci"></label><label>עזיבה<input type="date" name="co"></label><label>מבוגרים<select name="ad">{"".join('<option%s>%d</option>' % (" selected" if i == 2 else "", i) for i in range(1, 7))}</select></label>{sel}</div>
<p class="dmsg" aria-live="polite" data-msg="{e(L3("בחרו תאריך הגעה ותאריך עזיבה, ואז לחצו שוב.", "Choose a check-in and check-out date, then tap again.", "Choisissez une date d'arrivée et de départ, puis touchez à nouveau."))}"></p>
<button type="button" class="btn pri hm-go" data-s22go data-title="{e(L3("מלונות פנויים ליד בית חב״ד (Stay22)", "Available hotels near Chabad (Stay22)", "Hôtels disponibles près du Beth Habad (Stay22)"))}" data-again="{e(L3("עדכון התוצאות לתאריכים", "Update results for these dates", "Mettre à jour pour ces dates"))}">{e(L3("הצגת מלונות פנויים", "Show available hotels", "Voir les hôtels disponibles"))}</button>
<div class="hm-res" hidden><div class="s22tabs" role="group" aria-label="{e(L3("תצוגת המלונות", "Hotel view", "Affichage des hôtels"))}"><button type="button" class="on" aria-pressed="true" data-v="listview">{e(L3("תמונות", "Photos", "Photos"))}</button><button type="button" aria-pressed="false" data-v="map">{e(L3("מפה", "Map", "Carte"))}</button></div>
<div class="s22box"></div><p class="s22n">{e(L3("קישורי שותפים דרך Stay22 · ההזמנה לא עולה לכם יותר", "Affiliate links via Stay22 · booking costs you nothing extra", "Liens affiliés via Stay22 · la réservation ne vous coûte rien de plus"))}</p></div>
<a class="hm-alt" href="{booking_near(a0['lat'], a0['lon'])}" {SP}>{e(L3("או לחפש ישר ב-Booking", "Or search directly on Booking", "Ou chercher directement sur Booking"))}</a></div>"""

def shabbat_card(d):
    return f"""<div class="accent" data-shabbat="{d['lat']},{d['lon']}" id="shabbat">
<div class="eyebrow">השבת הקרובה ב{e(d['name'])}</div>
<h3 style="font-size:24px;margin-top:6px" class="sh-par">טוען זמנים...</h3>
<div class="facts sb">
<div><b class="sh-in">--:--</b><span>הדלקת נרות</span></div>
<div><b class="sh-out">--:--</b><span>צאת השבת</span></div>
<div><b>GMT+7</b><span>שעון תאילנד</span></div>
</div>
<p style="margin-top:14px">{e(d['shabbat'])}</p>
<p class="small">זמנים מ-Hebcal לפי מיקום היעד. תאילנד קרובה לקו המשווה, ולכן השבת נכנסת ויוצאת בשעה כמעט קבועה כל השנה.</p>
</div>"""

GUIDES = json.load(open(os.path.join(ROOT, "data/guides.json"), encoding="utf-8"))

def faq_html(qs):
    return '<div class="faq">' + "".join('<details><summary>%s</summary><p>%s</p></details>' % (e(q), e(a)) for q, a in qs) + '</div>'

def faq_ld(qs):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qs]}

ATTR = json.load(open(os.path.join(ROOT, "data/attractions.json"), encoding="utf-8"))

def attractions(d):
    out = ""
    for x in [a for a in ATTR if a["dest"] == d["slug"]]:
        im = x.get("img") or {"u": thumb(d["img"]["u"], 500), "by": d["img"]["by"], "lic": d["img"]["lic"], "src": d["img"]["src"]}
        out += f"""<article class="acard"><div class="hph"><img src="{e(im['u'])}" alt="{e(x['name'])}" loading="lazy"><a class="credit" href="{e(im['src'])}" {EXT}>{e(im['by'])} · {e(im['lic'])}</a></div>
<h3>{e(x['name'])}</h3>
<div class="ameta"><span>משך: {e(x["time"])}</span><span>מתי: {e(x["when"])}</span></div>
<p>{e(x['blurb'])}</p>
<p class="atip"><b>טיפ:</b> {e(x['tip'])}</p>
{('<a class="btn pri block ic ic-tours" href="' + e(klook_activity(x['klook'])) + '" ' + SP + '>לסיור ולכרטיסים ב-<bdi>Klook</bdi></a>') if x.get('klook') else ('<a class="btn sec2 block" href="' + e(gmaps(x['q'] + ' Thailand')) + '" ' + EXT + '>ניווט במפה</a>')}
</article>"""
    note = ""
    if any(("מקדש" in a["name"] or "וואט" in a["name"]) for a in ATTR if a["dest"] == d["slug"]):
        note = '<p class="small muted">' + e(L3("חלק מהאטרקציות כאן הן מקדשים. לא כולם נכנסים אליהם, ושומרי מצוות רבים נמנעים מכך מסיבות הלכתיות. למי שמבקר: כתפיים וברכיים מכוסות.", "Some of these attractions are temples. Not everyone goes in, and many observant travelers avoid it for halachic reasons. If you visit: shoulders and knees covered.", "Certaines de ces activités sont des temples. Tout le monde n'y entre pas, et beaucoup de pratiquants s'en abstiennent pour des raisons de halakha. Si vous les visitez : épaules et genoux couverts.")) + '</p>'
    return note + '<div class="rail">' + out + '</div>'

POI_T = [("chabad", "✡", ("חב״ד ובתי כנסת", "Chabad and synagogues", "Beth Habad et synagogues")),
         ("food", "🍽", ("אוכל כשר", "Kosher food", "Restaurants casher")),
         ("shop", "🛒", ("קניות כשרות", "Kosher shopping", "Courses casher")),
         ("hotel", "🛏", ("מלונות", "Hotels", "Hôtels")),
         ("attr", "📸", ("אטרקציות", "Attractions", "Attractions"))]
def poi_map(d, ch, food, shops, hotels, center=None):
    """מפה אינטראקטיבית (Leaflet) עם כל נקודות העניין שיש להן קואורדינטות מאומתות. התוכן ב-HTML כדי שיתורגם."""
    nav_l = L3("ניווט", "Directions", "Itinéraire")
    pts = []
    def li(t, lat, lon, name, sub="", bk="", bkl=""):
        nav = "https://www.google.com/maps/search/?api=1&hl=iw&query=%.5f,%.5f" % (lat, lon)
        b = f'<a class="btn sec2" href="{e(nav)}" {EXT}>{nav_l}</a>'
        if bk: b = f'<a class="btn pri" href="{e(bk)}" {SP}>{bkl}</a> ' + b
        pts.append(f'<li data-t="{t}" data-ll="{lat:.5f},{lon:.5f}"><h4>{e(name)}</h4>' + (f'<p>{e(sub)}</p>' if sub else "") + f'<div>{b}</div></li>')
    for c in ch:
        if c.get("lat"): li("chabad", c["lat"], c["lon"], c["name"], c.get("addr", ""))
    for f in food:
        if f.get("lat"): li("food", f["lat"], f["lon"], f["name"], f.get("kind", ""))
    for s_ in shops:
        if s_.get("lat"): li("shop", s_["lat"], s_["lon"], s_["name"], s_.get("addr", ""))
    for h in hotels:
        if h.get("lat") and h.get("booking_slug"):
            li("hotel", h["lat"], h["lon"], h["name"], h.get("tier", ""), booking_hotel(h["booking_slug"]), L3("מחירים ב-Booking", "Prices on Booking", "Prix sur Booking"))
    for x in [a for a in ATTR if a["dest"] == d["slug"] and a.get("lat")]:
        li("attr", x["lat"], x["lon"], x["name"], x.get("time", ""), attr_url(x), L3("כרטיסים וסיורים", "Tickets and tours", "Billets et visites"))
    if len(pts) < 2: return ""
    have = {t for t, _, _ in POI_T if f'data-t="{t}"' in "".join(pts)}
    for t, ic, lb in POI_T: REG("<0>%s</0>%s" % (ic, lb[0]), "<0>%s</0>%s" % (ic, lb[1]), "<0>%s</0>%s" % (ic, lb[2]))
    for h_, en_, fr_ in (("חצי יום", "Half a day", "Une demi-journée"), ("יום", "A day", "Une journée"), ("יום חוף", "A beach day", "Une journée plage"), ("יום שלם", "A full day", "Une journée entière"),
                         ("ערב", "An evening", "Une soirée"), ("שעה", "An hour", "Une heure"), ("שעה-שעתיים", "1-2 hours", "1 à 2 heures"), ("שעתיים", "2 hours", "2 heures"), ("שעתיים-שלוש", "2-3 hours", "2 à 3 heures"), ("חצי יום-יום", "Half a day to a full day", "Une demi-journée à une journée")):
        L3(h_, en_, fr_)
    leg = "".join(f'<button type="button" class="pmk pm-{t}" data-t="{t}" aria-pressed="true"><i>{ic}</i>{L3(*lb)}</button>' for t, ic, lb in POI_T if t in have)
    c0 = center or (d["lat"], d["lon"])
    return (f'<div class="poimap" data-c="{c0[0]:.5f},{c0[1]:.5f}"><h3>' + L3("כל המקומות על המפה", "Everything on the map", "Tout sur la carte") + f'</h3><div class="pmleg" role="toolbar">{leg}</div>'
            f'<div class="pmbox" role="region" aria-label="{e(L3("מפה", "Map", "Carte"))}"></div><ul class="pmlist" hidden>' + "".join(pts) + '</ul>'
            '<p class="small muted">' + L3("לוחצים על נקודה לניווט או להזמנה. מגדילים בגלגלת או בשתי אצבעות, ומסתירים סוגים בלחיצה על המקרא.", "Tap a point for directions or booking. Zoom with the scroll wheel or two fingers, and tap the legend to hide a type.", "Touchez un point pour l'itinéraire ou la réservation. Zoomez avec la molette ou deux doigts, et touchez la légende pour masquer un type.") + '</p></div>')

FROM = {"bangkok": "Bangkok", "koh-samui": "Bangkok", "phuket": "Bangkok", "chiang-mai": "Bangkok",
        "koh-phangan": "Koh Samui", "pai": "Chiang Mai", "krabi": "Phuket", "pattaya": "Bangkok"}
FROM_HE = {"Bangkok": "בנגקוק", "Koh Samui": "קוסמוי", "Chiang Mai": "צ'יאנג מאי", "Phuket": "פוקט"}

NEAR = {"bangkok": ["pattaya", "chiang-mai", "phuket", "koh-samui"], "pattaya": ["bangkok"], "chiang-mai": ["pai", "bangkok"],
        "pai": ["chiang-mai"], "phuket": ["krabi", "koh-samui", "bangkok"], "krabi": ["phuket", "koh-phangan"],
        "koh-samui": ["koh-phangan", "bangkok"], "koh-phangan": ["koh-samui", "krabi"]}
APT = {"bangkok": "BKK", "phuket": "HKT", "koh-samui": "USM", "chiang-mai": "CNX", "krabi": "KBV"}
def dname(slug): return next(d for d in DESTS if d["slug"] == slug)
def continue_block(d):
    out = ""
    for n in NEAR.get(d["slug"], []):
        nd = dname(n)
        btns = f'<a class="btn sec2 ic ic-ticket" href="{e(twelvego(d["en"], nd["en"]))}" {SP}>' + L3("כרטיסים ב-12Go", "Tickets on 12Go", "Billets sur 12Go") + '</a>'
        if d["slug"] in APT and n in APT and "bangkok" in (d["slug"], n):
            r = APT[d["slug"]] + "-" + APT[n]
            btns += f' <a class="btn sec2 ic ic-flight" {fly_attr(r)} {SP}>' + L3("טיסה", "Flight", "Vol") + '</a>'
        out += f'<div class="ncard"><a class="nimg" href="{BASE}/d/{n}/"><img src="{e(thumb(nd["img"]["u"], 500))}" alt="{e(nd["img"]["alt"])}" loading="lazy"></a><div><h3><a href="{BASE}/d/{n}/">{e(nd["name"])}</a></h3><p class="small">{e(nd["tagline"])}</p><div class="nbtn">{btns}</div></div></div>'
    return out
def qa(answer, btn=""):
    return f'<div class="qa"><p class="lead2">{answer}</p>{btn}</div>'
UPDATES = json.load(open(os.path.join(ROOT, "data/updates.json"), encoding="utf-8")) if os.path.exists(os.path.join(ROOT, "data/updates.json")) else []

# ---------- attractions pages (Hebrew only for now) ----------
APAGES = json.load(open(os.path.join(ROOT, "data/attraction_pages.json"), encoding="utf-8")) if os.path.exists(os.path.join(ROOT, "data/attraction_pages.json")) else {}
HE_ONLY = {"d/%s/attractions/" % k for k in APAGES}
LIC_URL = {"CC BY 2.0": "https://creativecommons.org/licenses/by/2.0/", "CC BY 3.0": "https://creativecommons.org/licenses/by/3.0/", "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0/",
           "CC BY-SA 2.0": "https://creativecommons.org/licenses/by-sa/2.0/", "CC BY-SA 3.0": "https://creativecommons.org/licenses/by-sa/3.0/", "CC BY-SA 3.0 de": "https://creativecommons.org/licenses/by-sa/3.0/de/",
           "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/", "CC BY-SA 2.5": "https://creativecommons.org/licenses/by-sa/2.5/", "CC0": "https://creativecommons.org/publicdomain/zero/1.0/"}
def lic_link(l):
    u = LIC_URL.get(l)
    return ('<a href="%s" %s rel="license noopener">%s</a>' % (u, 'target="_blank"', e(l))) if u else e(l)
GYG_ID = AFF.get("gyg_partner_id", "")
def gyg_he(q):
    """קישור שותפים ישיר ל-GetYourGuide בעברית. פעיל רק כשיש gyg_partner_id ב-config."""
    return "https://www.getyourguide.com/he-il/s/?q=%s&partner_id=%s&cmp=kohsher-attr" % (quote_plus(q), GYG_ID)
def gyg_widget(q, n=3):
    if not GYG_ID: return ""
    return ('<div class="gygw" data-gyg-href="https://widget.getyourguide.com/default/activities.frame" data-gyg-locale-code="he-IL" data-gyg-widget="activities" '
            'data-gyg-number-of-items="%d" data-gyg-partner-id="%s" data-gyg-q="%s"></div>' % (n, e(GYG_ID), e(q)))
def attr_page(slug, variant=""):
    A = APAGES[slug]; d = dname(slug); reg = REGIONS[d["region"]] if isinstance(REGIONS, dict) else next(r for r in REGIONS if r["id"] == d["region"])
    path = "d/%s/attractions/" % slug if not variant else "d/%s/attractions-%s/" % (slug, variant)
    byid = {a["id"]: a for a in ATTR}
    ttl = A["title"]; seo = A["seo_title"].replace("{Y}", str(YEAR))
    rows = ""; secs = ""; ilist = []
    for i, it in enumerate(A["items"], 1):
        src = byid.get(it["ref"], {})
        img = it.get("img") or byid.get(it.get("img_ref", it["ref"]), {}).get("img")
        aif = it.get("ai", "%s/%s" % (slug, it["ref"]))
        ai = os.path.join(ROOT, "src/attr/%s.webp" % aif)
        kid = it.get("klook") or src.get("klook")
        q = it.get("q") or src.get("q") or it["h"]
        anchor = "a-" + it["ref"]
        rows += f'<tr><td><a href="#{anchor}">{e(it["h"])}</a></td><td>{e(it["area"])}</td><td>{e(it["time"])}</td><td>{e(it["kids"])}</td></tr>'
        if img:
            fig = f'<figure class="apic"><img src="{e(thumb(img["u"], 960))}" alt="{e(it["h"])}" loading="lazy" decoding="async"><figcaption><a href="{e(img["src"])}" {EXT}>צילום: {e(img["by"])}</a> · {lic_link(img["lic"])}</figcaption></figure>'
        elif os.path.exists(ai):
            fig = f'<figure class="apic"><img src="{BASE}/assets/attr/{aif}.webp" alt="{e(it["h"])} - איור להמחשה" loading="lazy" decoding="async"><figcaption>איור להמחשה (AI), לא צילום של המקום</figcaption></figure>'
        else:
            fig = f'<div class="apic anum" aria-hidden="true"><span>{i}</span></div>'
        btns = ""
        kl = klook_activity(kid) if kid else (attr_url({"name": it["h"], "q": q}) if it.get("btn") else "")
        gids = it.get("gyg") or []
        if GYG_ID and gids and A.get("gyg_loc"):
            btns += f'<a class="btn pri ic ic-tours" href="https://www.getyourguide.com/he-il/{A["gyg_loc"]}/-t{gids[0]}/?partner_id={GYG_ID}&amp;cmp=kohsher-attr" {SP}>{"להזמנה ב-" if kl else "סיור שעובר כאן ב-"}<bdi>GetYourGuide</bdi></a>'
            if kl: btns += f'<a class="btn sec2" href="{e(kl)}" {SP}>להשוואה ב-<bdi>Klook</bdi></a>'
        elif GYG_ID and kl:
            btns += f'<a class="btn pri ic ic-tours" href="{e(gyg_he(it.get("gyg_q") or (q if d["en"].lower() in q.lower() else q + " " + d["en"])))}" {SP}>להזמנה ב-<bdi>GetYourGuide</bdi></a>'
            btns += f'<a class="btn sec2" href="{e(kl)}" {SP}>להשוואה ב-<bdi>Klook</bdi></a>'
        elif kid: btns += f'<a class="btn pri ic ic-tours" href="{e(kl)}" {SP}>{e(it.get("btn") or "לסיור ולכרטיסים ב-Klook").replace("Klook", "<bdi>Klook</bdi>")}</a>'
        elif it.get("btn"): btns += f'<a class="btn pri ic ic-tours" href="{e(kl)}" {SP}>{e(it["btn"]).replace("Klook", "<bdi>Klook</bdi>")}</a>'
        if it.get("via"): btns += f'<a class="btn sec2" href="#a-{it["via"]}">בסיור נקודות השיא של האי</a>'
        btns += f'<a class="btn sec2" href="{e(gmaps(q + " " + d["en"] + " Thailand"))}" {EXT}>ניווט במפה</a>'
        maplink = f'<a class="amap" href="{e(gmaps(q + " " + d["en"] + " Thailand"))}" {EXT}>ניווט במפה</a>'
        meta = f'<p class="ameta2"><span>{e(it["area"])}</span><span>{e(it["time"])}</span><span>{e(it["when"])}</span><span>ילדים: {e(it["kids"])}</span>{maplink}</p>'
        _du = adet_url(slug, it["ref"]) if 'adet_url' in globals() else ''
        head = f'<h2><span class="ano">{i}.</span> ' + (f'<a href="{_du}">{e(it["h"])}</a>' if _du else e(it["h"])) + '</h2>' + (f'<p class="amore"><a href="{_du}">למדריך המלא: {e(it["h"])} ←</a></p>' if _du else '')
        if GYG_ID and gids:
            gw = f'<div class="gygbox"><div data-gyg-href="https://widget.getyourguide.com/default/availability.frame" data-gyg-tour-id="{gids[0]}" data-gyg-locale-code="he-IL" data-gyg-currency="ILS" data-gyg-widget="availability" data-gyg-variant="horizontal" data-gyg-partner-id="{e(GYG_ID)}"></div></div>'
            secs += f"""<section class="aitem agyg" id="{anchor}"><div class="abody">{head}{meta}
<p>{e(it["body"])}</p>
<p class="atip"><b>טיפ כשר:</b> {e(it["tip"])}</p></div>{gw}</section>"""
        else:
            via = f'<p class="avia"><a href="#a-{it["via"]}">{e(it.get("via_text", "רוצים לראות את זה בלי לנהוג? בסיור נקודות השיא של האי"))} ↓</a></p>' if it.get("via") else ""
            kb = f'<div class="abtns"><a class="btn pri ic ic-tours" href="{e(kl)}" {SP}>{e(it.get("btn") or "לסיור ולכרטיסים ב-Klook").replace("Klook", "<bdi>Klook</bdi>")}</a></div>' if (kl and not it.get("via")) else ""
            secs += f"""<section class="aitem" id="{anchor}">{fig}<div class="abody">{head}{meta}
<p>{e(it["body"])}</p>
<p class="atip"><b>טיפ כשר:</b> {e(it["tip"])}</p>{via}{kb}</div></section>"""
        o = {"@type": "ListItem", "position": i, "item": {"@type": "TouristAttraction", "name": it["h"], "description": it["body"], "url": URL + "/" + path + "#" + anchor}}
        if img: o["item"]["image"] = thumb(img["u"], 960)
        lat = it.get("lat") or src.get("lat")
        if lat: o["item"]["geo"] = {"@type": "GeoCoordinates", "latitude": lat, "longitude": it.get("lon") or src.get("lon")}
        ilist.append(o)
    facts = "".join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in A["facts"])
    plan = "".join(f'<li><b>{e(k)}</b> {e(v)}</li>' for k, v in A["plan"])
    toc = "".join(f'<a class="chip" href="#{h}">{t}</a>' for h, t in [("list", "כל האטרקציות"), ("plan", "מסלול מומלץ"), ("kids", "עם ילדים"), ("kosher", "אוכל כשר בדרך"), ("faq", "שאלות")])
    body = f"""<div class="wrap attrp">
<nav class="crumbs" aria-label="פירורי לחם"><a href="{BASE}/">בית</a><span>/</span><a href="{BASE}/d/{slug}/">{e(d['name'])}</a><span>/</span><b>אטרקציות</b></nav>
<section class="dhero ahero">
<img src="{e(thumb(d['img']['u'], 960))}" srcset="{e(thumb(d['img']['u'], 640))} 640w" sizes="100vw" alt="{e(d['img']['alt'])}" fetchpriority="high" decoding="async">
<div class="dcap"><span class="rpill" style="--rc:{reg['color']}">{e(d['name'])}</span><h1>{e(ttl)}</h1><p>עודכן {UPD_HE} · {len(A['items'])} אטרקציות עם טיפים, מפה וקישורי הזמנה</p></div>
{credit(d['img'])}
</section>
<div class="agrid">
<div class="card qsum"><h2>בקצרה: מה הכי שווה לעשות ב{e(d['name'])}</h2>
<ol class="qlist">{"".join('<li><a href="#a-%s">%s</a><span>%s</span></li>' % (it["ref"], e(it["h"]), e(it["time"])) for it in A["items"][:8])}</ol>
<p class="qnote">{e(A['answer_note'])}</p></div>
<div class="card qfacts"><h3>מה צריך לדעת</h3><dl>{facts}</dl></div>
</div>
<nav class="tabs" aria-label="בעמוד הזה">{toc}</nav>
<section class="sec" id="list"><h2>{len(A["items"])} האטרקציות המובילות ב{e(d["name"])} - טבלה מהירה</h2>
<div class="tblw" tabindex="0" role="region" aria-label="טבלת האטרקציות"><table class="atbl"><thead><tr><th scope="col">אטרקציה</th><th scope="col">אזור</th><th scope="col">משך</th><th scope="col">ילדים</th></tr></thead><tbody>{rows}</tbody></table></div>
</section>
{secs}
<p class="small muted">חלק מהאתרים כאן הם מקדשים פעילים. לא כולם נכנסים אליהם, ושומרי מצוות רבים נמנעים מכך מסיבות הלכתיות. מי שמבקר: כתפיים וברכיים מכוסות. דמי כניסה ומחירי סיורים משתנים, ולכן לא ציינו אותם. לפני שיוצאים בודקים שעות ותנאים מול המפעיל. <a href="{BASE}/terms/">תנאי השימוש</a>.</p>
<section class="sec" id="plan"><h2>מסלול מומלץ: {len(A["plan"])} ימים ב{e(d["name"])}</h2><ol class="aplan">{plan}</ol></section>
<section class="sec" id="kids"><h2>מה עושים ב{e(d["name"])} עם ילדים</h2><p>{e(A['kids'])}</p></section>
<section class="sec" id="kosher"><h2>אוכל כשר בדרך לאטרקציות</h2>
<p>{e(A['kosher'])}</p>
<div class="abtns"><a class="btn sec2" href="{BASE}/d/{slug}/#food">כל האוכל הכשר ב{e(d['name'])}</a><a class="btn sec2" href="{BASE}/chabad/{A.get('chabad', slug)}/">{e(A.get('chabad_name', 'בית חב״ד ' + d['name']))}</a><a class="btn sec2" href="{BASE}/d/{slug}/#hotels">מלונות ליד חב״ד</a></div>
</section>
<section class="sec" id="more"><h2>עוד סיורים ופעילויות</h2><p>רוצים עוד רעיונות? <a class="ic ic-tours" href="{e(("https://www.getyourguide.com/he-il/" + A["gyg_loc"] + "/?partner_id=" + GYG_ID + "&cmp=kohsher-attr") if (GYG_ID and A.get("gyg_loc")) else klook_city(d['en']))}" {SP}>כל הסיורים ב{e(d['name'])} ב-<bdi>{"GetYourGuide" if (GYG_ID and A.get("gyg_loc")) else "Klook"}</bdi></a>. חלק מהקישורים בעמוד הם קישורי שותפים, ואנחנו עשויים לקבל עמלה בלי תוספת מחיר עבורכם.</p>{"" if GYG_ID else klook_widget(d)}</section>
<section class="sec" id="faq"><h2>שאלות נפוצות על אטרקציות ב{e(d["name"])}</h2>{faq_html(A['faq'])}</section>
<p class="small muted" style="margin-top:24px"><a href="{BASE}/d/{slug}/">← חזרה למדריך הכשר לקוסמוי</a></p>
</div>"""
    ld = [{"@context": "https://schema.org", "@type": "ItemList", "name": ttl, "itemListOrder": "https://schema.org/ItemListOrderDescending", "numberOfItems": len(ilist), "itemListElement": ilist},
          faq_ld(A["faq"]), breadcrumb([("בית", ""), (d["name"], "d/%s/" % slug), ("אטרקציות", path)])]
    gscript = ('<script async defer src="https://widget.getyourguide.com/dist/pa.umd.production.min.js" data-gyg-partner-id="%s"></script>' % e(GYG_ID)) if GYG_ID else ""
    write(path.rstrip("/"), page(path, seo, A["desc"], body, active="", jsonld=ld, og_img=d["img"]["u"], scripts=gscript, extra_head='<meta name="robots" content="noindex">' if (A.get("draft") or variant) else ""))

# ---------- attraction detail pages + airport transfer pages (Hebrew only) ----------
ADET = {}
for _f in ("attraction_detail_bkk_hkt.json", "attraction_detail_cnx_usm.json", "attraction_detail_kbi.json", "attraction_detail_pty_kpg.json"):
    _p = os.path.join(ROOT, "data", _f)
    if os.path.exists(_p):
        for _k, _v in json.load(open(_p, encoding="utf-8")).items(): ADET.setdefault(_k, {}).update(_v)
def adet_url(slug, ref):
    x = ADET.get(slug, {}).get(ref)
    return ("%s/d/%s/attractions/%s/" % (BASE, slug, x["s"])) if x else ""
for _k, _v in ADET.items():
    for _r, _x in _v.items(): HE_ONLY.add("d/%s/attractions/%s/" % (_k, _x["s"]))
AIRP = {
 "bangkok": {"code": "BKK", "ap": "נמל התעופה סוברנבהומי", "apen": "Suvarnabhumi Airport", "t": "הסעה משדה התעופה בבנגקוק (סוברנבהומי) למלון",
  "d": "איך מגיעים משדה התעופה סוברנבהומי לקאו סאן, סוקומוויט וסילום: הסעה פרטית עם נהג ושלט, מונית, Grab ורכבת Airport Rail Link. זמני נסיעה וטיפים לנחיתה מישראל.",
  "lead": "נוחתים בבנגקוק אחרי טיסת לילה? נהג שמחכה לכם באולם הנוסעים עם שלט, במחיר קבוע מראש, מביא אתכם ישר למלון - בלי תור למוניות ובלי מיקוח.",
  "dist": "כ-30 ק״מ", "time": "40-75 דקות", "area": "מרכז העיר",
  "opts": [["הסעה פרטית מוזמנת מראש", "נהג עם שלט באולם הנוסעים, מעקב אחרי הטיסה, עזרה עם המזוודות ומחיר קבוע עד דלת המלון. האפשרות הכי נוחה למשפחות, לזוגות ולנחיתות לילה."], ["מונית מהדלפק", "תור המוניות הרשמי נמצא בקומה התחתונה. משלמים לפי מונה, בתוספת עמלת שדה ואגרות כביש."], ["Grab", "זמין עם אינטרנט בטלפון. נקודת האיסוף מסומנת, ולפעמים צריך ללכת אליה."], ["רכבת Airport Rail Link", "רכבת מהירה וזולה למרכז העיר, עם מעבר לרכבות ה-BTS וה-MRT. פחות נוחה עם הרבה מזוודות."]],
  "tips": ["מפעילים eSIM עוד בארץ כדי לקבל את הודעת הנהג בנחיתה.", "לקאו סאן אין רכבת ישירה - מונית או הסעה נוחות יותר.", "בשעות העומס הנסיעה למרכז מתארכת משמעותית.", "שומרים את כתובת המלון בתאית בטלפון."],
  "faq": [["כמה זמן הנסיעה מסוברנבהומי לקאו סאן?", "בערך 45-75 דקות, תלוי בשעה ובתנועה."], ["האם הנהג מחכה אם הטיסה מתעכבת?", "בהסעה מוזמנת מראש כן - הנהג עוקב אחרי מספר הטיסה."], ["יש טיסות ישירות מישראל לבנגקוק?", "כן, כמה חברות טסות ישירות מתל אביב לסוברנבהומי. כדאי לבדוק את מה שזמין בתאריכים שלכם."], ["איך מגיעים מסוברנבהומי לפטאיה?", "בהסעה פרטית או במונית, כשעה וחצי, או באוטובוס ישיר מהשדה."]]},
 "phuket": {"code": "HKT", "ap": "נמל התעופה של פוקט", "apen": "Phuket International Airport", "t": "הסעה משדה התעופה בפוקט למלון: פטונג, קטה וקרון",
  "d": "איך מגיעים משדה התעופה של פוקט לפטונג, קטה, קרון וחופי הצפון: הסעה פרטית עם נהג ושלט, מונית, אוטובוס השדה ו-Grab. זמני נסיעה וטיפים.",
  "lead": "שדה התעופה של פוקט נמצא בצפון האי, והחופים הפופולריים רחוקים ממנו. הסעה פרטית שהוזמנה מראש חוסכת תור ומיקוח, ומביאה אתכם עד המלון.",
  "dist": "30-45 ק״מ", "time": "45-75 דקות", "area": "פטונג וקטה",
  "opts": [["הסעה פרטית מוזמנת מראש", "נהג עם שלט, מעקב אחרי הטיסה ומחיר קבוע עד המלון. הכי נוח למשפחות ולנחיתות מאוחרות."], ["מונית מהדלפק", "יש דלפק מוניות רשמי ביציאה, עם מחירים קבועים לפי אזור."], ["אוטובוס השדה", "אוטובוס כתום זול לפוקט טאון ולחלק מהחופים, עם החלפה."], ["Grab", "זמין בשדה, עם נקודת איסוף מסומנת."]],
  "tips": ["בודקים מראש כמה זמן הנסיעה לחוף שלכם - הצפון קרוב, הדרום רחוק.", "מפעילים eSIM עוד בארץ.", "מי שממשיך למעבורת לאיים מתאם את ההסעה מראש.", "בעונה העמוסה התורים למוניות ארוכים."],
  "faq": [["כמה זמן הנסיעה משדה התעופה לפטונג?", "בערך 45-60 דקות."], ["כמה זמן לקטה ולקרון?", "בערך שעה עד שעה ורבע."], ["יש טיסות ישירות מישראל לפוקט?", "בעונות מסוימות יש טיסות ישירות מתל אביב. כדאי לבדוק את הטיסות לתאריכים שלכם."]]},
}
for _k in AIRP: HE_ONLY.add("d/%s/airport-transfer/" % _k)
def land_block(slug, here=False):
    a = AIRP.get(slug)
    if not a: return ""
    return (f'<aside class="landblk he-only"><p class="lk">נוחתים ב{e(dname(slug)["name"])}?</p><h2>מהשדה למלון, בלי לחץ</h2>'
            f'<p>נהג מחכה לכם באולם הנוסעים עם שלט בשמכם, עוקב אחרי הטיסה אם היא מתעכבת, ומביא אתכם עד דלת המלון במחיר קבוע מראש.</p>'
            f'<div class="abtns">{"" if here else f"""<a class="btn pri" href="{BASE}/d/{slug}/airport-transfer/">כל האפשרויות מ{e(a["ap"])}</a>"""}'
            f'<a class="btn {"pri" if here else "sec2"}" href="{e(transfer_url(slug))}" {SP}>להזמנת הסעה במחיר קבוע</a></div></aside>')
def attr_detail_pages():
    byid = {a["id"]: a for a in ATTR}
    for slug, D_ in ADET.items():
        A = APAGES[slug]; d = dname(slug); items = {it["ref"]: it for it in A["items"]}
        refs = [r for r in D_ if r in items]
        for ref in refs:
            it = items[ref]; x = D_[ref]; src = byid.get(ref, {})
            path = "d/%s/attractions/%s/" % (slug, x["s"])
            img = it.get("img") or byid.get(it.get("img_ref", ref), {}).get("img")
            aif = it.get("ai", "%s/%s" % (slug, ref)); ai = os.path.exists(os.path.join(ROOT, "src/attr/%s.webp" % aif))
            if img:
                fig = f'<figure class="dpic"><img src="{e(thumb(img["u"], 1280))}" srcset="{e(thumb(img["u"], 640))} 640w, {e(thumb(img["u"], 960))} 960w, {e(thumb(img["u"], 1280))} 1280w" sizes="(max-width:900px) 100vw, 900px" alt="{e(it["h"])}" fetchpriority="high" decoding="async"><figcaption><a href="{e(img["src"])}" {EXT}>צילום: {e(img["by"])}</a> · {lic_link(img["lic"])} · Wikimedia Commons</figcaption></figure>'
                og = thumb(img["u"], 1280)
            elif ai:
                fig = f'<figure class="dpic"><img src="{BASE}/assets/attr/{aif}.webp" alt="{e(it["h"])} - איור להמחשה" fetchpriority="high" decoding="async"><figcaption>איור להמחשה (AI), לא צילום של המקום</figcaption></figure>'
                og = URL + "/assets/attr/%s.webp" % aif
            else:
                fig = ""; og = d["img"]["u"]
            q = it.get("q") or src.get("q") or it["h"]
            kid = it.get("klook") or src.get("klook")
            kl = klook_activity(kid) if kid else ""
            gids = it.get("gyg") or []
            if GYG_ID and gids and A.get("gyg_loc"):
                main = "https://www.getyourguide.com/he-il/%s/-t%s/?partner_id=%s&cmp=kohsher-attr-detail" % (A["gyg_loc"], gids[0], GYG_ID); mainlab = "GetYourGuide"
            elif GYG_ID:
                main = gyg_he(it.get("gyg_q") or (q if d["en"].lower() in q.lower() else q + " " + d["en"])); mainlab = "GetYourGuide"
            else:
                main = kl or klook_city(d["en"]); mainlab = "Klook"
            widget = (f'<div class="gygbox"><div data-gyg-href="https://widget.getyourguide.com/default/availability.frame" data-gyg-tour-id="{gids[0]}" data-gyg-locale-code="he-IL" data-gyg-currency="ILS" data-gyg-widget="availability" data-gyg-variant="horizontal" data-gyg-partner-id="{e(GYG_ID)}"></div></div>'
                      if (GYG_ID and gids) else (gyg_widget(it.get("gyg_q") or q + " " + d["en"], 3) if GYG_ID else ""))
            btns = f'<a class="btn pri ic ic-tours" href="{e(main)}" {SP}>לבדוק מחיר וזמינות ב-<bdi>{mainlab}</bdi></a>' + (f'<a class="btn sec2" href="{e(kl)}" {SP}>להשוואה ב-<bdi>Klook</bdi></a>' if (kl and mainlab != "Klook") else "")
            sib = [r for r in refs if r != ref]
            sibs = "".join(f'<li><a href="{BASE}/d/{slug}/attractions/{D_[r]["s"]}/"><b>{e(items[r]["h"])}</b><span>{e(items[r]["time"])} · {e(items[r]["area"])}</span></a></li>' for r in sib)
            gm = gmaps(q + " " + d["en"] + " Thailand")
            body = f"""<div class="wrap attrp adet">
<nav class="crumbs" aria-label="פירורי לחם"><a href="{BASE}/">בית</a><span>/</span><a href="{BASE}/d/{slug}/">{e(d['name'])}</a><span>/</span><a href="{BASE}/d/{slug}/attractions/">אטרקציות</a><span>/</span><b>{e(it['h'])}</b></nav>
{fig}
<header class="dethead"><h1>{e(it['h'])}</h1><p class="lead2">{e(it['body'])}</p>
<dl class="dfacts"><div><dt>אזור</dt><dd>{e(it['area'])}</dd></div><div><dt>משך</dt><dd>{e(it['time'])}</dd></div><div><dt>מתי</dt><dd>{e(it['when'])}</dd></div><div><dt>עם ילדים</dt><dd>{e(it['kids'])}</dd></div></dl>
<div class="abtns">{btns}<a class="btn sec2" href="{e(gm)}" {EXT}>ניווט במפה</a></div></header>
<section class="sec"><h2>מה רואים</h2><div class="dsee">{"".join(f'<div class="card"><h3>{e(t)}</h3><p>{e(p)}</p></div>' for t, p in x['see'])}</div></section>
<section class="sec"><h2>איך מגיעים</h2><p>{e(x['how'])}</p><h3>מתי הכי כדאי</h3><p>{e(x['when'])}</p></section>
<section class="sec" id="book"><h2>כרטיסים וסיורים</h2><p>{e(x['tix'])}</p>{widget}<div class="abtns">{btns}</div>
<p class="small muted">חלק מהקישורים הם קישורי שותפים, ואנחנו עשויים לקבל עמלה בלי תוספת מחיר עבורכם. המחיר והתנאים המחייבים הם אלה שמופיעים אצל הספק. <a href="{BASE}/about/">גילוי נאות</a></p></section>
<section class="sec"><h2>טיפים</h2><ul class="dtips">{"".join('<li>%s</li>' % e(t) for t in x['tips'])}</ul><p class="atip"><b>טיפ כשר:</b> {e(it['tip'])}</p>
<div class="abtns"><a class="btn sec2" href="{BASE}/d/{slug}/#food">אוכל כשר ב{e(d['name'])}</a><a class="btn sec2" href="{BASE}/d/{slug}/#hotels">מלונות ליד חב״ד</a></div></section>
{land_block(slug)}
<section class="sec" id="faq"><h2>שאלות נפוצות על {e(it['h'])}</h2>{faq_html(x['faq'])}</section>
<section class="sec"><h2>עוד אטרקציות ב{e(d['name'])}</h2><ul class="dsib">{sibs}<li><a href="{BASE}/d/{slug}/attractions/"><b>כל האטרקציות ב{e(d['name'])}</b><span>טבלה, מסלול מומלץ ועם ילדים</span></a></li></ul></section>
<p class="small muted">דמי כניסה, שעות ותנאים משתנים, ולכן בודקים אותם מול המפעיל לפני היציאה. <a href="{BASE}/terms/">תנאי השימוש</a>.</p>
<div class="stickcta"><a href="{e(main)}" {SP}>מחיר וזמינות: {e(it['h'])}</a></div>
</div>"""
            ta = {"@context": "https://schema.org", "@type": "TouristAttraction", "name": it["h"], "description": x["d"], "url": URL + "/" + path, "image": og, "containedInPlace": {"@type": "City", "name": d["name"]}}
            lat = it.get("lat") or src.get("lat")
            if lat: ta["geo"] = {"@type": "GeoCoordinates", "latitude": lat, "longitude": it.get("lon") or src.get("lon")}
            ld = [ta, faq_ld(x["faq"]), breadcrumb([("בית", ""), (d["name"], "d/%s/" % slug), ("אטרקציות", "d/%s/attractions/" % slug), (it["h"], path)])]
            gscript = ('<script async defer src="https://widget.getyourguide.com/dist/pa.umd.production.min.js" data-gyg-partner-id="%s"></script>' % e(GYG_ID)) if GYG_ID else ""
            write(path.rstrip("/"), page(path, x["t"], x["d"], body, active="", jsonld=ld, og_img=og, scripts=gscript))
def transfer_pages():
    for slug, a in AIRP.items():
        d = dname(slug); path = "d/%s/airport-transfer/" % slug; book = transfer_url(slug)
        top = [x for x in APAGES.get(slug, {}).get("items", []) if x["ref"] in ADET.get(slug, {})]
        body = f"""<div class="wrap attrp adet">
<nav class="crumbs" aria-label="פירורי לחם"><a href="{BASE}/">בית</a><span>/</span><a href="{BASE}/d/{slug}/">{e(d['name'])}</a><span>/</span><b>הסעה משדה התעופה</b></nav>
<section class="dhero ahero"><img src="{e(thumb(d['img']['u'], 960))}" alt="{e(d['img']['alt'])}" fetchpriority="high" decoding="async"><div class="dcap"><span class="rpill">{e(a['ap'])} · {a['code']}</span><h1>{e(a['t'])}</h1><p>{e(a['lead'])}</p></div>{credit(d['img'])}</section>
<dl class="dfacts"><div><dt>מרחק</dt><dd>{e(a['dist'])}</dd></div><div><dt>זמן נסיעה ל{e(a['area'])}</dt><dd>{e(a['time'])}</dd></div><div><dt>שירות</dt><dd>נהג עם שלט</dd></div><div><dt>מחיר</dt><dd>קבוע מראש</dd></div></dl>
<div class="abtns"><a class="btn pri" href="{e(book)}" {SP}>להזמנת הסעה במחיר קבוע</a><a class="btn sec2" href="{e(kiwitaxi(slug) if slug in KIWI else book)}" {SP}>להשוואה ב-<bdi>Kiwitaxi</bdi></a></div>
<section class="sec"><h2>איך זה עובד</h2><div class="dsee"><div class="card"><h3>1. מזמינים מראש</h3><p>בוחרים רכב לפי מספר הנוסעים והמזוודות, ומוסרים מספר טיסה וכתובת מלון.</p></div><div class="card"><h3>2. הנהג עוקב אחרי הטיסה</h3><p>אם הטיסה מתעכבת, שעת האיסוף מתעדכנת.</p></div><div class="card"><h3>3. מחכים לכם עם שלט</h3><p>ביציאה מאולם הנוסעים מחכה נהג עם שלט בשמכם.</p></div><div class="card"><h3>4. עד דלת המלון</h3><p>בלי מיקוח ובלי מזומן מקומי אחרי טיסה ארוכה.</p></div></div></section>
<section class="sec"><h2>כל הדרכים להגיע מ{e(a['ap'])}</h2><div class="dsee">{"".join(f'<div class="card"><h3>{e(t)}</h3><p>{e(p)}</p></div>' for t, p in a['opts'])}</div>
<div class="abtns"><a class="btn pri" href="{e(book)}" {SP}>לבדוק מחיר להסעה פרטית</a></div><p class="small muted">חלק מהקישורים הם קישורי שותפים, ואנחנו עשויים לקבל עמלה בלי תוספת מחיר עבורכם. <a href="{BASE}/about/">גילוי נאות</a></p></section>
<section class="sec"><h2>טיפים לנחיתה</h2><ul class="dtips">{"".join('<li>%s</li>' % e(t) for t in a['tips'])}</ul><div class="abtns"><a class="btn sec2" href="{e(YESIM)}" {SP}>eSIM לתאילנד</a><a class="btn sec2" href="{BASE}/d/{slug}/#hotels">מלונות ליד חב״ד</a><a class="btn sec2" href="{BASE}/info/">מידע למטייל</a></div></section>
<section class="sec" id="faq"><h2>שאלות נפוצות</h2>{faq_html(a['faq'])}</section>
{('<section class="sec"><h2>מה עושים ב%s</h2><ul class="dsib">%s</ul></section>' % (e(d['name']), "".join('<li><a href="%s/d/%s/attractions/%s/"><b>%s</b><span>%s</span></a></li>' % (BASE, slug, ADET[slug][x["ref"]]["s"], e(x["h"]), e(x["time"])) for x in top))) if top else ""}
<div class="stickcta"><a href="{e(book)}" {SP}>הסעה מהשדה במחיר קבוע</a></div>
</div>"""
        ld = [faq_ld(a["faq"]), {"@context": "https://schema.org", "@type": "Airport", "name": a["apen"], "iataCode": a["code"]}, breadcrumb([("בית", ""), (d["name"], "d/%s/" % slug), ("הסעה משדה התעופה", path)])]
        write(path.rstrip("/"), page(path, a["t"], a["d"], body, active="", jsonld=ld, og_img=d["img"]["u"]))

# ---------- destination page ----------
KLOOK_CITY = {"bangkok": 4, "phuket": 7, "chiang-mai": 703137, "koh-samui": 702414, "krabi": 702328, "pattaya": 17, "pai": 702661}
def klook_widget(d):
    """ווידג'ט רשמי של Klook (Travelpayouts): 3 חוויות עם תמונה, דירוג ומחיר. אין עיר ב-Klook לקופנגן."""
    cid = KLOOK_CITY.get(d["slug"])
    if not cid or not TP: return ""
    kp = TP.get("klook", {})
    def src(loc):
        return ("https://tpscr.com/content?currency=USD&amp;trs=%s&amp;shmarker=%s&amp;locale=%s&amp;city_id=%d&amp;amount=3&amp;powered_by=true&amp;campaign_id=%s&amp;promo_id=4497"
                % (TP.get("trs", ""), TP.get("marker", ""), loc, cid, kp.get("campaign_id", 137)))
    box = lambda loc: '<div class="kwidget" dir="ltr" style="min-height:120px;padding:8px;background:#fff;border-radius:14px" data-src="%s"></div>' % src(loc)
    he_box = box("en")
    AUTO[he_box] = (he_box, box("fr"))
    h = L3("חוויות פופולריות ב%s ב-Klook" % d["name"], "Popular experiences in %s on Klook" % d["en"], "Expériences populaires à %s sur Klook" % d["en"])
    n = L3("מוצרים, תמונות ומחירים מ-Klook, בעדכון אוטומטי. הזמנה דרך הקישורים לא עולה לכם יותר. התוכן באנגלית.", "Products, photos and prices from Klook, updated automatically. Booking through these links costs you nothing extra.", "Produits, photos et prix de Klook, mis à jour automatiquement. Réserver via ces liens ne vous coûte rien de plus.")
    # נטען רק כשגוללים אליו (מהירות + עוגיות של Klook רק למי שמגיע לרכיב); מוסתר אם חוסם פרסומות מנע אותו
    hide = "<script>(function(){var s=document.getElementById('klook');if(!s)return;var b=s.querySelector('.kwidget');function go(){if(b.dataset.done)return;b.dataset.done=1;var e=document.createElement('script');e.async=true;e.charset='utf-8';e.src=b.dataset.src;b.appendChild(e);setTimeout(function(){var f=s.querySelector('iframe');if(!f||f.getBoundingClientRect().height<50)s.hidden=true;},8000);}if('IntersectionObserver' in window){var o=new IntersectionObserver(function(en){if(en.some(function(x){return x.isIntersecting})){o.disconnect();go();}},{rootMargin:'400px'});o.observe(s);}else go();})()</script>"
    return '<div id="klook" class="he-only"><h3 style="margin-top:18px">%s</h3><p class="small">%s</p>%s</div>%s' % (e(h), e(n), he_box, hide)

def attr_teaser(d):
    """תקציר אטרקציות בדף היעד (עברית בלבד): 3 אטרקציות עם תמונה וקישור לדף האטרקציות."""
    A = APAGES[d["slug"]]; byid = {a["id"]: a for a in ATTR}; cards = ""; n = 0
    for it in A["items"]:
        img = it.get("img") or byid.get(it.get("img_ref", it["ref"]), {}).get("img")
        if not img: continue
        n += 1
        cards += f'<a class="tcard" href="{BASE}/d/{d["slug"]}/attractions/#a-{it["ref"]}"><img src="{e(thumb(img["u"], 500))}" alt="{e(it["h"])}" loading="lazy" decoding="async"><span class="tt">{e(it["h"])}</span><span class="tm">{e(it["time"])}</span></a>'
        if n == 3: break
    return (f'<div class="he-only"><div class="tgrid">{cards}</div><p style="margin-top:14px"><a class="btn pri" href="{BASE}/d/{d["slug"]}/attractions/">כל {len(A["items"])} האטרקציות ב{e(d["name"])}, עם מחירים בשקלים ומסלול</a></p></div>')

def dest_page(d):
    slug = d["slug"]
    reg = REGIONS[d["region"]]
    G = GUIDES[slug]
    areas_html = "".join('<div class="area"><b>%s</b><p>%s</p></div>' % (e(a), e(b)) for a, b in G["stay"])
    ch = by_dest("chabad", slug)
    food = by_dest("food", slug)
    nfc = sum(1 for x in food if x.get("level") != "verify"); nvf = len(food) - nfc
    shops = by_dest("shops", slug)
    hotels = sorted(by_dest("hotels", slug), key=lambda h: (nearest(h) or (9e9,))[0])
    nm = sum(1 for f in food if f["level"] == "mehadrin")
    anchor = ch[0]["addr"] if ch else d["en"]
    isch = any("חב״ד" in c["name"] for c in ch)
    JW = "בית חב״ד" if isch else ("בית הלל" if slug == "krabi" else "בית הכנסת")   # עוגן יהודי בשם
    JM = "מבית חב״ד" if isch else ("מבית הלל" if slug == "krabi" else "מבית הכנסת")
    JS = "חב״ד" if isch else ("בית הלל" if slug == "krabi" else "בית כנסת")        # כותרת קצרה
    JE = "Chabad House" if isch else ("Hillel House (Jewish center)" if slug == "krabi" else "Moshe ve-Yosef synagogue at the Shilat Avenue hotel")
    JE2 = "Chabad" if isch else ("Hillel House" if slug == "krabi" else "the synagogue")
    JL = "בית חב״ד" if isch else ("מרכז יהודי" if slug == "krabi" else "בית כנסת")  # לסטטיסטיקה

    chabad_html = "".join(chabad_block(c, d) for c in ch)
    osm = ""
    lat, lon = d["lat"], d["lon"]
    if ch: lat, lon = ch[0]["lat"], ch[0]["lon"]
    bbox = "%f,%f,%f,%f" % (lon - .008, lat - .005, lon + .008, lat + .005)
    osm = poi_map(d, ch, food, shops, hotels, (lat, lon))

    if food:
        chips = '<div class="chips" data-chips="#foodlist" role="toolbar" aria-label="סינון">'
        chips += '<button class="chip" data-f="all" aria-pressed="true">הכול (%d)</button>' % len(food)
        if nm: chips += '<button class="chip" data-f="mehadrin" aria-pressed="false">מהדרין בלבד (%d)</button>' % nm
        if any("meat" in food_tags(f) for f in food): chips += '<button class="chip" data-f="meat" aria-pressed="false">בשרי</button>'
        if any("dairy" in food_tags(f) for f in food): chips += '<button class="chip" data-f="dairy" aria-pressed="false">חלבי ומאפים</button>'
        chips += "</div>"
        more = '<button class="btn sec2 block fmore" type="button" data-more="#foodlist">להציג את כל %d המקומות</button>' % len(food) if len(food) > 6 else ""
        food_html = chips + '<div id="foodlist" class="fgrid2%s">' % (" clamp" if len(food) > 6 else "") + "".join(food_item(f) for f in food) + "</div>" + more
    else:
        food_html = '<p class="note">עדיין אין כאן מסעדה בתעודה מחוץ לבית חב״ד. האוכל הכשר ביעד הזה עובר דרך בית חב״ד.</p>' if isch else '<p class="note">באתר לא מופיעה מסעדה כשרה ביעד הזה. כדאי להגיע עם אוכל ארוז ולקנות מוצרים עם הכשר מוכר.</p>'

    if shops:
        shops_html = '<div class="fgrid2">' + "".join(food_item(f) for f in shops) + "</div>"
    else:
        shops_html = '<p class="note">לא מצאנו כאן חנות כשרה או סופר עם מחלקה כשרה. מוצרים ארוזים בהכשר מוכר אפשר למצוא לפעמים בסופרים הגדולים, אבל ההיצע משתנה. כדאי להצטייד בבנגקוק או לשאול את %s.</p>' % JW
    hotels_html = hotel_concept(hotels, d, ch, "h-" + d["slug"])

    # ---- כותרות-שאלה ותשובות קצרות (SEO) ----
    X, XE = d["name"], d["en"]
    JWE = {"בית חב״ד": ("the Chabad House", "le Beth Habad"), "בית הלל": ("Hillel House", "la Maison Hillel"), "בית הכנסת": ("the synagogue", "la synagogue")}[JW]
    if isch:
        q_ch = L3("איפה בית חב״ד ב%s, ויש מניין?" % X, "Where is the Chabad House in %s, and is there a minyan?" % XE, "Où est le Beth Habad à %s, et y a-t-il un minyan ?" % XE)
    else:
        q_ch = L3("איפה מתפללים ב%s?" % X, "Where can you pray in %s?" % XE, "Où prier à %s ?" % XE)
    a_ch = []
    if ch:
        c0 = ch[0]
        daily = any("מניין" in sv or "תפילות" in sv for c in ch for sv in c["services"])
        a_ch = [L3("%s, %s." % (c0["name"], c0["addr"]), "%s, %s." % (TRL(c0["name"], "en"), TRL(c0["addr"], "en")), "%s, %s." % (TRL(c0["name"], "fr"), TRL(c0["addr"], "fr")))]
        if len(ch) > 1:
            a_ch.append(L3("יש ב%s עוד %d בתי כנסת, כולם בהמשך." % (X, len(ch) - 1), "%s has %d more synagogues, all listed below." % (XE, len(ch) - 1), "%s compte %d autres synagogues, toutes ci-dessous." % (XE, len(ch) - 1)))
        a_ch.append((L3("יש מניין יומי.", "There is a daily minyan.", "Il y a un minyan quotidien.") if daily else L3("את זמני התפילות כדאי לבדוק מראש בוואטסאפ.", "Check prayer times in advance on WhatsApp.", "Vérifiez les horaires des offices à l'avance sur WhatsApp.")))
        if any(c.get("mikveh") for c in ch):
            a_ch.append(L3("יש גם מקווה, בתיאום מראש.", "There is also a mikveh, by appointment.", "Il y a aussi un mikvé, sur rendez-vous."))
    a_ch = L3J(a_ch)
    btn_near = f'<a class="btn pri" href="{map_near(ch[0]["lat"], ch[0]["lon"])}" {SP}>' + L3("מלונות במרחק הליכה", "Hotels within walking distance", "Hôtels à distance de marche") + '</a>' if ch else ""
    meals = any("סעודות שבת" in sv for c in ch for sv in c["services"])
    q_sh = L3("איך נרשמים לסעודת שבת ב%s?" % X, "How do you sign up for a Shabbat meal in %s?" % XE, "Comment s'inscrire au repas de Chabbat à %s ?" % XE)
    if meals:
        a_sh = L3("שולחים הודעת וואטסאפ ל%s עד יום חמישי, עם מספר הסועדים. בשבתות עמוסות ובחגים נרשמים מוקדם יותר." % JW, "Send %s a WhatsApp message by Thursday with the number of guests. On busy Shabbatot and holidays, sign up earlier." % JWE[0], "Envoyez un message WhatsApp à %s avant jeudi avec le nombre de personnes. Pour les Chabbats chargés et les fêtes, inscrivez-vous plus tôt." % JWE[1])
    else:
        a_sh = L3("כדאי לברר מראש מול %s אם יש ארוחות שבת ומה המחיר." % JW, "Check in advance with %s whether there are Shabbat meals and what they cost." % JWE[0], "Renseignez-vous à l'avance auprès de %s sur les repas de Chabbat et leur prix." % JWE[1])
    cw = next((c for c in ch if c.get("phone") and wa(c["phone"])), None)
    REG("<0><1></1><3></3></0> הרשמה בוואטסאפ", "<0><1></1><3></3></0> Sign up on WhatsApp", "<0><1></1><3></3></0> S'inscrire sur WhatsApp")
    btn_sh = (f'<a class="btn pri wabtn" href="{wa_link(cw["phone"], WA_HELLO + ". אשמח להירשם לסעודת שבת. מספר סועדים: ")}" {EXT}>{WA_ICON} ' + L3("הרשמה בוואטסאפ", "Sign up on WhatsApp", "S'inscrire sur WhatsApp") + '</a>') if cw else ""
    q_food = L3("איפה אוכלים כשר ב%s?" % X, "Where can you eat kosher in %s?" % XE, "Où manger casher à %s ?" % XE)
    if slug == "koh-samui":
        q_food = L3("מסעדות כשרות ב%s" % X, "Kosher restaurants in %s" % XE, "Restaurants casher à %s" % XE)
    FQ = list(G["faq"])
    faq_more = ""
    if slug == "koh-samui":
        FQ.append((L3("מה זמני השבת בקוסמוי?", "What are the Shabbat times in Koh Samui?", "Quels sont les horaires de Chabbat à Koh Samui ?"),
                   L3("תאילנד קרובה לקו המשווה, ולכן בקוסמוי השבת נכנסת ויוצאת בשעה כמעט קבועה כל השנה. צאת השבת נעה בערך בין 18:30 ל-19:20, לפי העונה. הזמנים של השבת הקרובה מופיעים בעמוד הזה ובעמוד זמני השבת בתאילנד.",
                      "Thailand is close to the equator, so on Koh Samui Shabbat starts and ends at almost the same time all year. Shabbat ends roughly between 18:30 and 19:20, depending on the season. This week's times are on this page and on the Shabbat times in Thailand page.",
                      "La Thaïlande est proche de l'équateur : à Koh Samui, le Chabbat commence et se termine presque à la même heure toute l'année. Il se termine entre 18h30 et 19h20 environ, selon la saison. Les horaires de cette semaine figurent sur cette page et sur la page des horaires de Chabbat en Thaïlande.")))
        faq_more = '<p class="small" style="margin-top:12px"><a href="%s/shabbat/">%s</a></p>' % (BASE, e(L3("זמני שבת בקוסמוי ובכל יעד בתאילנד", "Shabbat times in Koh Samui and every destination in Thailand", "Horaires de Chabbat à Koh Samui et dans chaque destination en Thaïlande")))
    if food:
        a_food = L3("מסעדות כשרות ב%s: מקום אחד בתעודה" % X, "Kosher restaurants in %s: 1 certified place" % XE, "Restaurants casher à %s : 1 adresse certifiée" % XE) if nfc == 1 else L3("מסעדות כשרות ב%s: %d מקומות בתעודה" % (X, nfc), "Kosher restaurants in %s: %d certified places" % (XE, nfc), "Restaurants casher à %s : %d adresses certifiées" % (XE, nfc))
        a_food = L3J([a_food, L3(", %d מהם בהשגחת מהדרין" % nm, ", %d of them mehadrin" % nm, ", dont %d mehadrin" % nm) if nm else "", "."], "")
    else:
        a_food = L3("האוכל הכשר ב%s עובר דרך %s." % (X, JW), "Kosher food in %s goes through %s." % (XE, JWE[0]), "À %s, la nourriture casher passe par %s." % (XE, JWE[1])) if isch else L3("באתר לא מופיעה מסעדה כשרה ב%s. כדאי להגיע עם אוכל ארוז ולקנות מוצרים עם הכשר מוכר." % X, "No kosher restaurant is listed in %s. Bring packed food and buy products with a recognized hechsher." % XE, "Aucun restaurant casher n'est recensé à %s. Apportez des repas emballés et achetez des produits avec un hechsher reconnu." % XE)
    q_hot = L3("איפה לישון קרוב ל%s ב%s?" % (JW, X), "Where to stay near %s in %s?" % (JWE[0], XE), "Où dormir près de %s à %s ?" % (JWE[1], XE))
    a_hot = ""
    if hotels:
        h0 = hotels[0]
        a_hot = (L3("בדקנו מלון אחד: %s (%s)." % (h0["name"], walk_label(h0)), "We checked one hotel: %s (%s)." % (h0["name"], TRL(walk_label(h0), "en")), "Nous avons vérifié un hôtel : %s (%s)." % (h0["name"], TRL(walk_label(h0), "fr"))) if len(hotels) == 1 else
                 L3("בדקנו %d מלונות. הקרוב ביותר: %s (%s)." % (len(hotels), h0["name"], walk_label(h0)), "We checked %d hotels. The closest: %s (%s)." % (len(hotels), h0["name"], TRL(walk_label(h0), "en")), "Nous avons vérifié %d hôtels. Le plus proche : %s (%s)." % (len(hotels), h0["name"], TRL(walk_label(h0), "fr"))))
    q_todo = L3("מה עושים ב%s?" % X, "What to do in %s?" % XE, "Que faire à %s ?" % XE)
    btn_todo = f'<a class="btn sec2 ic ic-tours" href="{e(klook_city(XE))}" {SP}>' + L3("סיורים ופעילויות ב-Klook", "Tours and activities on Klook", "Visites et activités sur Klook") + '</a>'
    _A = APAGES.get(slug, {})
    if GYG_ID and _A.get("gyg_loc"):
        btn_todo = ('<span class="he-only"><a class="btn sec2 ic ic-tours" href="%s" %s>סיורים ופעילויות ב-<bdi>GetYourGuide</bdi></a></span>' % (e("https://www.getyourguide.com/he-il/%s/?partner_id=%s&cmp=kohsher-dest" % (_A["gyg_loc"], GYG_ID)), SP)
                    + '<div class="tr-only" data-tro="1">' + btn_todo + '</div><!--/tro-->')
    q_get = L3("איך מגיעים ל%s ואיך מתניידים?" % X, "How do you get to %s and get around?" % XE, "Comment aller à %s et s'y déplacer ?" % XE)
    upd = [u for u in UPDATES if u.get("dest") == slug and u.get("approved")]
    upd_html = ""
    if upd:
        upd_html = '<div class="panel" style="margin-top:14px"><h3 style="font-size:18px">' + L3("עדכונים מהשטח", "Updates from travelers", "Nouvelles du terrain") + '</h3><ul class="updl">' + "".join('<li><time datetime="%s">%s</time> %s</li>' % (u["date"], "{}.{}.{}".format(*reversed(u["date"].split("-"))), e(u["text"])) for u in sorted(upd, key=lambda u: u["date"], reverse=True)[:6]) + "</ul></div>"
    exp_url = (CFG["forms"]["report"] + "&ref=" + slug) if CFG["forms"]["report"] else BASE + "/join/"
    exp_btn = f'<div class="expbox"><p>' + L3("הייתם ב%s לאחרונה? ספרו לנו מה חוויתם, מה השתנה או מה חסר כאן. כל עדכון נבדק ומתפרסם עם תאריך." % X, "Been to %s lately? Tell us what you experienced, what changed or what's missing here. Every update is checked and published with a date." % XE, "Vous êtes allés à %s récemment ? Racontez-nous votre expérience, ce qui a changé ou ce qui manque ici. Chaque mise à jour est vérifiée et publiée avec sa date." % XE) + f'</p><a class="btn sec2" href="{e(exp_url)}" {EXT}>' + L3("ספרו לנו", "Tell us", "Racontez-nous") + '</a></div>'
    cont = continue_block(d)
    _rp = {"bangkok": "kosher-restaurants-bangkok", "koh-samui": "kosher-restaurants-koh-samui", "phuket": "kosher-restaurants-phuket"}.get(slug)
    _rl = []
    if _rp: _rl.append('<a href="%s/blog/%s/">%s</a>' % (BASE, _rp, e(L3("כל המסעדות הכשרות ב%s, עם שעות וטלפונים" % X, "All kosher restaurants in %s, with hours and phones" % XE, "Tous les restaurants casher à %s, avec horaires et téléphones" % XE))))
    _rl.append('<a href="%s/blog/kosher-restaurants-thailand/">%s</a>' % (BASE, e(L3("מסעדות כשרות בתאילנד, לפי יעד", "Kosher restaurants in Thailand, by destination", "Restaurants casher en Thaïlande, par destination"))))
    rest_links = '<p class="small" style="margin-top:12px">' + " · ".join(_rl) + "</p>"
    if slug == "krabi":
        rest_links += '<p style="margin-top:10px">' + L3("לפני שמתכננים ארוחות באאו נאנג, כדאי לקרוא את", "Before planning meals in Ao Nang, read", "Avant de prévoir vos repas à Ao Nang, lisez") + ' <a href="%s/blog/krabi-kosher-ao-nang/">%s</a> ' % (BASE, e(L3("המדריך המלא: כשר בקראבי", "the full guide: kosher in Krabi", "le guide complet : casher à Krabi"))) + L3("- מה בודקים בוואטסאפ לפני שמגיעים ומה מביאים מראש.", "- what to check on WhatsApp before you go and what to bring in advance.", "- ce qu\'il faut vérifier sur WhatsApp avant de venir et ce qu\'il faut apporter.") + '</p>'

    _pub = [x for x in load_posts() if x["status"] == "published"]
    _sel = [x for x in _pub if x.get("dest") == d["slug"]]
    for _sl in ("best-time-visit-thailand", "kosher-trip-thailand-guide") + (("car-scooter-rental-thailand",) if d["slug"] in CARS or d["slug"] in BIKES else ()):
        _x = next((y for y in _pub if y["slug"] == _sl), None)
        if _x and _x not in _sel: _sel.append(_x)
    _sel = _sel[:4]
    reads_html = ('<section class="sec" id="reads"><h2>' + L3("כתבות שכדאי לקרוא", "Articles worth reading", "Articles à lire") + '</h2><ul class="rlist">' + "".join(
        '<li><a href="%s/%s">%s</a></li>' % (BASE, post_url(x), e(L3(x["title"], x["tr"]["en"]["title"] if "en" in x["tr"] else x["title"], x["tr"]["fr"]["title"] if "fr" in x["tr"] else x["title"]))) for x in _sel) + '</ul></section>') if _sel else ""
    cont_html = ('<section class="sec" id="next"><h2>' + L3("ממשיכים מ%s?" % X, "Moving on from %s?" % XE, "Vous continuez après %s ?" % XE) + '</h2><div class="ngrid">' + cont + '</div></section>') if cont else ""

    frm = FROM[slug]
    to = d["en"]
    getting = f"""<p>{e(d['getting'])}</p>"""
    K = []
    fr, ft, fx = FLY[slug]
    K.append(kit("טיסות", ft, fx, flights(fr), "Aviasales", fr))
    if frm != to:
        K.append(kit("אוטובוס, רכבת ומעבורת", "כרטיסים מ%s ל%s" % (e(FROM_HE[frm]), e(d["name"])), "משווים בין כל דרכי ההגעה ומזמינים מראש, עם כרטיס בטלפון.", twelvego(frm, to), "12Go"))
    if slug in AIRPORT:
        K.append(kit("הסעה מהשדה", "נהג מחכה עם שלט", "מחיר קבוע מראש עד דלת המלון, בלי מיקוח במונית בשדה.", klook_airport(AIRPORT[slug]), "Klook"))
    if slug in KIWI:
        K.append(kit("הסעה מהשדה", "הסעה פרטית או מיניוואן", "השוואה נוספת למשפחות ולקבוצות עם הרבה מזוודות.", kiwitaxi(slug), "Kiwitaxi"))
    if slug in CARS:
        K.append(kit("רכב שכור", "השכרת רכב" + (" בצ'יאנג מאי" if slug == "pai" else ""), ("לדרך ההררית לפאי, נוח יותר ברכב מאשר במיניוואן. " if slug == "pai" else "") + "משווים חברות מקומיות מדורגות עם ביטוח מלא. צריך רישיון נהיגה בינלאומי, ונוהגים בצד שמאל.", cars(slug), "Localrent"))
    if slug in BIKES:
        K.append(kit("להתנייד בעצמכם", "השכרת קטנוע", "מזמינים מראש מחברה מדורגת, עם קסדה וביטוח. רק עם רישיון אופנוע בתוקף.", bikes(slug), "BikesBooking"))
    if YESIM:
        K.append(kit("אינטרנט", "eSIM לתאילנד", "מפעילים עוד בארץ ונוחתים עם אינטרנט, בלי לחפש כרטיס SIM בשדה.", YESIM, "Yesim"))
    getting += '<h3 style="margin-top:18px">להזמין את הדרך</h3><div class="kitgrid">' + "".join(K) + "</div>"
    if slug in CARS or slug in BIKES:
        getting += '<p class="small" style="margin-top:10px"><a class="ic ic-car" href="%s/blog/car-scooter-rental-thailand/">%s</a></p>' % (BASE, e(L3("לפני ששוכרים: רישיון, מחירים ונהיגה בצד שמאל", "Before you rent: licence, prices and driving on the left", "Avant de louer : permis, prix et conduite à gauche")))
    getting += fly_search("BKK", APT.get(slug, "HKT") if slug != "bangkok" else "HKT")

    mik = f'<p class="note" style="margin-top:12px"><b>מקווה:</b> {ltr(e(d["mikveh"]))}</p>' if d.get("mikveh") else ""
    israelis = attractions(d)
    israelis += f'<p class="small" style="margin-top:14px">רוצים עוד רעיונות? <a class="ic ic-tours" href="{e(klook_city(d["en"]))}" {SP}>כל הסיורים והפעילויות ב{e(d["name"])} ב-<bdi>Klook</bdi></a>. לפני שמזמינים בודקים אם הארוחה כלולה, ומבקשים להחליף אותה או מביאים אוכל כשר.</p>'
    tu = transfer_url(slug)
    side_kit = '<div class="card qfacts skitcard"><h3>להזמין את הדרך</h3><ul class="skit">'
    side_kit += f'<li><a class="ic ic-flight" {fly_attr(FLY[slug][0])} {SP}>{e(FLY[slug][1])}</a></li>'
    if tu: side_kit += f'<li><a class="ic ic-transfer" href="{e(tu)}" {SP}>הסעה מהשדה למלון</a></li>'
    if slug in CARS: side_kit += f'<li><a class="ic ic-car" href="{e(cars(slug))}" {SP}>השכרת רכב</a></li>'
    if YESIM: side_kit += f'<li><a class="ic ic-esim" href="{e(YESIM)}" {SP}>eSIM לתאילנד</a></li>'
    side_kit += '</ul></div>'
    guide_cta = f"""<div class="accent gcta"><span class="eyebrow">המדריך שלי</span><h2>{e(d['name'])} בחוברת PDF</h2><p>זמני שבת לתאריכים שלכם, כל המקומות הכשרים וקודי QR להזמנה.</p><a class="btn pri" href="{BASE}/my-guide/?d={slug}">להכין את המדריך</a></div>"""
    facts = f"""<div class="card qfacts"><h3>בקצרה</h3><dl>
<div><dt>אזור</dt><dd>{reg['name']}</dd></div>
<div><dt>עונה מומלצת</dt><dd>{reg['season'].replace('עונה מומלצת: ', '')}</dd></div>
<div><dt>אוכל בתעודה</dt><dd>{nfc or ('דרך חב״ד' if isch else 'אין באתר')}{(' (' + str(nm) + ' מהדרין)') if nm else ''}{(' + ' + str(nvf) + ' בבדיקה') if nvf else ''}</dd></div>
<div><dt>מקווה</dt><dd>{'יש, בתיאום מראש' if d.get('mikveh') else 'אין ביעד'}</dd></div>
</dl></div>"""
    body = f"""<div class="wrap">
<div class="apphead"><a class="iconbtn" href="{BASE}/" aria-label="חזרה לדף הבית">{icon('back')}</a><span class="muted">{reg['name']}</span><a class="iconbtn" href="{BASE}/my-guide/?d={slug}" aria-label="הוספה למדריך שלי">{icon('heart')}</a></div>
<nav class="crumbs" aria-label="פירורי לחם"><a href="{BASE}/">בית</a><span>/</span><a href="{BASE}/#r-{d['region']}">{reg['name']}</a><span>/</span><b>{e(d['name'])}</b></nav>
<section class="dhero">
<img src="{e(thumb(d['img']['u'], 960))}" srcset="{e(thumb(d['img']['u'], 480))} 480w, {e(thumb(d['img']['u'], 720))} 720w, {e(thumb(d['img']['u'], 960))} 960w" sizes="100vw" alt="{e(d['img']['alt'])}" fetchpriority="high" decoding="async">
<div class="dcap"><span class="rpill" style="--rc:{reg['color']}">{reg['name']}</span><h1>{e(d['name'])} כשר {YEAR} <span dir="ltr">{e(d['en'])}</span></h1><p>{e(d['tagline'])}</p>
<div class="dstats">{('<span><b>%d</b> %s</span>' % (nfc, 'מקום אוכל בתעודה' if nfc == 1 else 'מקומות אוכל בתעודה')) if nfc else ''}{('<span><b>%d</b> בבדיקה</span>' % nvf) if nvf else ''}<span><b>{len(ch)}</b> {'בתי כנסת' if len(ch) != 1 else JL}</span>{('<span><b>%d</b> %s</span>' % (len(hotels), 'מלון ליד' if len(hotels) == 1 else 'מלונות ליד')) if hotels else ''}</div></div>
{credit(d['img'])}
</section>
{land_block(slug)}
<nav class="tabs" aria-label="בעמוד הזה">
<a class="chip" href="#about">על המקום</a><a class="chip" href="#chabad">{JS}</a><a class="chip" href="#food">אוכל כשר</a><a class="chip" href="#shops">חנויות</a><a class="chip" href="#shabbat">שבת</a><a class="chip" href="#hotels">לינה</a><a class="chip" href="#todo">אטרקציות</a><a class="chip" href="#getting">הגעה</a><a class="chip" href="#faq">שאלות</a>
</nav>
<div class="dlayout">
<div class="dmain">
<section class="sec" id="about"><h2>על המקום</h2><p class="lead2">{e(d['intro'])}</p>
<div class="note" style="margin-top:12px"><b>מתי לנסוע:</b> {e(G['season'])}</div>
<div class="wx" data-wx="{d['lat']},{d['lon']}"><div class="wxtop"><div class="wxclock"><span class="eyebrow">{e(L3("עכשיו ב%s" % d["name"], "Now in %s" % d["en"], "En ce moment à %s" % d["en"]))}</span><b data-thclock>--:--</b><span class="small muted">{e(L3("שעון תאילנד", "Thailand time", "Heure de Thaïlande"))}</span></div><div class="wxnow"><span class="wxi"></span><b class="wxt">--°</b><span class="wxd small"></span></div></div><div class="wxdays"></div><p class="wxsrc">{e(L3("תחזית: Open-Meteo", "Forecast: Open-Meteo", "Prévisions : Open-Meteo"))}</p></div>
</section>
<section class="sec" id="chabad"><h2>{e(q_ch)}</h2>{qa(e(a_ch), btn_near)}{chabad_html}{osm}
<h2 style="margin-top:26px">{e(q_sh)}</h2>{qa(e(a_sh), btn_sh)}</section>
<section class="sec" id="food"><h2>{e(q_food)}</h2>{qa(e(a_food))}
{'<p class="sub">כל מקום מסומן ברמת הכשרות שלו. <a href="' + BASE + '/kashrut/">מה ההבדל בין הרמות?</a></p>' if food else ''}
{food_html}{rest_links}
<div class="panel" style="margin-top:14px"><h3 style="font-size:18px">אוכל כשר מעבר למסעדות</h3><p style="margin:6px 0 0">{e(G['food'])}</p></div>
{upd_html}{exp_btn}</section>
<section class="sec" id="shops">{ill("shop", "פינת מכולת כשרה עם מדפים, חלה, יין ונרות שבת", "ill sec-ill")}<h2>{e(L3("איפה קונים מוצרים כשרים ב%s?" % X, "Where to buy kosher products in %s?" % XE, "Où acheter des produits casher à %s ?" % XE))}</h2>
<p class="sub">איפה קונים מוצרים כשרים לבישול, לטיולים ולשבת. במכולות של חב״ד הכול כשר, בסופרים הרגילים בודקים סמל כשרות מוכר על כל מוצר. <a href="https://www.thaikashrut.com/" {EXT}>רשימת המוצרים הכשרים של ועד הכשרות בתאילנד</a></p>
{shops_html}</section>
<section class="sec only-m" id="shabbat">{shabbat_card(d)}{mik}</section>
<section class="sec" id="hotels">{ill("hotel", "מרפסת מלון עם מזוודה פתוחה ושביל קצר לבית עם שולחנות ערוכים", "ill sec-ill")}<h2>{e(q_hot)}</h2>{qa(e(a_hot), btn_near) if a_hot else ''}<p class="sub">באיזה אזור לישון, ואז המלונות עצמם, מסודרים לפי מרחק ההליכה {JM}. כל כפתור פותח את עמוד המלון עצמו.</p>
<div class="areas">{areas_html}</div>
{hotels_html}{hotel_more(ch, d)}{hotels_link(d)}{support()}</section>
<section class="sec" id="todo"><h2>{e(q_todo)}</h2>{btn_todo}<p class="sub">מה ישראלים אוהבים לעשות כאן. הסיורים המאורגנים כמעט תמיד כוללים ארוחה לא כשרה, ולכן בכל אטרקציה יש טיפ.</p>{attr_teaser(d) if (slug in APAGES and not APAGES[slug].get('draft')) else ''}{('<div class="tr-only" data-tro="1">' + israelis + klook_widget(d) + '</div><!--/tro-->') if (slug in APAGES and not APAGES[slug].get('draft')) else israelis + klook_widget(d)}</section>
<section class="sec" id="getting">{ill("transport", "טוק-טוק, סירת לונגטייל ורכבת בין עצי דקל", "ill sec-ill")}<h2>{e(q_get)}</h2>{getting}<h3 style="margin-top:18px">בתוך {e(d['name'])}</h3><p>{e(G['around'])}</p></section>
{reads_html}{cont_html}
<section class="sec" id="faq"><h2>שאלות נפוצות על {e(d['name'])} הכשרה</h2>{faq_html(FQ)}{faq_more}</section>
<p class="small muted he-only" lang="en" dir="ltr" style="text-align:left;margin-top:28px">Kosher {e(d['en'])}: {JE}, {'kosher restaurants with their certification level, ' if food else ''}Shabbat times and hotels within walking distance of {JE2}. Verified {UPD}.</p>
<div class="sec only-m">{guide_cta}</div>
<p class="small muted" style="margin-top:24px">נבדק לאחרונה: {UPD_HE}</p>
</div>
<aside class="daside">
<div class="sticky">{shabbat_card(d).replace('id="shabbat"', '')}{mik}{facts}{side_kit}{guide_cta}</div>
</aside>
</div>
</div>"""

    ld = [{
        "@context": "https://schema.org", "@type": "TouristDestination", "name": d["name"], "alternateName": d["en"],
        "description": d["tagline"], "url": URL + "/d/%s/" % slug, "image": d["img"]["u"],
        "geo": {"@type": "GeoCoordinates", "latitude": lat, "longitude": lon},
        "containedInPlace": {"@type": "Country", "name": "Thailand"},
    }, {
        "@context": "https://schema.org", "@type": "ItemList", "name": "מקומות כשרים ב" + d["name"],
        "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {
            "@type": "Restaurant", "name": f["name"], "servesCuisine": ["Kosher", f["kind"]],
            "address": {"@type": "PostalAddress", "streetAddress": f["addr"], "addressLocality": d["en"], "addressCountry": "TH"},
            **({"telephone": f["phone"]} if f.get("phone") else {})}} for i, f in enumerate(food)]
        + [{"@type": "ListItem", "position": len(food) + i + 1, "item": {
            "@type": "PlaceOfWorship", "name": c["name"], **({"geo": {"@type": "GeoCoordinates", "latitude": c["lat"], "longitude": c["lon"]}} if c.get("lat") else {}),
            "address": {"@type": "PostalAddress", "streetAddress": c["addr"], "addressLocality": d["en"], "addressCountry": "TH"},
            **({"telephone": c["phone"]} if c.get("phone") else {})}} for i, c in enumerate(ch)]
        + [{"@type": "ListItem", "position": len(food) + len(ch) + i + 1, "item": {
            "@type": "GroceryStore", "name": f["name"], "description": f["kind"],
            "address": {"@type": "PostalAddress", "streetAddress": f["addr"], "addressLocality": d["en"], "addressCountry": "TH"},
            **({"telephone": f["phone"]} if f.get("phone") else {})}} for i, f in enumerate(shops)],
    }, {
        "@context": "https://schema.org", "@type": "ItemList", "name": "מלונות ליד " + JW + " ב" + d["name"],
        "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {
            "@type": "LodgingBusiness", "name": h["name"], "description": h["info"] + (" " + HCONF[h["booking_slug"]]["card"][0] if h["booking_slug"] in HCONF else ""),
            "address": {"@type": "PostalAddress", "addressLocality": d["en"], "addressCountry": "TH"},
            **({"geo": {"@type": "GeoCoordinates", "latitude": h["lat"], "longitude": h["lon"]}} if h.get("lat") else {}),
            "url": booking_hotel(h["booking_slug"])}} for i, h in enumerate(hotels)],
    }, faq_ld(FQ), breadcrumb([("בית", ""), (reg["name"], "#r-" + d["region"]), (d["name"], "d/%s/" % slug)])]
    nfood = ("מקום אחד בתעודה" if nfc == 1 else "%d מקומות בתעודה" % nfc)
    desc = ("אוכל כשר ב%s: %s, %s עם רמת הכשרות, זמני שבת, איפה לישון ליד %s ושאלות נפוצות." % (d["name"], JW, nfood, JW)) if nfc else ("%s כשר: %s, סעודות שבת, זמני שבת, איפה לישון ליד %s ושאלות נפוצות." % (d["name"], JW, JW))
    _k = "%s <0>%s</0>" % (d["name"], d["en"])
    REG("%s כשר {n0} <0>%s</0>" % (d["name"], d["en"]), *[(("Kosher " + _TBL[L].get(_k, "%s <0>%s</0>" % (d["en"], d["en"]))) if L == "en" else (_TBL[L].get(_k, "%s <0>%s</0>" % (d["en"], d["en"])).replace(" <0>", " casher <0>", 1))).replace(" <0>", " {n0} <0>", 1) for L in ("en", "fr")])
    JSE = {"חב״ד": ("Chabad", "Beth Habad"), "בית הלל": ("Hillel House", "Maison Hillel"), "בית כנסת": ("synagogue", "synagogue")}[JS]
    ttl = L3(("%s ב%s ואוכל כשר %d: מסעדות ומלונות | KohSher" % (("בית " + JS) if JS == "חב״ד" else JS, d["name"], YEAR)) if JS != "בית כנסת" else ("%s כשר %d: %s, מסעדות ומלונות | KohSher" % (d["name"], YEAR, JS)), "Kosher %s %d: %s, restaurants and hotels | KohSher" % (d["en"], YEAR, JSE[0]), "Restaurants casher (cacher) à %s %d : %s, hôtels | KohSher" % (d["en"], YEAR, JSE[1])) if (food or isch) else L3("%s כשר %d: %s, שבת ומלונות | KohSher" % (d["name"], YEAR, JS), "Kosher %s %d: %s, Shabbat and hotels | KohSher" % (d["en"], YEAR, JSE[0]), "%s casher %d : %s, Chabbat et hôtels | KohSher" % (d["en"], YEAR, JSE[1]))
    write("d/" + slug, page("d/%s/" % slug, ttl[:-len(" | KohSher")], desc, body, active="", jsonld=ld, og_img=d["img"]["u"]))

def breadcrumb(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": URL + "/" + u} for i, (n, u) in enumerate(items)]}

# ---------- home ----------
def dcard(d):
    n = len([x for x in by_dest("food", d["slug"]) if x.get("level") != "verify"]) + len(by_dest("chabad", d["slug"]))
    reg = REGIONS[d["region"]]
    return f"""<a class="dcard" href="{BASE}/d/{d['slug']}/"><div class="ph"><img src="{e(thumb(d['img']['u'], 500))}" alt="{e(d['img']['alt'])}" loading="lazy"><span class="badge">{n} מקומות כשרים</span></div>
<small style="color:{reg['color']}">{reg['name']}</small><b>{e(d['name'])}</b></a>"""

def pop(d):
    return f"""<a class="popi" href="{BASE}/d/{d['slug']}/"><img src="{e(thumb(d['img']['u'], 250))}" alt="" loading="lazy"><span>{e(d['name'])}</span></a>"""

def rec(d):
    nf = len(by_dest("food", d["slug"])); nc = len(by_dest("chabad", d["slug"])); nh = len(by_dest("hotels", d["slug"]))
    nm = sum(1 for f in by_dest("food", d["slug"]) if f["level"] == "mehadrin")
    reg = REGIONS[d["region"]]
    return f"""<a class="rcard" href="{BASE}/d/{d['slug']}/"><div class="ph"><img src="{e(thumb(d['img']['u'], 500))}" alt="{e(d['img']['alt'])}" loading="lazy"><span class="hb">{icon('heart', 18)}</span></div>
<b>{e(d['name'])}</b><small>{reg['name']} · {nc} חב״ד · {nh} מלונות ליד</small>
<div class="rrow"><span>מקומות אוכל <strong>{nf}</strong></span><span class="rb">{icon('star', 12)} {nm} מהדרין</span></div></a>"""

SEASON_M = {"north": [11, 12, 1, 2], "central": [11, 12, 1, 2, 3], "gulf": [1, 2, 3, 4, 5, 6, 7, 8, 9], "andaman": [11, 12, 1, 2, 3, 4]}

def dest_tile(d):
    nf = len(by_dest("food", d["slug"])); nc = len(by_dest("chabad", d["slug"])); nh = len(by_dest("hotels", d["slug"]))
    reg = REGIONS[d["region"]]
    _c = by_dest("chabad", d["slug"]); _isch = any("חב״ד" in c["name"] for c in _c)
    stats = ('<span>%s</span>' % ("מקום אוכל אחד" if nf == 1 else "%d מקומות אוכל" % nf)) if nf else ('<span>אוכל דרך חב״ד</span>' if _isch else '')
    stats += '<span>%s</span>' % (("בית חב״ד" if _isch else ("מרכז יהודי" if d["slug"] == "krabi" else "בית כנסת")) if nc == 1 else "%d בתי כנסת" % nc)
    if nh: stats += '<span>%s</span>' % ("מלון אחד ליד" if nh == 1 else "%d מלונות ליד" % nh)
    _nm = sum(1 for f in by_dest("food", d["slug"]) if f["level"] == "mehadrin") + (1 if _isch else 0)
    _tags = "r-%s %s %s" % (d["region"], "meh" if _nm else "", " ".join("m%d" % m for m in SEASON_M[d["region"]]))
    return f"""<a class="tile" data-tags="{_tags}" href="{BASE}/d/{d['slug']}/"><div class="ph"><img src="{e(thumb(d['img']['u'], 500))}" alt="{e(d['img']['alt'])}" loading="lazy"><span class="rpill" style="--rc:{reg['color']}">{reg['name']}</span></div>
<div class="tb"><b>{e(d['name'])}</b><small>{e(d['tagline'])}</small><div class="ts">{stats}</div></div></a>"""

def dest_filter():
    MON = ["ינואר", "פברואר", "מרץ", "אפריל", "מאי", "יוני", "יולי", "אוגוסט", "ספטמבר", "אוקטובר", "נובמבר", "דצמבר"]
    MON_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
    MON_FR = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
    nmeh = sum(1 for d in DESTS if sum(1 for f in by_dest("food", d["slug"]) if f["level"] == "mehadrin") or any("חב״ד" in c["name"] for c in by_dest("chabad", d["slug"])))
    c = '<div class="dfilt"><div class="chips" data-chips="#dtiles" role="toolbar" aria-label="%s">' % L3("סינון יעדים", "Filter destinations", "Filtrer les destinations")
    c += '<button class="chip" data-f="all" aria-pressed="true">%s</button>' % L3("כל היעדים", "All destinations", "Toutes les destinations")
    c += '<button class="chip" data-f="meh" aria-pressed="false">%s</button>' % L3("עם אוכל מהדרין", "With mehadrin food", "Avec repas mehadrin")
    c += "".join('<button class="chip" data-f="r-%s" aria-pressed="false">%s</button>' % (r, REGIONS[r]["name"]) for r in REGION_ORDER)
    c += '</div><label class="monsel">%s <select data-month="#dtiles"><option value="">%s</option>' % (L3("מתי נוסעים?", "When are you going?", "Quand partez-vous ?"), L3("כל השנה", "Any time", "Toute l'année"))
    c += "".join('<option value="m%d">%s</option>' % (i + 1, L3(MON[i], MON_EN[i], MON_FR[i].capitalize())) for i in range(12))
    c += '</select></label></div>'
    return c

def home():
    tot_food = len([x for x in P["food"] if x.get("level") != "verify"]); tot_verify = len(P["food"]) - tot_food; tot_ch = len(P["chabad"]); tot_h = len(P["hotels"])
    regions = ""
    for r in REGION_ORDER:
        R = REGIONS[r]
        pills = "".join('<a href="%s/d/%s/">%s</a>' % (BASE, d["slug"], e(d["name"])) for d in DESTS if d["region"] == r)
        regions += f"""<div class="rcard2" id="r-{r}" style="--rc:{R['color']}"><h3>{R['name']}</h3><p>{R['blurb']}</p><p class="season">{R['season']}</p></div>"""
    try:
        posts = [p for p in load_posts() if p["status"] == "published"][:3]
    except Exception:
        posts = []
    blog_sec = ""
    if posts:
        blog_sec = f"""<section class="sec he-only"><div class="sh"><h2>מהבלוג</h2><a href="{BASE}/blog/">לכל הכתבות</a></div><div class="plist">{''.join(post_card(p) for p in posts)}</div></section>"""
    HFAQ = [
        ("יש אוכל כשר בתאילנד?", "כן. יש בתי חב״ד בבנגקוק, קוסמוי, פוקט, צ'יאנג מאי, קופנגן ופאי, ומסעדות בתעודת כשרות בעיקר בבנגקוק, קוסמוי ופוקט. באתר מופיעים %d מקומות אוכל בתעודה, כל אחד עם רמת הכשרות שלו." % tot_food),
        ("מה ההבדל בין כשרות חב״ד לאיגוד הרבנים בתאילנד?", "ועד הכשרות של חב״ד תאילנד משגיח ברמת מהדרין, עם חלב ישראל ובשר חלק. איגוד הרבנים הוא גוף כשרות ישראלי פרטי שמקל בחלב נכרי. אנחנו מסמנים כל מקום, ואתם מחליטים."),
        ("איפה הכי קל לשמור כשרות בתאילנד?", "בבנגקוק ובקוסמוי, שבהן יש את ההיצע הכשר הגדול ביותר, ואחריהן פוקט. בפאי, בקופנגן ובצ'יאנג מאי האוכל הכשר עובר בעיקר דרך בית חב״ד."),
        ("איך עושים שבת בתאילנד?", "בכל יעד עם בית חב״ד יש סעודות שבת בהרשמה מראש, בדרך כלל עד יום חמישי. כדאי לישון במרחק הליכה, ולכן המלונות באתר מסודרים לפי המרחק מבית חב״ד."),
        ("כמה זמן ישראלים יכולים לשהות בתאילנד בלי ויזה?", "מ-15 בספטמבר 2026: 30 יום בפטור מוויזה, ו-TDAC (כרטיס נחיתה דיגיטלי) חובה לפני ההגעה."),
        ("איפה כדאי לישון בתאילנד אם שומרים שבת?", "במלון במרחק הליכה מבית חב״ד. בפטאיה, שאין בה בית חב״ד, יש בית כנסת ספרדי במלון Shilat Avenue (לשעבר Centara Life Avenue)."),
    ]
    regchips = "".join('<a href="#r-%s">%s</a>' % (r, REGIONS[r]["name"]) for r in REGION_ORDER)
    body = f"""<div class="wrap">
<div class="kf-slot"><section class="kf" id="kf" aria-label="{e(L3('KohSher - המדריך למטייל ששומר כשרות', 'KohSher - the guide for kosher travellers', 'KohSher - le guide du voyageur casher'))}" data-base="{BASE}" data-food="{tot_food}" data-samui="{sum(1 for f in P['food'] if f['dest'] == 'koh-samui')}" data-fonts="{BASE}/assets/fonts/" data-wide="{BASE}/assets/film/film-wide.mp4?v={FILM_V}" data-tall="{BASE}/assets/film/film-tall.mp4?v={FILM_V}">
<div class="kf-pic"><picture><source media="{FILM_TALL}" srcset="{FILM('boat-m540.webp')} 540w, {FILM('boat-m720.webp')} 720w" sizes="92vw"><img src="{FILM('boat-1100.webp')}" srcset="{FILM('boat-1100.webp')} 1100w, {FILM('boat-1600.webp')} 1600w" sizes="(max-width:1140px) 96vw, 1088px" alt="{e(L3('סירת לונגטייל על חוף בתאילנד עם הלוגו של KohSher', 'A longtail boat on a Thai beach with the KohSher logo', 'Un bateau longtail sur une plage thaïlandaise avec le logo KohSher'))}" fetchpriority="high" decoding="async"></picture>
<video muted playsinline preload="none" aria-hidden="true" tabindex="-1"></video><div id="kfc"></div><div class="kf-ui"><button type="button" id="kfp"></button><button type="button" id="kff"></button><div class="kf-bar" aria-hidden="true"><i></i></div></div></div>
<div class="kf-txt">
<h1>{e(L3("כשר בתאילנד %d, בלי לחפש איפה לאכול." % YEAR, "Kosher Thailand %d, without hunting for food." % YEAR, "La Thaïlande casher %d, sans chercher où manger." % YEAR))}</h1>
<p>{e(L3("כל מה שצריך כדי לאכול כשר בתאילנד: בתי חב״ד, מסעדות בתעודה עם רמת הכשרות של כל אחת, זמני שבת ומלונות במרחק הליכה. שמונה יעדים, מידע שנבדק.", "Everything you need to eat kosher in Thailand: Chabad Houses, certified restaurants with each one's kashrut level, Shabbat times and hotels within walking distance. Eight destinations, checked information.", "Tout pour manger casher en Thaïlande : Beth Habad, restaurants certifiés avec le niveau de cacherout de chacun, horaires de Chabbat et hôtels à distance de marche. Huit destinations, des informations vérifiées."))}</p>
<form class="search" id="searchform" data-base="{BASE}" role="search"><label for="q">{icon('search')}</label><input id="q" placeholder="לאן? קוסמוי, פאי..." autocomplete="off" list="destlist"><button class="btn pri">חיפוש</button></form>
<div class="quick">{regchips}</div>
</div></section></div>
<nav class="entries" aria-label="{e(L3('כניסות מהירות', 'Quick links', 'Accès rapides'))}">
<a href="{BASE}/blog/kosher-restaurants-thailand/"><b>{tot_food}</b><span>{e(L3('מסעדות כשרות', 'Kosher restaurants', 'Restaurants casher'))}</span><small>{e(L3('עם רמת הכשרות', 'with kashrut level', 'avec niveau de cacheroute'))}</small></a>
<a href="{BASE}/blog/chabad-houses-thailand/"><b>{tot_ch}</b><span>{e(L3('בתי חב״ד', 'Chabad houses', 'Maisons Habad'))}</span><small>{e(L3('וקהילות', 'and communities', 'et communautés'))}</small></a>
<a href="{BASE}/shabbat/"><b>{icon('candle', 26)}</b><span>{e(L3('שבת בתאילנד', 'Shabbat in Thailand', 'Chabbat en Thaïlande'))}</span><small>{e(L3('זמני כניסה ויציאה', 'candle lighting and havdalah', 'entrée et sortie'))}</small></a>
<a href="{BASE}/hotels/"><b>{tot_h}</b><span>{e(L3('מלונות ליד חב״ד', 'Hotels near Chabad', 'Hôtels près de Habad'))}</span><small>{e(L3('במרחק הליכה', 'within walking distance', 'à distance de marche'))}</small></a>
</nav>
<datalist id="destlist">{''.join('<option value="%s">' % e(d['name']) for d in DESTS)}</datalist>
<div class="trust"><span class="upd">עודכן {UPD_HE}</span><span class="thtime">{e(L3("השעה בתאילנד", "Time in Thailand", "Heure en Thaïlande"))} <b data-thclock>--:--</b></span></div>
<div class="fr-only" data-fr="home"></div>

<section class="sec" id="destinations"><div class="sh"><div><h2>לאן נוסעים</h2><p class="sub">כל יעד עם בית חב״ד, אוכל כשר, שבת ומלונות קרובים</p></div></div>
{dest_filter()}<div class="tiles" id="dtiles">{''.join(dest_tile(d) for d in DESTS)}</div>
<p class="small muted" id="dnone" hidden>{e(L3("אין יעד שמתאים לסינון הזה.", "No destination matches this filter.", "Aucune destination ne correspond à ce filtre."))}</p>
<p class="he-only alinks"><b>דפי אטרקציות:</b> {" · ".join('<a href="%s/d/%s/attractions/">%s</a>' % (BASE, d["slug"], e(d["name"])) for d in DESTS if d["slug"] in APAGES and not APAGES[d["slug"]].get("draft"))}</p></section>

<section class="sec" id="near"><h2>{e(L3("מסעדות כשרות קרוב אליכם בתאילנד", "Kosher restaurants near me in Thailand", "Restaurants casher près de moi en Thaïlande"))}</h2>
<p>{e(L3("כבר בתאילנד ומחפשים מסעדה כשרה קרובה? לכל יעד יש רשימה של המקומות בתעודה, עם רמת הכשרות, שעות פתיחה וטלפון:", "Already in Thailand and looking for a kosher restaurant nearby? Each destination has a list of certified places, with the kashrut level, opening hours and phone:", "Déjà en Thaïlande et à la recherche d'un restaurant casher à proximité ? Chaque destination a sa liste d'adresses certifiées, avec le niveau de cacherout, les horaires et le téléphone :"))}</p>
<ul><li><a href="{BASE}/blog/kosher-restaurants-bangkok/">{e(L3("מסעדות כשרות בבנגקוק", "Kosher restaurants in Bangkok", "Restaurants casher à Bangkok"))}</a></li><li><a href="{BASE}/blog/kosher-restaurants-phuket/">{e(L3("מסעדות כשרות בפוקט", "Kosher restaurants in Phuket", "Restaurants casher à Phuket"))}</a></li><li><a href="{BASE}/blog/kosher-restaurants-koh-samui/">{e(L3("מסעדות כשרות בקוסמוי", "Kosher restaurants in Koh Samui", "Restaurants casher à Koh Samui"))}</a></li><li><a href="{BASE}/blog/kosher-restaurants-thailand/">{e(L3("מסעדות כשרות בכל תאילנד, לפי יעד", "Kosher restaurants across Thailand, by destination", "Restaurants casher dans toute la Thaïlande, par destination"))}</a></li></ul>
<p>{e(L3("נוסעים לכמה יעדים? המדריך האישי מרכז בחוברת אחת את כל המקומות הכשרים בדרך.", "Visiting several places? The personal guide puts every kosher spot on your route in one booklet.", "Plusieurs étapes ? Le guide personnel réunit dans un livret toutes les adresses casher de votre itinéraire."))} <a href="{BASE}/my-guide/">{e(L3("להכין את המדריך האישי", "Make your personal guide", "Préparer votre guide personnel"))}</a></p>
</section>

<section class="sec mapsec" id="map">
<div class="card mapcard"><div class="sh"><div><h2>ארבעה אזורים, ארבע עונות</h2><p class="sub">לכל אזור עונה אחרת. מסלול טוב מתחיל בשאלה מתי נוסעים.</p></div></div>{map_block()}</div>
<div class="rgrid">{regions}</div>
</section>

<section class="sec split">
<div class="card">{ill("food", "", "ill card-ill")}<span class="eyebrow">איך לקרוא את הסימונים</span><h2>שתי רמות כשרות בתאילנד</h2>
<p class="sub">רוב המקומות מושגחים על ידי אחד משני גופים, והם לא אותו דבר. אנחנו מסמנים כל מקום, ואתם מחליטים.</p>
<div class="item"><div class="row"><h3>ועד הכשרות של חב״ד</h3>{lvl_badge('mehadrin')}</div><p>הגוף של שלוחי חב״ד בתאילנד. חלב ישראל, בשר חלק.</p></div>
<div class="item"><div class="row"><h3>איגוד הרבנים</h3>{lvl_badge('igud')}</div><p>גוף כשרות ישראלי פרטי. מקל בחלב נכרי.</p></div>
<a class="more" href="{BASE}/kashrut/">ההסבר המלא על הרמות ←</a></div>
<div class="accent gcta"><span class="eyebrow">המדריך שלי</span><h2>המסלול שלכם, בחוברת PDF אחת</h2>
<p>בוחרים יעדים ותאריכים ומקבלים חוברת עם זמני שבת וחגים לימים שלכם, כל המקומות הכשרים בדרך, וקודי QR להזמנת המלונות.</p>
<a class="btn pri" href="{BASE}/my-guide/">להכין את המדריך</a></div>
</section>

<section class="sec" id="trip"><div class="sh"><div><h2>להזמין את הטיול</h2><p class="sub">טיסה, הסעה מהשדה ואינטרנט - כל מה שצריך לפני שנוחתים. את המלונות ליד חב״ד תמצאו בעמוד של כל יעד.</p></div></div>
{home_bar()}
</section>

<section class="sec split">
{shabbat_card(next(d for d in DESTS if d['slug']=='bangkok'))}
<div class="stack">
<a class="card linkcard" href="{BASE}/info/"><span class="eyebrow">לפני שטסים</span><h3>ויזה: 30 יום, לא 60</h3><p>מ-15 בספטמבר 2026 ישראלים מקבלים בכניסה 30 יום בלי ויזה, ו-TDAC חובה לפני הטיסה.</p><span class="more">כל מה שצריך לדעת ←</span></a>
<a class="card linkcard" href="{BASE}/etiquette/">{ill("wai", "", "ill card-ill")}<span class="eyebrow">להיות אורחים טובים</span><h3>כללי התנהגות בתאילנד</h3><p>מקדשים, בית המלוכה, ראש ורגליים, מיקוח וטבע. מה מקובל ומה פוגע, בלי הטפות.</p><span class="more">לכללים ←</span></a>
<a class="card linkcard" href="{BASE}/join/"><span class="eyebrow">לבעלי מקומות ולשלוחים</span><h3>הרישום באתר חינם</h3><p>מסעדה בתעודה, בית חב״ד או מלון קרוב? הוסיפו או עדכנו פרטים. כל פנייה נבדקת לפני פרסום.</p><span class="more">להוספת מקום ←</span></a>
</div>
</section>
{blog_sec}
{home_index()}
<section class="sec" id="faq"><h2>שאלות נפוצות על טיול כשר בתאילנד</h2>{faq_html(HFAQ)}</section>
</div>"""
    ld = [faq_ld(HFAQ), {
        "@context": "https://schema.org", "@type": "WebSite", "name": CFG["site_name"], "alternateName": CFG["site_name_en"],
        "url": URL + "/", "inLanguage": "he",
        "description": "מדריך לאוכל כשר, בתי חב״ד, זמני שבת ומלונות ליד חב״ד בתאילנד",
    }, {
        "@context": "https://schema.org", "@type": "Organization", "name": CFG["site_name"], "alternateName": ["KohSher", "קוהשר", "Kosher Thailand", "תאילנד כשרה"],
        "url": URL + "/", "logo": URL + "/assets/logo-full.png", "email": CFG.get("contact_email"),
        "description": "מדריך עצמאי למטייל ששומר כשרות בתאילנד: בתי חב״ד, מסעדות בתעודה, זמני שבת ומלונות ליד חב״ד.",
        "areaServed": {"@type": "Country", "name": "Thailand"}, "knowsLanguage": ["he", "en"]
    }, {
        "@context": "https://schema.org", "@type": "ItemList", "name": "יעדים כשרים בתאילנד",
        "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": URL + "/d/%s/" % d["slug"], "name": d["name"] + " כשר"} for i, d in enumerate(DESTS)]
    }]
    _t = L3("כשר בתאילנד %d: חב״ד, מסעדות כשרות, שבת ומלונות" % YEAR, "Kosher Thailand %d: Chabad, kosher restaurants, Shabbat and hotels" % YEAR, "Thaïlande casher (kasher) %d : Beth Habad, restaurants, Chabbat et hôtels" % YEAR)
    L3(_t + " | KohSher", AUTO[_t][0] + " | KohSher", AUTO[_t][1] + " | KohSher")
    write("", page("", _t, "המדריך למטייל הכשר בתאילנד: כל בתי חב״ד, %d מסעדות בתעודה עם רמת הכשרות, זמני שבת, ומלונות במרחק הליכה מחב״ד בבנגקוק, קוסמוי, פוקט, צ'יאנג מאי ועוד." % tot_food, body, jsonld=ld, extra_head=('<link rel="preload" as="image" fetchpriority="high" media="%s" imagesrcset="%s 540w, %s 720w" imagesizes="92vw"><link rel="preload" as="image" fetchpriority="high" media="not all and %s" imagesrcset="%s 1100w, %s 1600w" imagesizes="(max-width:1140px) 96vw, 1088px"><script defer src="%s/assets/film.js?v=%s"></script>\n' % (FILM_TALL, FILM('boat-m540.webp'), FILM('boat-m720.webp'), FILM_TALL, FILM('boat-1100.webp'), FILM('boat-1600.webp'), BASE, FILM_V))))

# ---------- static content pages ----------
def kashrut():
    body = f"""<div class="wrap prose">
{ill("food", "שקשוקה, חומוס, פיתות וסלט לצד קארי ירוק תאילנדי ומנגו", "ill hero-ill")}
<div class="eyebrow" style="margin-top:10px">רמות כשרות</div><h1 style="font-size:40px">{L3("כשרות בתאילנד: מה אומר כל סימון", "Kashrut in Thailand: what each label means", "Cacherout en Thaïlande : ce que signifie chaque label")}</h1>
<p style="font-size:19px">בתאילנד פועלים כמה גופי כשרות, ולא כולם מחזיקים באותה רמה. אנחנו לא פוסקים ולא ממליצים על רמה. אנחנו מסמנים כל מקום לפי מי שמשגיח עליו, כדי שתוכלו להחליט בעצמכם.</p>
<h2>{lvl_badge('mehadrin')} ועד הכשרות של חב״ד תאילנד</h2>
<p>מקומות בהשגחת ועד הכשרות של חב״ד תאילנד (Thai Kashrut Services), בראשות הרב יוסף חיים קנטור, ובהשגחת שלוחי חב״ד המקומיים. חלב ישראל, בשר חלק, משגיח בשטח. זו הרמה שמקובלת על רוב שומרי הכשרות המחמירים.</p>
<h2>{lvl_badge('igud')} איגוד הרבנים</h2>
<p>איגוד הרבנים הוא גוף כשרות ישראלי פרטי שמשגיח על חלק גדול מהמסעדות הישראליות בתאילנד. ההבדל המרכזי: האיגוד מקל בחלב נכרי (חלב ללא השגחה על החליבה). מי שמקפיד על חלב ישראל צריך לשים לב במיוחד במקומות חלביים.</p>
<p><a href="{BASE}/blog/kosher-milk-thailand/">{e(L3("חלב כשר בתאילנד: איפה קונים חלב ומוצרי חלב בהשגחה", "Kosher milk in Thailand: where to buy supervised milk and dairy", "Lait casher en Thaïlande : où acheter du lait et des produits laitiers surveillés"))}</a></p>
<h2><span class="lvl none">ללא תעודה</span> מסעדות ישראליות בלי השגחה</h2>
<p>מסעדה עם תפריט בעברית ושקשוקה היא לא מסעדה כשרה. לפני שמזמינים מבקשים לראות תעודה בתוקף, עם שם המקום ותאריך.</p>
<h2>אוכל בלי מסעדה</h2>
<ul>
<li><b>פירות:</b> פירות טריים שלמים מותרים. פירות חתוכים בדוכן - לפי הנחיית חב״ד תאילנד, בהתאם לכלי החיתוך.</li>
<li><b>מוצרים ארוזים:</b> ברשתות הסופר יש מוצרים עם סמל כשרות בינלאומי. ועד הכשרות של חב״ד תאילנד מפרסם <a href="https://www.thaikashrut.com/category/kosher-product-list.html" target="_blank" rel="noopener">רשימת מוצרים כשרים בתאילנד</a>, מחולקת לקטגוריות.</li>
<li><b>טיסות פנימיות:</b> אפשר לבקש ארוחה כשרה מראש ברוב החברות, לפחות 48 שעות לפני.</li>
<li><b>משלוחים:</b> בבנגקוק, קוסמוי ופוקט בתי חב״ד ומסעדות בתעודה שולחים למלון.</li>
</ul>
<p class="muted" style="font-size:14px">אנחנו לא גוף כשרות. המידע כאן לא מחליף בירור אישי ושאלת רב.</p>
<h2>{e(L3("לישון קרוב לאוכל הכשר", "Stay close to the kosher food", "Dormir près de la nourriture casher"))}</h2>
<p>{e(L3("הדרך הכי פשוטה לאכול כשר בתאילנד היא לבחור מלון במרחק הליכה מבית חב״ד. בכל עמוד יש כתובת, טלפון, סעודות שבת ומלונות קרובים:", "The easiest way to eat kosher in Thailand is to stay within walking distance of a Chabad House. Each page has the address, phone, Shabbat meals and nearby hotels:", "Le plus simple pour manger casher en Thaïlande est de dormir à distance de marche d'un Beth Habad. Chaque page donne l'adresse, le téléphone, les repas de Chabbat et les hôtels proches :"))}</p>
<ul>{"".join('<li><a href="%s/chabad/%s/">%s</a></li>' % (BASE, c["slug"], e(c["name"] if dname(c["dest"])["name"] in c["name"] else c["name"] + ", " + dname(c["dest"])["name"])) for c in P["chabad"])}</ul>
<div class="kitgrid">{kit("הסעה מהשדה", e(L3("נהג מחכה עם שלט", "A driver waiting with a sign", "Un chauffeur vous attend avec une pancarte")), e(L3("מחיר קבוע מראש עד דלת המלון, בלי מיקוח במונית בשדה.", "A fixed price to your hotel door, no haggling for a taxi at the airport.", "Un prix fixé d'avance jusqu'à votre hôtel, sans négocier un taxi à l'aéroport.")), transfer_url("bangkok"), "Kiwitaxi" if "kiwitaxi" in transfer_url("bangkok") else "Klook")}{kit("אינטרנט", e(L3("eSIM לתאילנד", "eSIM for Thailand", "eSIM pour la Thaïlande")), e(L3("מפעילים עוד בארץ ונוחתים עם אינטרנט, כדי למצוא מיד את המסעדה הכשרה הקרובה.", "Activate it before you fly and land with data, to find the nearest kosher restaurant right away.", "Activez-la avant le départ et atterrissez connecté, pour trouver tout de suite le restaurant casher le plus proche.")), YESIM, "Yesim") if YESIM else ""}</div>
<p class="muted" style="font-size:13px">{e(L3("חלק מהקישורים הם קישורי שותפים, ואנחנו עשויים לקבל עמלה בלי תוספת מחיר עבורכם.", "Some links are affiliate links; we may earn a commission at no extra cost to you.", "Certains liens sont affiliés ; nous pouvons recevoir une commission sans surcoût pour vous."))}</p>
</div>"""
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": "מה ההבדל בין כשרות חב״ד לאיגוד הרבנים בתאילנד?",
         "acceptedAnswer": {"@type": "Answer", "text": "ועד הכשרות של חב״ד תאילנד משגיח ברמת מהדרין עם חלב ישראל. איגוד הרבנים הוא גוף ישראלי פרטי שמקל בחלב נכרי."}},
        {"@type": "Question", "name": "האם מסעדה ישראלית בתאילנד היא מסעדה כשרה?",
         "acceptedAnswer": {"@type": "Answer", "text": "לא בהכרח. מסעדה ישראלית בלי תעודת כשרות בתוקף איננה כשרה. מבקשים לראות תעודה."}}]}
    write("kashrut", page("kashrut/", YT("רמות כשרות בתאילנד: חב״ד, איגוד הרבנים ומה ביניהם"), L3("כשרות בתאילנד: ההבדל בין כשרות מהדרין של ועד הכשרות חב״ד תאילנד לבין איגוד הרבנים, ואיך מסתדרים עם אוכל בלי מסעדה.", "Kashrut in Thailand: the difference between the mehadrin kashrut of the Chabad Thailand committee and Igud HaRabanim, and how to manage food without a restaurant.", "Cacherout en Thaïlande : la différence entre la cacherout mehadrin du comité Habad Thaïlande et Igoud HaRabanim, et comment manger sans restaurant."), body, active="", jsonld=[faq]))

def ill(name, alt, cls="ill"):
    """איור בסגנון האתר (צבעי מים, רקע שקוף)."""
    from PIL import Image
    w, h = Image.open(os.path.join(ROOT, "src/illus/ill-%s.webp" % name)).size
    return '<figure class="%s"><img src="%s/assets/illus/ill-%s.webp?v=%s" width="%d" height="%d" alt="%s" loading="lazy" decoding="async"></figure>' % (cls, BASE, name, ASSET_V, w, h, e(alt))

def info():
    content = open(os.path.join(ROOT, "content/info.html"), encoding="utf-8").read()
    content = re.sub(r"\{ILL:([a-z]+):([^}]+)\}", lambda m: ill(m.group(1), m.group(2)), content)
    content = re.sub(r"\{KLOOK:([^}]+)\}", lambda m: e(tp("klook", "https://www.klook.com/en-US/search/result/?query=" + quote_plus(m.group(1)))), content)
    content = content.replace("{UPD_HE}", UPD_HE).replace("{BASE}", BASE).replace("{YESIM}", e(YESIM)).replace("{FLY_TLV}", fly_attr("TLV-BKK-r")).replace("{FLY_HKT}", fly_attr("BKK-HKT")).replace("{KIWI_BKK}", e(kiwitaxi("bangkok"))).replace("{BIKES_HKT}", e(bikes("phuket"))).replace("{TWELVEGO}", e(twelvego())).replace("{FLYSEARCH}", fly_search())
    qs = [
        ("כמה זמן ישראלים יכולים לשהות בתאילנד בלי ויזה?", "מ-15 בספטמבר 2026: עד 30 יום בפטור מוויזה. בדרך כלל אפשר להאריך פעם אחת במשרד ההגירה, או להוציא ויזת תייר מראש באתר ה-e-Visa."),
        ("מה זה TDAC והאם הוא עולה כסף?", "כרטיס נחיתה דיגיטלי שחובה למלא מאז 1 במאי 2025, עד שלושה ימים לפני ההגעה. הוא חינם באתר הרשמי tdac.immigration.go.th. אתרים שגובים כסף הם מתווכים."),
        ("יש טיסות ישירות מישראל לפוקט?", "לפי דיווחים מנובמבר 2026, גורמי הביטחון הנחו לא להפעיל טיסות שכר בחכירה לפוקט, וארקיע סוגרת את הקו מינואר 2027. לבנגקוק ממשיכות טיסות ישירות, ומשם טיסה פנימית לפוקט."),
        ("מותר להביא וייפ לתאילנד?", "לא. סיגריות אלקטרוניות אסורות בתאילנד להחזקה, לשימוש ולהכנסה, והאכיפה כוללת קנסות כבדים."),
        ("קנאביס חוקי בתאילנד?", "מאז 2025 פרחי קנאביס מותרים רק במרשם רפואי מרופא מורשה בתאילנד. בלי מרשם החזקה אסורה, ועישון בפומבי גורר קנס."),
        ("איך מקבלים החזר מע״מ בתאילנד?", "בחנויות VAT Refund, מעל 2,000 באט לחנות ביום ו-5,000 באט בסך הכול, ויציאה מהמדינה תוך 60 יום. בשדה מציגים את המוצרים לפני הצ'ק אין."),
        ("מה מביאים מהארץ כמטייל כשר?", "יין לקידוש ונרות, סכין וקרש קטנים, חטיפים בהכשר מוכר לימי טיול, שעון שבת ומתאם חשמל. ביעדים הגדולים השאר נמצא במינימרקטים של בתי חב״ד."),
        ("אילו טלפונים חשובים בתאילנד?", "משטרת תיירים 1155, משטרה 191, אמבולנס 1669, כיבוי 199. חמ״ל המל״ל: 02-6667444. בכל יעד בית חב״ד עוזר גם בחירום."),
    ]
    sources = [
        ("TAT: כללי הפטור החדשים מ-15.9.2026", "https://www.tatnews.org/2026/09/thailand-introduces-new-30-day-and-15-day-visa-exemption-rules-from-15-september/"),
        ("Thailand Digital Arrival Card - האתר הרשמי", "https://tdac.immigration.go.th"),
        ("ynet: ארקיע סוגרת את הקו לפוקט (15.11.2026)", "https://www.ynet.co.il/vacation/flights/article/hj00tnywcze"),
        ("Malay Mail: כללי הפאוור בנק בטיסות בתאילנד", "https://www.malaymail.com/news/world/2026/06/06/thailand-finally-adopts-icao-power-bank-rules-after-airline-fire-scares/222761"),
        ("Thaiger: קנאביס בתאילנד 2026 - רק במרשם", "https://thethaiger.com/guides/cannabis/cannabis-thailand-2026-medical-rules"),
        ("TAT: סיגריות אלקטרוניות אסורות בתאילנד", "https://www.tatnews.org/2017/09/electronic-cigarettes-are-illegal-in-thailand/"),
        ("Euronews: דחיית אגרת הכניסה לתיירים", "https://www.euronews.com/2025/07/15/thailand-delays-tourist-entry-fee-until-2026-as-arrivals-dip-and-economy-falters"),
        ("Trip.com: החזר מע״מ בתאילנד", "https://www.trip.com/guide/info/thailand-tax-refund.html"),
        ("שגרירות ישראל בתאילנד", "https://new.embassies.gov.il/thailand/en/contacts"),
    ]
    src = "".join('<li><a href="%s" %s>%s</a></li>' % (e(u), EXT, e(t)) for t, u in sources)
    body = f"""<div class="wrap prose pbody info">
<div class="eyebrow" style="margin-top:10px">מידע למטייל</div><h1 style="font-size:40px">המדריך המעשי לתאילנד למטייל הישראלי</h1>
<p style="font-size:19px">כל מה שצריך לסדר לפני הטיסה ובזמן הטיול: ויזה וכניסה, טיסות, ביטחון, כסף, תחבורה, בריאות, חוקים שאסור לפספס, ומה שחשוב במיוחד למי ששומר כשרות ושבת.</p>
<p class="muted">נבדק ועודכן ב-{UPD_HE}. כללים משתנים, ולכן כדאי לבדוק שוב במקורות שבסוף העמוד סמוך לטיסה.</p>
{content}
<h2 id="faq">שאלות נפוצות</h2>{faq_html(qs)}
<h2 id="sources">מקורות</h2><ul class="sources">{src}</ul>
</div>"""
    write("info", page("info/", YT("מידע למטייל בתאילנד: ויזה, TDAC, טיסות, כסף וחוקים"), "המדריך המעשי לתאילנד לישראלים: פטור ויזה ל-30 יום, TDAC, טיסות ישירות, ביטחון, כסף ועמלות, תחבורה, בריאות, וייפ וקנאביס, ציוד כשר ושבת.", body, active="", jsonld=[faq_ld(qs)]))

def etiquette():
    content = open(os.path.join(ROOT, "content/etiquette.html"), encoding="utf-8").read().replace("{BASE}", BASE)
    content = re.sub(r"\{ILL:([a-z]+):([^}]+)\}", lambda m: ill(m.group(1), m.group(2)) if os.path.exists(os.path.join(ROOT, "src/illus/ill-%s.webp" % m.group(1))) else "", content)
    qs = [
        ("מה חשוב לדעת למי שמבקר במקדש בתאילנד?", "לא כולם נכנסים למקדשים, ושומרי מצוות רבים נמנעים מכך מסיבות הלכתיות. מי שמבקר מכסה כתפיים וברכיים, חולץ נעליים בכניסה, לא מטפס ולא נשען על פסלי בודהה ולא מפנה אליהם את הרגליים. נשים לא נוגעות בנזירים."),
        ("מה אסור להגיד על המלך בתאילנד?", "פגיעה בכבוד בית המלוכה היא עבירה פלילית בתאילנד. לא מתבדחים על המלך, גם לא ברשתות, ולא דורכים על שטרות ומטבעות, שיש עליהם את דמותו."),
        ("איך אומרים תודה בתאית?", "קופ קון קא (אישה) או קופ קון קראפ (גבר)."),
        ("מתמקחים בתאילנד?", "בשווקים כן, עם חיוך ובמידה. בחנויות עם מחיר מודבק ובמסעדות לא מתמקחים."),
    ]
    body = f"""<div class="wrap prose pbody info">
<div class="eyebrow" style="margin-top:10px">להיות אורחים טובים</div><h1 style="font-size:40px">כללי התנהגות בתאילנד</h1>
{content}
<h2 id="faq">שאלות נפוצות</h2>{faq_html(qs)}
</div>"""
    write("etiquette", page("etiquette/", YT("כללי התנהגות בתאילנד: להיות אורחים טובים"), "מה מקובל בתאילנד ומה פוגע: מקדשים, בית המלוכה, ראש ורגליים, מיקוח, ים וטבע. מדריך קצר וידידותי למטייל הישראלי.", body, active="", jsonld=[faq_ld(qs)]))

SFAQ = []
def shabbat():
    global SFAQ
    SFAQ = [(L3("מתי נכנסת השבת בתאילנד?", "When does Shabbat start in Thailand?", "Quand commence le Chabbat en Thaïlande ?"),
             L3("תאילנד קרובה לקו המשווה, ולכן השבת נכנסת בערך בין 17:40 ל-18:40 לאורך כל השנה, לפי היעד והעונה. הזמנים המדויקים מופיעים בעמוד לכל יעד.", "Thailand is close to the equator, so Shabbat starts roughly between 17:40 and 18:40 all year, depending on destination and season. Exact times are on this page for each destination.", "La Thaïlande est proche de l'équateur : le Chabbat commence environ entre 17h40 et 18h40 toute l'année, selon la destination et la saison. Les horaires exacts figurent sur cette page pour chaque destination.")),
            (L3("איך נרשמים לסעודת שבת בבית חב״ד?", "How do you sign up for a Shabbat meal at Chabad?", "Comment s'inscrire au repas de Chabbat au Beth Habad ?"),
             L3("שולחים הודעת וואטסאפ לבית חב״ד של היעד עד יום חמישי, עם מספר הסועדים. בחגים ובשבתות עמוסות ההרשמה נסגרת מוקדם יותר.", "Send a WhatsApp message to the local Chabad House by Thursday with the number of guests. For holidays and busy Shabbatot, registration closes earlier.", "Envoyez un message WhatsApp au Beth Habad local avant jeudi avec le nombre de personnes. Pour les fêtes et les Chabbats chargés, les inscriptions ferment plus tôt.")),
            (L3("איפה לישון כדי ללכת ברגל לבית חב״ד בשבת?", "Where should I stay to walk to Chabad on Shabbat?", "Où dormir pour aller à pied au Beth Habad le Chabbat ?"),
             L3("בעמוד של כל יעד יש רשימת מלונות שמדדנו את מרחק ההליכה שלהם מבית חב״ד, וכפתור לחיפוש כל המלונות עד קילומטר.", "Each destination page lists hotels with their measured walking distance from Chabad, plus a button to search every hotel within a kilometer.", "Chaque page de destination liste les hôtels avec leur distance à pied mesurée jusqu'au Beth Habad, et un bouton pour chercher tous les hôtels à moins d'un kilomètre.")),
            (L3("יש מקווה בתאילנד?", "Is there a mikveh in Thailand?", "Y a-t-il un mikvé en Thaïlande ?"),
             L3("כן. יש מקוואות בבתי חב״ד בבנגקוק, בקוסמוי, בפוקט ובצ'יאנג מאי, בתיאום מראש.", "Yes. There are mikvaot at the Chabad Houses in Bangkok, Koh Samui, Phuket and Chiang Mai, by appointment.", "Oui. Il y a des mikvés dans les Beth Habad de Bangkok, Koh Samui, Phuket et Chiang Mai, sur rendez-vous."))]
    DD = {d["slug"]: d for d in DESTS}
    LIVE = [("koh-samui", "out", L3("מתי יוצא שבת בקוסמוי?", "When does Shabbat end on Koh Samui?", "Quand se termine le Chabbat à Koh Samui ?"),
             L3("השבוע השבת בקוסמוי יוצאת ב-", "This week Shabbat on Koh Samui ends at ", "Cette semaine, le Chabbat à Koh Samui se termine à "),
             L3("לאורך השנה צאת השבת בקוסמוי נעה בערך בין 18:30 ל-19:20. נרות מדליקים השבוע ב-", "Through the year, Shabbat on Koh Samui ends roughly between 18:30 and 19:20. Candle lighting this week is at ", "Au fil de l'année, le Chabbat à Koh Samui se termine entre 18h30 et 19h20 environ. Allumage des bougies cette semaine à "),
             L3("צאת השבת בקוסמוי נעה לאורך השנה בערך בין 18:30 ל-19:20, לפי העונה. הזמן המדויק של השבוע הקרוב מופיע בעמוד זמני השבת.", "Shabbat on Koh Samui ends roughly between 18:30 and 19:20 through the year, depending on the season. This week's exact time is on the Shabbat times page.", "À Koh Samui, le Chabbat se termine entre 18h30 et 19h20 environ selon la saison. L'heure exacte de cette semaine est sur la page des horaires.")),
            ("bangkok", "in", L3("מתי נכנסת שבת בבנגקוק?", "When does Shabbat start in Bangkok?", "Quand commence le Chabbat à Bangkok ?"),
             L3("השבוע השבת בבנגקוק נכנסת ב-", "This week Shabbat in Bangkok starts at ", "Cette semaine, le Chabbat à Bangkok commence à "),
             L3("לאורך השנה כניסת השבת בבנגקוק נעה בערך בין 17:30 ל-18:30. צאת השבת השבוע ב-", "Through the year, Shabbat in Bangkok starts roughly between 17:30 and 18:30. Shabbat ends this week at ", "Au fil de l'année, le Chabbat à Bangkok commence entre 17h30 et 18h30 environ. Fin du Chabbat cette semaine à "),
             L3("כניסת השבת בבנגקוק נעה לאורך השנה בערך בין 17:30 ל-18:30, לפי העונה. הזמן המדויק של השבוע הקרוב מופיע בעמוד זמני השבת.", "Shabbat in Bangkok starts roughly between 17:30 and 18:30 through the year, depending on the season. This week's exact time is on the Shabbat times page.", "À Bangkok, le Chabbat commence entre 17h30 et 18h30 environ selon la saison. L'heure exacte de cette semaine est sur la page des horaires."))]
    REG("השבוע השבת בקוסמוי יוצאת ב-<0>--:--</0>. לאורך השנה צאת השבת בקוסמוי נעה בערך בין {n0}:{n1} ל-{n2}:{n3}. נרות מדליקים השבוע ב-<2>--:--</2>. <4></4>",
        "This week Shabbat on Koh Samui ends at <0>--:--</0>. Through the year, Shabbat on Koh Samui ends roughly between {n0}:{n1} and {n2}:{n3}. Candle lighting this week is at <2>--:--</2>. <4></4>",
        "Cette semaine, le Chabbat à Koh Samui se termine à <0>--:--</0>. Au fil de l'année, le Chabbat à Koh Samui se termine entre {n0}h{n1} et {n2}h{n3} environ. Allumage des bougies cette semaine à <2>--:--</2>. <4></4>")
    REG("השבוע השבת בבנגקוק נכנסת ב-<0>--:--</0>. לאורך השנה כניסת השבת בבנגקוק נעה בערך בין {n0}:{n1} ל-{n2}:{n3}. צאת השבת השבוע ב-<2>--:--</2>. <4></4>",
        "This week Shabbat in Bangkok starts at <0>--:--</0>. Through the year, Shabbat in Bangkok starts roughly between {n0}:{n1} and {n2}:{n3}. Shabbat ends this week at <2>--:--</2>. <4></4>",
        "Cette semaine, le Chabbat à Bangkok commence à <0>--:--</0>. Au fil de l'année, le Chabbat à Bangkok commence entre {n0}h{n1} et {n2}h{n3} environ. Fin du Chabbat cette semaine à <2>--:--</2>. <4></4>")
    live_faq = '<div class="faq">'
    for sl, which, q, a1, a2, a_static in LIVE:
        dd = DD.get(sl)
        if not dd: continue
        first, second = ("sh-out", "sh-in") if which == "out" else ("sh-in", "sh-out")
        live_faq += f'<details open><summary>{e(q)}</summary><p data-shabbat="{dd["lat"]},{dd["lon"]}">{e(a1)}<b class="{first}">--:--</b>. {e(a2)}<b class="{second}">--:--</b>. <span class="sh-par" hidden></span></p></details>'
        SFAQ.append((q, a_static))
    live_faq += '</div>'
    cards = ""
    for d in DESTS:
        ch = by_dest("chabad", d["slug"])
        reg = ""
        if ch and ch[0].get("phone"):
            w = wa(ch[0]["phone"])
            reg = '<a class="walink" href="%s" %s>%s הרשמה לשבת בוואטסאפ</a>' % (wa_link(ch[0]["phone"], WA_HELLO + ". אשמח להירשם לסעודת שבת. מספר סועדים: "), EXT, WA_ICON) if w else '<a dir="ltr" href="%s">%s</a>' % (tel(ch[0]["phone"]), e(ch[0]["phone"]))
        cards += f"""<article class="item" data-shabbat="{d['lat']},{d['lon']}"><div class="row"><h3><a href="{BASE}/d/{d['slug']}/#shabbat">{e(d['name'])}</a></h3>
<span class="meta">נרות <b class="sh-in">--:--</b> · צאת <b class="sh-out">--:--</b></span></div>
<p class="sh-par muted" style="font-size:13px"></p><p>{e(d['shabbat'])}</p><div class="links">{reg}</div></article>"""
    body = f"""<div class="wrap prose">
{ill("shabbat", "שולחן שבת עם נרות, חלה וגביע מול מפרץ טרופי בשקיעה", "ill hero-ill")}
<div class="eyebrow" style="margin-top:10px">שבת וחגים</div><h1 style="font-size:40px">שבת בתאילנד</h1>
<p style="font-size:19px">זמני השבת הקרובה בכל יעד, ואיפה עושים סעודות. ההרשמה לסעודות נסגרת בדרך כלל ביום חמישי, ובחגים מוקדם יותר.</p>
<h2>{e(L3("זמני שבת לפי יעד", "Shabbat times by destination", "Horaires du Chabbat par destination"))}</h2>
{cards}
{hotels_link()}
<h2>חגים</h2>
<p>בפסח, ראש השנה וסוכות בתי חב״ד בתאילנד מארחים סדרים וסעודות לאלפי מטיילים. ההרשמה נפתחת שבועות מראש, דרך בית חב״ד של היעד. במדריך האישי מופיעים החגים שנופלים בתאריכים שלכם.</p>
<a class="btn pri" href="{BASE}/my-guide/">להכין מדריך עם זמני שבת לתאריכים שלי</a>
<h2>{e(L3("שאלות נפוצות על שבת בתאילנד", "Shabbat in Thailand: FAQ", "Chabbat en Thaïlande : questions fréquentes"))}</h2>{live_faq}{faq_html(SFAQ[:-2])}
</div>"""
    write("shabbat", page("shabbat/", YT("זמני שבת בתאילנד וסעודות בבתי חב״ד"), "זמני כניסת ויציאת שבת בבנגקוק, קוסמוי, פוקט, צ'יאנג מאי, קופנגן, פאי, קראבי ופטאיה, והרשמה לסעודות שבת בבתי חב״ד.", body, active="shabbat", jsonld=[faq_ld(SFAQ)]))

def nocert():
    body = f"""<div class="wrap prose">
<div class="eyebrow" style="margin-top:10px;color:#7a2a2a">שימו לב</div><h1 style="font-size:40px">מסעדות ישראליות ללא תעודת כשרות</h1>
<div class="note" style="border-right:5px solid #7a2a2a"><p><b>המקומות בעמוד הזה אינם כשרים.</b> הם מגישים אוכל ישראלי, לפעמים בלי חזיר ובלי פירות ים, אבל אין עליהם השגחה. אוכל ישראלי ותפריט בעברית אינם תעודה.</p></div>
<p>למה העמוד קיים? כי ישראלים מגיעים למקומות האלה ושואלים עליהם. עדיף לדעת בבירור מה כשר ומה לא, מאשר לנחש לפי השלט.</p>
<p>הרשימה בבנייה. אנחנו מוסיפים אליה רק מקומות שבדקנו שאין להם תעודה, ומעדכנים כשמקום מקבל השגחה.</p>
<p><a href="{BASE}/join/#report">מכירים מקום כזה? ספרו לנו</a> · <a href="{BASE}/kashrut/">איך לבדוק תעודה</a></p>
</div>"""
    write("no-cert", page("no-cert/", "מסעדות ישראליות בתאילנד ללא תעודת כשרות", "רשימת מסעדות ישראליות בתאילנד שאין להן תעודת כשרות, כדי לדעת בבירור מה כשר ומה לא.", body, active="", extra_head='<meta name="robots" content="noindex,follow">\n'))

def guide():
    checks = "".join('<label><input type="checkbox" name="dest" value="%s"> %s</label>' % (d["slug"], e(d["name"])) for d in DESTS)
    body = f"""<div class="wrap">
<section class="no-print prose" style="max-width:none">
{ill("guide", "חוברת טיול פתוחה עם מפת תאילנד, קודי QR, דרכון ומשקפי שמש", "ill hero-ill")}
<div class="eyebrow" style="margin-top:10px">המדריך שלי</div><h1 style="font-size:40px">החוברת האישית שלכם</h1>
<p style="font-size:19px">בוחרים לאן ומתי. מקבלים חוברת PDF עם זמני שבת וחגים לתאריכים שלכם, בתי חב״ד, כל האוכל הכשר בדרך, וקודי QR להזמנת מלונות. אפשר להדפיס או לשמור בטלפון.</p>
<form class="form panel" id="guideform">
<fieldset><legend>לאן נוסעים?</legend><div class="checks">{checks}</div></fieldset>
<fieldset><legend>מתי?</legend><div class="dates"><label>הגעה<input type="date" name="start"></label><label>חזרה<input type="date" name="end"></label></div></fieldset>
<fieldset><label style="display:flex;gap:10px;align-items:center;font-weight:700"><input type="checkbox" name="meh" style="width:20px;height:20px;accent-color:var(--teak)"> רק מקומות בכשרות מהדרין - חב״ד</label></fieldset>
<button class="btn pri block">להכין את החוברת</button>
</form>
</section>
<div id="bk-actions" class="no-print two" hidden style="margin:16px 0"><button class="btn pri" id="dl">{e(L3("הורדה לנייד - PDF עם קישורים", "Download for phone - PDF with links", "Télécharger pour mobile - PDF avec liens"))}</button><button class="btn sec2" id="pr">{e(L3("גרסה להדפסה - עם קודי QR", "Print version - with QR codes", "Version imprimable - avec QR codes"))}</button></div>
<section id="booklet" aria-live="polite"></section>
</div>"""
    scripts = ('<script src="https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js" defer></script>\n<script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js" defer></script>\n'
               '<script src="https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js"></script>\n'
               '<script src="%s/assets/guide.js?v=%s"></script>\n'
               '<script>(function(){var q=new URLSearchParams(location.search).get("d");if(q){var c=document.querySelector(\'input[name=dest][value="\'+q+\'"]\');if(c)c.checked=true}})();</script>\n') % (BASE, ASSET_V)
    write("my-guide", page("my-guide/", "המדריך שלי: חוברת PDF אישית לטיול כשר בתאילנד", "בוחרים יעדים ותאריכים ומקבלים חוברת PDF עם זמני שבת, בתי חב״ד, מסעדות כשרות וקודי QR למלונות.", body, active="guide", scripts=scripts))

def join():
    jf, rf = CFG["forms"]["join"], CFG["forms"]["report"]
    def btn(u, t):
        return '<a class="btn pri" href="%s" %s>%s</a>' % (e(u), EXT, t) if u else '<span class="btn sec2" aria-disabled="true">הטופס ייפתח בקרוב</span>'
    body = f"""<div class="wrap prose">
{ill("join", "ידיים של שף תולות תעודה ממוסגרת במטבח של מסעדה תאילנדית", "ill hero-ill")}
<div class="eyebrow" style="margin-top:10px">הוספה ועדכון</div><h1 style="font-size:40px">יש לכם מקום כשר בתאילנד?</h1>
<p style="font-size:19px">הרישום באתר חינם, לבתי חב״ד, למסעדות בתעודה ולמלונות שמגישים אוכל כשר או נמצאים במרחק הליכה מחב״ד.</p>
<section class="panel"><h2 style="margin-top:0">הוספת מקום או עדכון פרטים</h2>
<p>שם, כתובת, טלפון, שעות, וצילום של תעודת הכשרות בתוקף. כל פנייה נבדקת לפני פרסום.</p>{btn(jf, 'לטופס ההוספה')}</section>
<section class="panel" id="report" style="margin-top:14px"><h2 style="margin-top:0">ראיתם שמשהו השתנה?</h2>
<p>מקום נסגר, תעודה התחלפה, טלפון לא עונה. ספרו לנו ונעדכן.</p>{btn(rf, 'לדיווח על שינוי')}</section>
<h2>תג "מופיע ב-KohSher"</h2>
<p>בתי חב״ד ומקומות רשומים מוזמנים להציג באתר שלהם קישור לעמוד שלהם אצלנו:</p>
<pre tabindex="0" style="background:var(--card);border:1px solid var(--line);padding:12px;border-radius:var(--r);overflow-x:auto;direction:ltr;text-align:left;font-size:13px">&lt;a href="{URL}/"&gt;<bdi dir="rtl">מופיע ב-KohSher - כל מה שכשר בתאילנד</bdi>&lt;/a&gt;</pre>
</div>"""
    write("join", page("join/", "הוספת מקום כשר בתאילנד", "בתי חב״ד, מסעדות בתעודה ומלונות - הרישום ב-KohSher חינם.", body, active=""))

def about():
    imgs = [d["img"] for d in DESTS] + [dict(a, alt="תמונת סביבה: " + a["name"]) for a in AREAS.values()] + [dict(x["img"], alt=x["name"]) for x in ATTR if x.get("img")]
    cred = "".join('<li><a href="%s" %s>%s</a> · %s · %s</li>' % (e(i["src"]), EXT, e(i["alt"]), e(i["by"]), e(i["lic"])) for i in imgs)
    body = f"""<div class="wrap prose">
<figure class="brandpic"><img src="{BASE}/assets/illus/brand-boat.webp?v={ASSET_V}" width="1200" height="634" alt="{e(L3('סירת לונגטייל על חוף בתאילנד עם הלוגו של KohSher', 'A longtail boat on a Thai beach with the KohSher logo', 'Un bateau longtail sur une plage thaïlandaise avec le logo KohSher'))}" decoding="async"><figcaption>{e(L3('איור שנוצר בבינה מלאכותית', 'AI-generated illustration', "Illustration générée par IA"))}</figcaption></figure>
{ill("chabad", "בית קהילה מזמין ברחוב תאילנדי, עם שולחנות ערוכים לסעודת שבת", "ill hero-ill")}
<div class="eyebrow" style="margin-top:10px">אודות</div><h1 style="font-size:40px">מי אנחנו</h1>
<p style="font-size:19px">KohSher הוא מדריך עצמאי למטיילים ששומרים כשרות. אנחנו לא גוף כשרות, לא בית חב״ד ולא סוכנות נסיעות. אספנו למקום אחד את מה שמטייל צריך: איפה אוכלים, איפה מתפללים, איפה עושים שבת ואיפה ישנים קרוב.</p>
<h2>{e(L3("איך המידע נבדק", "How we check the information", "Comment nous vérifions les informations"))}</h2>
<p>{e(L3("את רמת הכשרות של כל מסעדה וחנות אנחנו בודקים מול הגוף המכשיר עצמו: בית חב״ד המקומי ו-Thai Kashrut Services לרמת מהדרין, ורשימות איגוד הרבנים לרמה הרגילה. כשיש ספק לגבי ההשגחה, המקום לא מופיע באתר.", "We check the kashrut level of every restaurant and shop against the certifying body itself: the local Chabad House and Thai Kashrut Services for Mehadrin, and the Igud HaRabanim lists for the regular level. When there is doubt about the supervision, the place is not listed.", "Nous vérifions le niveau de cacherout de chaque restaurant et de chaque épicerie auprès de l'organisme certificateur lui-même : le Beth Habad local et Thai Kashrut Services pour le niveau Mehadrin, et les listes de l'Igoud HaRabanim pour le niveau standard. En cas de doute sur la surveillance, l'adresse n'est pas publiée."))}</p>
<p>{e(L3("את פרטי בתי חב״ד, השירותים וזמני הפתיחה אנחנו מצליבים עם אתרי בתי חב״ד ועם המקומות עצמם, ואת המיקומים במפה בודקים לפי שם המקום.", "We cross-check Chabad House details, services and opening hours with the Chabad websites and the places themselves, and check map locations by place name.", "Nous recoupons les informations des Beth Habad, leurs services et leurs horaires avec leurs sites et avec les lieux eux-mêmes, et nous vérifions les positions sur la carte d'après le nom du lieu."))}</p>
<p>{e(L3("תאריך הבדיקה האחרונה מופיע בכל עמוד. כשרות היא דבר שמשתנה: מסעדה נסגרת, משגיח מתחלף, תעודה פגה. לכן לפני שאוכלים כדאי לבקש לראות תעודה בתוקף.", "The date of the last check appears on every page. Kashrut changes: a restaurant closes, a mashgiach changes, a certificate expires. So before eating, ask to see a valid certificate.", "La date de la dernière vérification figure sur chaque page. La cacherout évolue : un restaurant ferme, un machguia'h change, un certificat expire. Avant de manger, demandez donc à voir un certificat valide."))} <a href="{BASE}/join/#report">{e(L3("ראיתם שינוי? דווחו לנו ונעדכן", "Spotted a change? Tell us and we'll update", "Vous avez vu un changement ? Signalez-le et nous mettrons à jour"))}</a>.</p>
<h2>{e(L3("איך האתר ממומן", "How the site is funded", "Comment le site est financé"))}</h2>
<p>{e(L3("KohSher חינם למטיילים, ורישום מקום באתר חינם. האתר מתפרנס מקישורי שותפים: כשמזמינים דרכנו מלון, טיסה, אטרקציה, הסעה או eSIM, אנחנו מקבלים עמלה קטנה, בלי תוספת למחיר שלכם. את המלונות אנחנו בוחרים לפי המרחק מבית חב״ד ומהשבת, ואת המסעדות לפי הכשרות, ולא לפי גובה העמלה. העמלות לא משפיעות על סימון רמת הכשרות.", "KohSher is free for travelers, and listing a place is free. The site is funded by affiliate links: when you book a hotel, flight, attraction, transfer or eSIM through us, we earn a small commission at no extra cost to you. We choose hotels by their distance from Chabad and Shabbat, and restaurants by their kashrut, never by the size of the commission. Commissions never affect the kashrut labels.", "KohSher est gratuit pour les voyageurs, et l'inscription d'une adresse est gratuite. Le site vit des liens d'affiliation : quand vous réservez par notre intermédiaire un hôtel, un vol, une activité, un transfert ou une eSIM, nous touchons une petite commission, sans surcoût pour vous. Nous choisissons les hôtels selon leur distance du Beth Habad et le Chabbat, et les restaurants selon leur cacherout, jamais selon le montant de la commission. Les commissions n'influencent jamais les labels de cacherout."))}</p>
<p class="small">{e(L3("שותפי ההזמנות שלנו, חלקם דרך פלטפורמת Travelpayouts:", "Our booking partners, some through the Travelpayouts platform:", "Nos partenaires de réservation, certains via la plateforme Travelpayouts :"))} <bdi dir="ltr">Booking, Klook, Aviasales, Kiwitaxi, BikesBooking, Localrent, Yesim, 12Go</bdi>.</p>{REG("שותפי ההזמנות שלנו, חלקם דרך פלטפורמת Travelpayouts: <0>Booking, Klook, Aviasales, Kiwitaxi, BikesBooking, Localrent, Yesim, {n0}Go</0>.", "Our booking partners, some through the Travelpayouts platform: <0>Booking, Klook, Aviasales, Kiwitaxi, BikesBooking, Localrent, Yesim, {n0}Go</0>.", "Nos partenaires de réservation, certains via la plateforme Travelpayouts : <0>Booking, Klook, Aviasales, Kiwitaxi, BikesBooking, Localrent, Yesim, {n0}Go</0>.") or ""}
{('<p class="small">' + e(L3("לאטרקציות אנחנו עובדים גם עם GetYourGuide, בתוכנית השותפים הישירה שלהם.", "For attractions we also work with GetYourGuide, through their direct partner program.", "Pour les activités, nous travaillons aussi avec GetYourGuide, via leur programme de partenariat direct.")) + '</p>') if GYG_ID else ""}
<h2>קרדיטים לתמונות</h2>
<p>התמונות מוויקישיתוף (Wikimedia Commons), ברישיונות Creative Commons:</p>
<ul style="font-size:14px">{cred}</ul>
<p>זמני שבת: <a href="https://www.hebcal.com" {EXT}>Hebcal</a> (CC BY 4.0). מפות: © OpenStreetMap contributors.</p>
</div>"""
    org = {"@context": "https://schema.org", "@type": "Organization", "@id": URL + "/#org", "name": "KohSher", "alternateName": "Kosher Thailand",
           "url": URL + "/", "logo": URL + "/assets/logo-full.png", "email": CFG.get("contact_email"),
           "description": "Independent guide for kosher-keeping travelers in Thailand: Chabad Houses, certified kosher restaurants with their kashrut level, Shabbat times and hotels within walking distance of Chabad, in Hebrew, English and French.",
           "knowsAbout": ["Kosher food in Thailand", "Chabad Houses in Thailand", "Shabbat in Thailand", "Kashrut certification levels", "Kosher travel", "Thailand travel for Israelis"]}
    ap = {"@context": "https://schema.org", "@type": "AboutPage", "name": "About KohSher", "url": URL + "/about/", "inLanguage": "he",
          "dateModified": UPD, "about": {"@id": URL + "/#org"}, "publisher": {"@id": URL + "/#org"}}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
          {"@type": "ListItem", "position": 1, "name": "KohSher", "item": URL + "/"},
          {"@type": "ListItem", "position": 2, "name": "אודות וגילוי נאות", "item": URL + "/about/"}]}
    write("about", page("about/", "אודות וגילוי נאות", L3("מי עומד מאחורי KohSher, איך נבדק המידע, איך האתר ממומן וקרדיטים לתמונות.", "Who is behind KohSher, how we check the information, how the site is funded, and photo credits.", "Qui est derrière KohSher, comment nous vérifions les informations, comment le site est financé, et crédits photo."), body, active="", jsonld=[org, ap, bc]))


# ---------- legal ----------
MAIL = CFG.get("contact_email", "")
MAILA = '<a href="mailto:%s" dir="ltr">%s</a>' % (MAIL, MAIL)

def accessibility():
    body = f"""<div class="wrap prose legal">
<div class="eyebrow" style="margin-top:10px">נגישות</div><h1 style="font-size:40px">הצהרת נגישות</h1>
<p style="font-size:19px">אנחנו רוצים שכל מטייל, כולל אנשים עם מוגבלות, יוכל להשתמש ב-KohSher בקלות ובעצמאות. השקענו בהנגשת האתר ואנחנו ממשיכים לשפר אותו.</p>
<h2>רמת הנגישות</h2>
<p>האתר הותאם לדרישות תקנות שוויון זכויות לאנשים עם מוגבלות (התאמות נגישות לשירות), התשע״ג-2013, ולתקן הישראלי ת״י 5568 המבוסס על הנחיות WCAG 2.0 ברמה AA.</p>
<p>{e(L3("מעבר לדרישת התקן, האתר נבדק גם מול הגרסאות העדכניות של ההנחיות, WCAG 2.1 ו-WCAG 2.2, ברמה AA. זה הרף שעליו מבוסס גם חוק הנגישות האירופי (EAA).", "Beyond the standard's requirement, the site was also tested against the latest versions of the guidelines, WCAG 2.1 and WCAG 2.2, at level AA. This is also the benchmark behind the European Accessibility Act (EAA).", "Au-delà de l'exigence de la norme, le site a aussi été testé selon les versions les plus récentes des règles, WCAG 2.1 et WCAG 2.2, niveau AA. C'est aussi la référence de l'Acte européen sur l'accessibilité (EAA)."))}</p>
<h2>מה עשינו באתר</h2>
<ul>
<li>מבנה עמודים עם כותרות מסודרות, אזורי ניווט מסומנים וקישור "דילוג לתוכן" בתחילת כל עמוד.</li>
<li>ניווט מלא במקלדת, עם סימון בולט של הרכיב שבפוקוס.</li>
<li>טקסט חלופי לתמונות, ותוויות ברורות לכפתורים, לשדות ולקישורים, כולל שם המלון בכל כפתור הזמנה.</li>
<li>תמיכה בקוראי מסך, וכיוון קריאה מימין לשמאל עם סימון נכון של מספרי טלפון באנגלית.</li>
<li>ניגודיות צבעים מספקת וטקסט שאפשר להגדיל בדפדפן עד 200% בלי לאבד תוכן.</li>
<li>האתר מותאם לטלפונים, לטאבלטים ולמחשבים.</li>
<li>כיבוד הגדרת "הפחתת תנועה" של מערכת ההפעלה.</li>
{"<li>%s</li>" % e(L3("העוזר החכם (צ'אט) נפתח רק בלחיצה, ובמחשב נשאר פתוח במעבר דף עד שסוגרים אותו. הוא מופעל במלואו במקלדת, נסגר במקש Escape, והתשובות מוקראות בקורא מסך.", "The assistant (chat) opens only when you click it, and on a computer it stays open as you change pages until you close it. It works fully with the keyboard, closes with the Escape key, and its answers are announced by screen readers.", "L'assistant (chat) ne s'ouvre que lorsque vous cliquez dessus et, sur ordinateur, reste ouvert d'une page à l'autre jusqu'à ce que vous le fermiez. Il s'utilise entièrement au clavier, se ferme avec la touche Échap, et ses réponses sont annoncées par les lecteurs d'écran.")) if CHAT.get("on") else ""}
<li>{e(L3("הסרט בעמוד הבית מושתק, המידע בו מופיע ככיתוב, ואפשר לעצור אותו בכל רגע. הוא לא מתנגן לבד בטלפון או כשמופעלת הגדרת הפחתת תנועה, וכל המידע שבו מופיע גם בעמודי האתר.", "The film on the home page is silent, its information appears as on-screen text, and it can be paused at any time. It does not play by itself on phones or when reduced motion is on, and all its information also appears on the site's pages.", "Le film de la page d'accueil est muet, ses informations s'affichent sous forme de texte et il peut être arrêté à tout moment. Il ne se lance pas seul sur téléphone ni lorsque la réduction des animations est activée, et toutes ses informations figurent aussi sur les pages du site."))}</li>
<li>{e(L3("אזורי לחיצה בגודל של 24 פיקסלים לפחות, ו-44 פיקסלים לכפתורים ולקישורים המרכזיים בטלפון, עם מרווח שמונע לחיצה בטעות.", "Tap targets of at least 24 pixels, and 44 pixels for the main buttons and links on phones, with spacing that prevents accidental taps.", "Zones cliquables d'au moins 24 pixels, et de 44 pixels pour les principaux boutons et liens sur téléphone, avec un espacement qui évite les erreurs."))}</li>
<li>{e(L3("תצוגה ברוחב 320 פיקסלים, שווה ערך להגדלה של 400%, בלי גלילה הצידה ובלי לאבד תוכן.", "Display at 320 pixels wide, equivalent to 400% zoom, without horizontal scrolling or loss of content.", "Affichage sur 320 pixels de large, soit un zoom de 400 %, sans défilement horizontal ni perte de contenu."))}</li>

</ul>
<h2>מגבלות ידועות</h2>
<ul>
<li>מפת האזורים בעמוד הבית היא איור. כל היעדים שמופיעים בה זמינים גם כקישורי טקסט ברשימת היעדים ובתפריט.</li>
<li>{e(L3("המפה האינטראקטיבית בכל יעד היא רכיב חזותי. כל המקומות שמופיעים בה מופיעים גם כטקסט באותו עמוד, עם כתובת, טלפון וכפתור ניווט. אתרי ההזמנה, אריחי המפה של OpenStreetMap, תחזית Open-Meteo וזמני השבת מ-Hebcal מגיעים מצדדים שלישיים, ורמת הנגישות שלהם באחריותם.", "The interactive map on each destination page is a visual component. Every place on it also appears as text on the same page, with address, phone and a directions button. Booking sites, OpenStreetMap tiles, the Open-Meteo forecast and Hebcal Shabbat times come from third parties, whose accessibility is their responsibility.", "La carte interactive de chaque destination est un élément visuel. Chaque lieu qui y figure apparaît aussi en texte sur la même page, avec adresse, téléphone et bouton d'itinéraire. Les sites de réservation, les fonds de carte OpenStreetMap, la météo Open-Meteo et les horaires Hebcal proviennent de tiers, responsables de leur propre accessibilité."))}</li>
<li>{e(L3("קובץ ה-PDF לנייד של המדריך האישי נוצר כתמונה בדפדפן ואינו נגיש לקוראי מסך. גרסת ההדפסה בנויה מטקסט, וכל התוכן מופיע גם בעמודי האתר.", "The mobile PDF of My Guide is generated as an image in the browser and is not accessible to screen readers. The print version is built from text, and all the content also appears on the site's pages.", "Le PDF mobile de Mon guide est généré sous forme d'image dans le navigateur et n'est pas accessible aux lecteurs d'écran. La version imprimable est composée de texte, et tout le contenu figure aussi sur les pages du site."))}</li>
</ul>
<h2>{L3("איך נבדק האתר", "How the site was tested", "Comment le site a été testé")}</h2>
<p>{e(L3('האתר נבדק ב-13 בדצמבר 2026 בכלי הבדיקה האוטומטי axe-core לפי WCAG 2.0, 2.1 ו-2.2 ברמות A ו-AA, בכל העמודים ובשלוש השפות, במחשב, בטלפון וברוחב 320 פיקסלים, בלי הפרות. בנוסף נבדקו ניווט במקלדת עם סימון פוקוס נראה, קישור הדילוג לתוכן בכל עמוד, שפת העמוד, אפשרות הגדלה בטלפון והתאמה להגדרת הפחתת תנועה. העוזר החכם נבדק באותו כלי ב-26 בדצמבר 2026, בעמודים לדוגמה בשלוש השפות, בלי הפרות. בדיקה עם קורא מסך מלא על ידי מורשה נגישות עדיין לא בוצעה.', 'On 13 December 2026 the site was tested with the automated tool axe-core against WCAG 2.0, 2.1 and 2.2 levels A and AA, on every page and in all three languages, on desktop, on mobile and at 320 pixels wide, with no violations. Keyboard navigation with a visible focus indicator, the skip link on every page, the page language, pinch-zoom on phones and support for the reduce-motion setting were also checked. The assistant was tested with the same tool on 26 December 2026, on sample pages in all three languages, with no violations. A full screen-reader review by a certified accessibility consultant has not yet been carried out.', "Le 13 décembre 2026, le site a été testé avec l'outil automatique axe-core selon les WCAG 2.0, 2.1 et 2.2 niveaux A et AA, sur toutes les pages et dans les trois langues, sur ordinateur, sur mobile et sur 320 pixels de large, sans aucune non-conformité. La navigation au clavier avec un focus visible, le lien d'évitement sur chaque page, la langue de la page, le zoom sur téléphone et la prise en compte du réglage de réduction des animations ont aussi été vérifiés. L'assistant a été testé avec le même outil le 26 décembre 2026, sur des pages types dans les trois langues, sans aucune non-conformité. Un audit complet avec lecteur d'écran par un expert certifié n'a pas encore été réalisé."))}</p>
<h2>נתקלתם בבעיה?</h2>
<p>אם משהו באתר לא נגיש לכם, נשמח לשמוע ולתקן. כתבו לרכז הנגישות, <a href="{BASE}/site-info/">{e(L3(CFG.get('operator', ''), 'the KohSher team', 'l’équipe KohSher'))}</a>, בכתובת {MAILA}, ופרטו את העמוד, את הבעיה ואת הדפדפן או הטכנולוגיה המסייעת שבה השתמשתם. נחזור אליכם בהקדם.</p>
<p class="muted">הצהרה זו עודכנה ב-{"26.12.2026" if CHAT.get("on") else UPD_HE}.</p>
</div>"""
    write("accessibility", page("accessibility/", "הצהרת נגישות", "הצהרת הנגישות של KohSher: התאמות לפי ת״י 5568 ו-WCAG 2.2 AA, מגבלות ידועות ודרך ליצור קשר עם רכז הנגישות.", body, active=""))

import base64 as _b64
def _obf(he, en, fr):
    """טקסט שנבנה בדפדפן בזמן הטעינה: אנשים רואים אותו, סורקים אוטומטיים לא."""
    enc = lambda t: _b64.b64encode(t.encode("utf-8")).decode()
    return '<span class="obf" data-he="%s" data-en="%s" data-fr="%s">%s</span>' % (enc(he), enc(en), enc(fr), "…")
OBF_JS = "<script>document.querySelectorAll('.obf').forEach(function(s){var l=(document.documentElement.lang||'he').slice(0,2);var v=s.dataset[l]||s.dataset.he;try{v=decodeURIComponent(escape(atob(v)))}catch(x){return}if(s.dataset.tel){var a=document.createElement('a');a.href='tel:'+s.dataset.tel.split('').reverse().join('');a.dir='ltr';a.textContent=v;s.textContent='';s.appendChild(a)}else s.textContent=v})</script>"
OP_ADDR = ("ת.ד. 2356, רמת ישי 3009500, ישראל", "PO Box 2356, Ramat Yishai 3009500, Israel", "BP 2356, 3009500 Ramat Yishai, Israël")

def _reg_legal():
    M = MAIL
    R = [
     (", שפועל מישראל. בכל שאלה או בקשה בנושא פרטיות כתבו ל- <0>%s</0>." % M, ", based in Israel. For any privacy question or request, write to <0>%s</0>." % M, ", établi en Israël. Pour toute question ou demande relative à vos données, écrivez à <0>%s</0>." % M),
     (". קישורי שותפים: ראו", ". Affiliate links: see", ". Liens affiliés : voir"),
     ("<0>נתונים טכניים:</0> האתר מאוחסן ב-GitHub Pages ומוגש דרך Cloudflare. כמו בכל אתר, השרתים שלהם רושמים נתונים טכניים כמו כתובת IP וסוג דפדפן, לצורכי אבטחה ותפעול, לפי המדיניות שלהם. הבסיס: אינטרס לגיטימי באבטחת האתר.",
      "<0>Technical data:</0> The site is hosted on GitHub Pages and served through Cloudflare. As with any website, their servers log technical data such as IP address and browser type for security and operation, under their own policies. Legal basis: legitimate interest in securing the site (GDPR art. 6(1)(f)).",
      "<0>Données techniques :</0> Le site est hébergé sur GitHub Pages et diffusé via Cloudflare. Comme pour tout site, leurs serveurs enregistrent des données techniques comme l'adresse IP et le type de navigateur, pour la sécurité et l'exploitation, selon leurs propres politiques. Base légale : intérêt légitime à sécuriser le site (RGPD art. 6.1.f)."),
     ("<0>סטטיסטיקה אנונימית:</0> כדי להבין אילו עמודים שימושיים, נספרים צפיות בעמודים, לחיצות על כפתורים ולחיצות על קישורים יוצאים, יחד עם סוג המכשיר (נייד או מחשב) ומאיפה הגעתם (למשל גוגל). לא נשמרת כתובת IP, הסטטיסטיקה לא כוללת שום דבר שמקלידים ואין מעקב בין אתרים. הנתונים משמשים רק לסטטיסטיקה של האתר הזה, נשמרים בשרת של Cloudflare עד {n0} חודשים ואז נמחקים. הבסיס: אינטרס לגיטימי במדידת קהל, שפטורה מהסכמה לפי הנחיות הרגולטור הצרפתי (CNIL).",
      "<0>Anonymous statistics:</0> To understand which pages are useful, we count page views, button clicks and clicks on outbound links, together with device type (mobile or desktop) and where you came from (for example Google). No IP address is stored, the statistics include nothing you type and there is no cross-site tracking. The data is used only for this site's statistics, is stored on a Cloudflare server for up to {n0} months and then deleted. Legal basis: legitimate interest in audience measurement (GDPR art. 6(1)(f)), exempt from consent under the French regulator's (CNIL) guidelines.",
      "<0>Mesure d'audience anonyme :</0> Pour savoir quelles pages sont utiles, nous comptons les pages vues, les clics sur les boutons et sur les liens sortants, avec le type d'appareil (mobile ou ordinateur) et la provenance (par exemple Google). Aucune adresse IP n'est conservée, la mesure n'inclut rien de ce que vous tapez et il n'y a aucun suivi entre sites. Les données servent uniquement aux statistiques de ce site, sont conservées sur un serveur Cloudflare {n0} mois au plus puis supprimées. Base légale : intérêt légitime à mesurer l'audience (RGPD art. 6.1.f), exemptée de consentement selon les lignes directrices de la CNIL."),
     ("<0>פנייה במייל או בטופס:</0> אם תכתבו לנו או תמלאו טופס הוספת מקום או דיווח, נקבל את מה שכתבתם, כולל שם ופרטי קשר אם מסרתם. נשתמש בזה רק כדי לטפל בפנייה ולעדכן את האתר. מסירת המידע אינה חובה חוקית, אבל בלעדיה לא נוכל לחזור אליכם. הבסיס: ההסכמה שלכם והאינטרס שלנו לענות לפנייה. נשמר עד שנה מסיום הטיפול.",
      "<0>Emails and forms:</0> If you email us or fill in the add-a-place or report form, we receive what you wrote, including your name and contact details if you gave them. We use it only to handle your message and update the site. Providing it is not a legal obligation, but without it we can't reply. Legal basis: your consent and our legitimate interest in answering you (GDPR art. 6(1)(a) and (f)). Kept for up to one year after we finish handling it.",
      "<0>E-mails et formulaires :</0> Si vous nous écrivez ou remplissez le formulaire d'ajout ou de signalement, nous recevons ce que vous avez écrit, y compris votre nom et vos coordonnées si vous les avez indiqués. Nous les utilisons uniquement pour traiter votre demande et mettre à jour le site. Leur communication n'est pas obligatoire, mais sans elles nous ne pouvons pas vous répondre. Base légale : votre consentement et notre intérêt légitime à vous répondre (RGPD art. 6.1.a et f). Conservation : un an au plus après le traitement de la demande."),
     ("דוא״ל: <0>%s</0>" % M, "Email: <0>%s</0>" % M, "E-mail : <0>%s</0>" % M),
     ("טלפון: <0>…</0>", "Phone: <0>…</0>", "Téléphone : <0>…</0>"),
     ("כתובת למכתבים: <0>…</0>", "Postal address: <0>…</0>", "Adresse postale : <0>…</0>"),
     ("מדיניות הפרטיות של KohSher: בלי הרשמה ובלי עוגיות, סטטיסטיקה אנונימית שאפשר לבטל, מה נשמר בדפדפן, ספקי שירות, קישורי שותפים והזכויות שלכם.", "KohSher privacy policy: no registration and no cookies of our own, anonymous statistics you can switch off, what is stored in your browser, service providers, affiliate links and your rights.", "Politique de confidentialité de KohSher : sans inscription ni cookies propres, mesure d'audience anonyme désactivable, données du navigateur, prestataires, liens affiliés et vos droits."),
    ]
    for he, en, fr in R: REG(he, en, fr)

def site_info():
    _reg_legal()
    # עמוד פרטי מפעיל / Mentions légales - לא לאינדוקס, לא במפת האתר. הכתובת והטלפון נבנים בדפדפן.
    addr = _obf(*OP_ADDR)
    tel = _obf("054-6566591", "+972 54-656-6591", "+972 54 656 65 91").replace('class="obf"', 'class="obf" data-tel="%s"' % "+972546566591"[::-1] + '')
    body = f"""<div class="wrap prose legal">
<h1 style="font-size:36px">{L3("פרטי מפעיל האתר", "Legal notice", "Mentions légales")}</h1>
<h2>{L3("מפעיל האתר ועורך התוכן", "Publisher", "Éditeur du site")}</h2>
<p>{e(L3("KohSher (kohsher.com) הוא פרויקט פרטי שמופעל בישראל על ידי אלירן אשורי. אלירן הוא גם האחראי על התוכן (עורך האתר), על הגנת הפרטיות (בעל השליטה במאגר) ועל הנגישות.", "KohSher (kohsher.com) is a private project operated in Israel by Eliran Ashuri. Eliran is also the director of publication, the data controller and the accessibility contact.", "KohSher (kohsher.com) est un projet privé exploité en Israël par Eliran Ashuri. Eliran Ashuri est également directeur de la publication, responsable du traitement des données et référent accessibilité."))}</p>
<ul>
<li>{e(L3("כתובת למכתבים:", "Postal address:", "Adresse postale :"))} {addr}</li>
<li>{e(L3("טלפון:", "Phone:", "Téléphone :"))} {tel}</li>
<li>{e(L3("דוא״ל:", "Email:", "E-mail :"))} {MAILA}</li>
<li>{e(L3("אחראי על התוכן: אלירן אשורי", "Director of publication: Eliran Ashuri", "Directeur de la publication : Eliran Ashuri"))}</li>
</ul>
<h2>{L3("אחסון", "Hosting", "Hébergement")}</h2>
<p dir="ltr" style="text-align:left">GitHub, Inc. (GitHub Pages), 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, USA · +1 877 448 4820 · github.com</p>
<p dir="ltr" style="text-align:left">Cloudflare, Inc. (CDN), 101 Townsend Street, San Francisco, CA 94107, USA · +1 650 319 8930 · cloudflare.com</p>
<p>{e(L3("פרטיות: ראו", "Privacy: see the", "Données personnelles : voir la"))} <a href="{BASE}/privacy/">{e(L3("מדיניות הפרטיות", "privacy policy", "politique de confidentialité"))}</a>. {e(L3("קישורי שותפים: ראו", "Affiliate links: see", "Liens affiliés : voir"))} <a href="{BASE}/about/">{e(L3("אודות וגילוי נאות", "About and disclosure", "À propos et transparence"))}</a>.</p>
</div>{OBF_JS}"""
    write("site-info", page("site-info/", "פרטי מפעיל האתר", "פרטי מפעיל האתר KohSher.", body, extra_head='<meta name="robots" content="noindex,nofollow">'))

def TRO(x):
    """תוכן לגרסאות התרגום בלבד; יוצא מהעמודים בעברית."""
    return '<div class="tr-only" data-tro="1">' + x + '</div><!--/tro-->'

def chat_privacy(H, P):
    if not CHAT.get("on"): return ""
    def LI(b, he, en, fr):
        REG("<0>%s</0> %s" % (b[0], he), "<0>%s</0> %s" % (b[1], en), "<0>%s</0> %s" % (b[2], fr))
        return "<li><b>%s</b> %s</li>" % (b[0], e(he))
    return (H("העוזר החכם (צ'אט)", "The assistant (chat)", "L'assistant (chat)")
        + P("באתר יש עוזר שמבוסס על בינה מלאכותית. הוא נטען רק אחרי לחיצה על הכפתור, והשימוש בו הוא רשות. השיחה היא עם תוכנה, לא עם אדם, והיא לא נשלחת לשום מקום לפני שכתבתם שאלה. נא לא לכתוב בה פרטים אישיים.",
            "The site has an assistant based on artificial intelligence. It loads only after you click its button, and using it is optional. You are talking to software, not a person, and nothing is sent before you write a question. Please do not write personal details in it.",
            "Le site propose un assistant fondé sur l'intelligence artificielle. Il ne se charge qu'après un clic sur son bouton et son utilisation est facultative. Vous échangez avec un logiciel, pas avec une personne, et rien n'est envoyé avant que vous n'écriviez une question. Merci de ne pas y écrire de données personnelles.")
        + "<ul>"
        + LI(("מה נשלח:", "What is sent:", "Ce qui est envoyé :"), "השאלות והתשובות בשיחה, הדף שבו אתם נמצאים, שפת האתר, ותאריכי הטיול, מספר הנוסעים וגילי הילדים אם מסרתם אותם. הן עוברות דרך השרת שלנו ב-Cloudflare אל Anthropic, חברה אמריקאית שמפעילה את מודל השפה Claude, כדי ליצור תשובה. אנחנו לא שולחים לה כתובת IP או מזהה שלכם.",
             "The questions and answers in the chat, the page you are on, the site language, and your trip dates, number of travelers and children's ages if you gave them. They pass through our server at Cloudflare to Anthropic, a US company that operates the Claude language model, in order to create an answer. We do not send it your IP address or any identifier of yours.",
             "Les questions et réponses de la conversation, la page consultée, la langue du site, ainsi que vos dates de voyage, le nombre de voyageurs et l'âge des enfants si vous les avez indiqués. Elles passent par notre serveur chez Cloudflare vers Anthropic, une société américaine qui exploite le modèle de langage Claude, afin de créer une réponse. Nous ne lui transmettons ni votre adresse IP ni aucun identifiant.")
        + LI(("מה נשמר אצלנו:", "What we keep:", "Ce que nous conservons :"), "נוסח השאלה, אחרי מחיקה אוטומטית של מספרי טלפון, כתובות מייל וקישורים, עם הדף, השפה, הנושא, היעד, אם ידענו לענות, על אילו הצעות לחצתם וקוד אקראי שמחבר בין השאלות של אותה שיחה. בלי שם ובלי כתובת IP. המחיקה האוטומטית לא מזהה כל פרט, ולכן חשוב לא לכתוב פרטים אישיים. כך אנחנו לומדים איזה מידע חסר באתר. הנוסח נמחק אחרי 90 יום, ונשארים רק סיכומים מספריים. עותקי הגיבוי שלו נמחקים עד 30 יום אחר כך. המידע נשמר בשרתי Cloudflare באיחוד האירופי.",
             "The text of the question, after automatic removal of phone numbers, email addresses and links, with the page, language, topic, destination, whether we could answer, which offers you clicked and a random code that links the questions of the same chat. No name and no IP address. The automatic removal does not catch every detail, so please do not write personal details. This shows us what is missing on the site. The text is deleted after 90 days, and only numerical totals remain. Its backup copies are deleted within 30 days after that. This data is stored on Cloudflare servers in the European Union.",
             "Le texte de la question, après suppression automatique des numéros de téléphone, des adresses e-mail et des liens, avec la page, la langue, le sujet, la destination, si nous avons pu répondre, les offres sur lesquelles vous avez cliqué et un code aléatoire qui relie les questions d'une même conversation. Sans nom ni adresse IP. La suppression automatique ne repère pas tous les détails : merci de ne pas écrire de données personnelles. Cela nous montre ce qui manque sur le site. Le texte est supprimé après 90 jours ; seuls des totaux chiffrés sont conservés. Ses copies de sauvegarde sont supprimées dans les 30 jours suivants. Ces données sont stockées sur des serveurs Cloudflare situés dans l'Union européenne.")
        + LI(("מניעת שימוש לרעה:", "Preventing abuse:", "Prévention des abus :"), "מספר השאלות ביום מוגבל. לשם כך נשמרים מזהה אקראי בדפדפן שלכם (localStorage), ובשרת שלנו קודים מעורבלים של המזהה הזה ושל כתובת ה-IP, שמתחלפים בכל יום ונמחקים אחרי יומיים. לפני השאלה הראשונה Cloudflare Turnstile בודק שהפנייה מגיעה מאדם ולא מתוכנה, ולשם כך מקבל נתונים טכניים כמו כתובת IP וסוג דפדפן.",
             "The number of questions per day is limited. For this we keep a random ID in your browser (localStorage) and, on our server, scrambled codes of that ID and of the IP address, which change every day and are deleted after two days. Before the first question, Cloudflare Turnstile checks that the request comes from a person and not from software, and for this it receives technical data such as IP address and browser type.",
             "Le nombre de questions par jour est limité. Pour cela, nous conservons un identifiant aléatoire dans votre navigateur (localStorage) et, sur notre serveur, des codes brouillés de cet identifiant et de l'adresse IP, qui changent chaque jour et sont supprimés après deux jours. Avant la première question, Cloudflare Turnstile vérifie que la demande vient d'une personne et non d'un logiciel ; il reçoit pour cela des données techniques comme l'adresse IP et le type de navigateur.")
        + LI(("אצל Anthropic:", "At Anthropic:", "Chez Anthropic :"), "לפי התנאים שלה לשירות העסקי, התוכן לא משמש לאימון המודלים, ונמחק בדרך כלל בתוך 30 יום, חוץ ממקרים כמו חובה חוקית או חשד להפרת כללי השימוש, שאז הוא יכול להישמר עד שנתיים. ההעברה לארצות הברית נעשית לפי סעיפים חוזיים סטנדרטיים של האיחוד האירופי.",
             "Under its terms for the commercial service, the content is not used to train models and is generally deleted within 30 days, except in cases such as a legal obligation or a suspected breach of its usage rules, when it may be kept for up to two years. The transfer to the United States is made under the European Union's standard contractual clauses.",
             "Selon ses conditions pour le service commercial, le contenu n'est pas utilisé pour entraîner les modèles et est généralement supprimé sous 30 jours, sauf dans des cas comme une obligation légale ou un soupçon de violation de ses règles d'utilisation, où il peut être conservé jusqu'à deux ans. Le transfert vers les États-Unis s'effectue selon les clauses contractuelles types de l'Union européenne.")
        + LI(("בדפדפן שלכם:", "In your browser:", "Dans votre navigateur :"), "השיחה נשמרת בלשונית הזאת (sessionStorage) כדי שתוכלו להמשיך אותה בדף אחר, ונמחקת כשסוגרים את הלשונית או לוחצים \"שיחה חדשה\". הסיכום לוואטסאפ נוצר בדפדפן ונשלח רק אם בחרתם לשלוח אותו. הוא כולל את השאלות והתשובות, וקישורי המלונות בו כוללים את התאריכים, מספר המבוגרים וגילי הילדים, אם מסרתם אותם.",
             "The chat is kept in this tab (sessionStorage) so you can continue it on another page, and is deleted when you close the tab or click \"New chat\". The WhatsApp summary is created in your browser and sent only if you choose to send it. It includes the questions and answers, and its hotel links include your dates, number of adults and children's ages if you gave them.",
             "La conversation est conservée dans cet onglet (sessionStorage) pour que vous puissiez la poursuivre sur une autre page ; elle est supprimée à la fermeture de l'onglet ou lorsque vous cliquez sur « Nouvelle conversation ». Le résumé WhatsApp est créé dans votre navigateur et n'est envoyé que si vous le décidez. Il contient les questions et les réponses, et ses liens d'hôtels incluent vos dates, le nombre d'adultes et l'âge des enfants si vous les avez indiqués.")
        + "</ul>"
        + P("מסירת המידע אינה חובה חוקית, אבל בלי שאלה לא נוכל לענות. הבסיס: הבקשה שלכם לקבל תשובה, והאינטרס הלגיטימי שלנו לשפר את האתר ולמנוע שימוש לרעה. שאלות על כשרות או שבת יכולות ללמד על אמונה דתית. אנחנו לא מקשרים אותן לאדם, לא בונים מהן פרופיל ולא מעבירים אותן לאתרי ההזמנות. כדי שנמחק שאלה לפני הזמן, כתבו לנו את היום ואת נוסח השאלה. כשלוחצים על כפתור הזמנה, עוברים לאתר ההזמנות רק התאריכים, מספר המבוגרים וגילי הילדים, כדי שהמחיר יתאים.",
            "Providing information is not a legal obligation, but without a question we cannot answer. Basis: your request for an answer, and our legitimate interest in improving the site and preventing abuse. Questions about kashrut or Shabbat may indicate religious belief. We do not link them to a person, build a profile from them or pass them to booking sites. To have a question deleted earlier, write to us with its day and wording. When you click a booking button, only the dates, number of adults and children's ages go to the booking site, so that the price fits.",
            "Vous n'avez aucune obligation légale de fournir des informations, mais sans question nous ne pouvons pas répondre. Base : votre demande de réponse et notre intérêt légitime à améliorer le site et à prévenir les abus. Les questions sur la cacherout ou le Chabbat peuvent révéler une conviction religieuse. Nous ne les relions pas à une personne, n'en tirons aucun profil et ne les transmettons pas aux sites de réservation. Pour faire supprimer une question plus tôt, écrivez-nous en indiquant le jour et le texte. Lorsque vous cliquez sur un bouton de réservation, seuls les dates, le nombre d'adultes et l'âge des enfants sont transmis au site de réservation, afin que le prix soit adapté."))
def chat_terms():
    if not CHAT.get("on"): return ""
    return ("<h2>%s</h2><p>%s</p>" % (L3("העוזר החכם (צ'אט)", "The assistant (chat)", "L'assistant (chat)"),
        e(L3("התשובות בצ'אט נוצרות בבינה מלאכותית מתוך התוכן של האתר, וייתכנו בהן טעויות. הן אינן פסיקת הלכה, הכשר, ייעוץ רפואי או משפטי, או התחייבות למחיר ולזמינות. חלק מהקישורים שהצ'אט מציע הם קישורי שותפים, ואנחנו עשויים לקבל עליהם עמלה בלי תוספת למחיר שלכם. לפני שמסתמכים על תשובה, בודקים בדף המתאים או מול המקום. מספר השאלות מוגבל, ואסור להשתמש בצ'אט באופן אוטומטי או למטרה שאינה תכנון טיול. אנחנו רשאים לשנות או להפסיק אותו בכל עת.",
             "Chat answers are created by artificial intelligence from the site's content and may contain mistakes. They are not a halachic ruling, a kashrut certification, medical or legal advice, or a commitment to a price or availability. Some of the links the chat offers are affiliate links, and we may earn a commission on them at no extra cost to you. Before relying on an answer, check the relevant page or the place itself. The number of questions is limited, and the chat may not be used automatically or for any purpose other than planning a trip. We may change or stop it at any time.",
             "Les réponses du chat sont créées par une intelligence artificielle à partir du contenu du site et peuvent contenir des erreurs. Elles ne constituent ni une décision halakhique, ni une certification de cacherout, ni un conseil médical ou juridique, ni un engagement sur un prix ou une disponibilité. Certains liens proposés par le chat sont des liens d'affiliation : nous pouvons percevoir une commission, sans surcoût pour vous. Avant de vous fier à une réponse, vérifiez la page concernée ou l'établissement. Le nombre de questions est limité, et le chat ne peut être utilisé de façon automatisée ni à d'autres fins que la préparation d'un voyage. Nous pouvons le modifier ou l'interrompre à tout moment."))))

def privacy():
    OP = f'<a href="{BASE}/site-info/">{e(L3(CFG.get("operator", ""), "the KohSher team", "l’équipe KohSher"))}</a>'
    P = lambda he, en, fr: "<p>%s</p>" % e(L3(he, en, fr))
    H = lambda he, en, fr: "<h2>%s</h2>" % L3(he, en, fr)
    LI = lambda b, he, en, fr: "<li><b>%s</b> %s</li>" % (L3(*b), e(L3(he, en, fr)))
    optout = ('<div class="card" style="padding:14px 16px;margin:12px 0"><p style="margin:0 0 8px">' + e(L3("לא רוצים להיכלל בסטטיסטיקה? הכפתור שומר בדפדפן הזה סימון שמפסיק את האיסוף. אפשר לבטל בלחיצה נוספת.", "Prefer not to be counted? This button saves a flag in this browser that stops the collection. Click again to undo.", "Vous préférez ne pas être comptabilisé ? Ce bouton enregistre dans ce navigateur un indicateur qui arrête la mesure. Cliquez à nouveau pour annuler.")) +
        '</p><button type="button" class="btn sec2" id="nt-btn"></button> <span id="nt-st" class="small" role="status"></span></div>'
        "<script>(function(){var b=document.getElementById('nt-btn'),st=document.getElementById('nt-st'),l=(document.documentElement.lang||'he').slice(0,2);"
        "var T={he:['הפסקת הסטטיסטיקה בדפדפן הזה','חידוש הסטטיסטיקה','הסטטיסטיקה פעילה בדפדפן הזה.','הסטטיסטיקה מופסקת בדפדפן הזה.'],en:['Stop statistics in this browser','Resume statistics','Statistics are on in this browser.','Statistics are off in this browser.'],fr:['Désactiver la mesure dans ce navigateur','Réactiver la mesure','La mesure est active dans ce navigateur.','La mesure est désactivée dans ce navigateur.']}[l]||0;if(!T)return;"
        "function on(){try{return !localStorage.getItem('ks_notrack')}catch(e){return true}}function r(){var o=on();b.textContent=o?T[0]:T[1];st.textContent=o?T[2]:T[3]}"
        "b.onclick=function(){try{on()?localStorage.setItem('ks_notrack','1'):localStorage.removeItem('ks_notrack')}catch(e){}r()};r()})()</script>")
    AUTO["הפסקת הסטטיסטיקה בדפדפן הזה"] = ("Stop statistics in this browser", "Désactiver la mesure dans ce navigateur")
    body = f"""<div class="wrap prose legal">
<div class="eyebrow" style="margin-top:10px">{L3("פרטיות", "Privacy", "Confidentialité")}</div><h1 style="font-size:40px">{L3("מדיניות פרטיות", "Privacy policy", "Politique de confidentialité")}</h1>
<p style="font-size:19px">{e(L3("בקצרה: אנחנו לא מבקשים מכם להירשם, לא שמים עוגיות משלנו ולא מוכרים מידע. אוספים סטטיסטיקה אנונימית על השימוש באתר, ואפשר לבטל אותה. אם בחרתם לשאול את העוזר החכם, השאלה נשלחת לשירות בינה מלאכותית כדי לענות, ונוסח השאלה נשמר אצלנו בלי שם עד 90 יום. הנה הפירוט המלא.", "In short: we don't ask you to register, we set no cookies of our own and we don't sell data. We collect anonymous usage statistics, and you can switch them off. If you choose to ask the assistant, your question is sent to an artificial intelligence service to be answered, and we keep its text without a name for up to 90 days. Full details below.", "En bref : pas d'inscription, aucun cookie de notre part et aucune vente de données. Nous mesurons l'audience de façon anonyme, et vous pouvez désactiver cette mesure. Si vous choisissez d'interroger l'assistant, votre question est envoyée à un service d'intelligence artificielle pour y répondre, et nous conservons son texte sans nom pendant 90 jours au plus. Tous les détails ci-dessous."))}</p>
{H("מי אחראי על המידע", "Who is responsible", "Responsable du traitement")}
<p>{e(L3("KohSher (kohsher.com) הוא מדריך עצמאי למטייל הכשר בתאילנד. בעל השליטה במידע (האחראי על העיבוד) הוא", "KohSher (kohsher.com) is an independent guide for kosher travellers in Thailand. The data controller is", "KohSher (kohsher.com) est un guide indépendant pour les voyageurs cacher en Thaïlande. Le responsable du traitement est"))} {OP}{e(L3(", שפועל מישראל. בכל שאלה או בקשה בנושא פרטיות כתבו ל-", ", based in Israel. For any privacy question or request, write to", ", établi en Israël. Pour toute question ou demande relative à vos données, écrivez à"))} {MAILA}.</p>
{P("ישראל מוכרת על ידי האיחוד האירופי כמדינה שמגינה על מידע אישי ברמה מספקת, ולכן המידע של מבקרים מאירופה מוגן גם כשהוא מטופל כאן.", "Israel is recognised by the European Union as providing an adequate level of data protection, so data of visitors from Europe stays protected when handled here.", "Israël est reconnu par l'Union européenne comme offrant un niveau de protection adéquat des données, vos données restent donc protégées lorsqu'elles y sont traitées.")}
{H("מה נשמר אצלכם בדפדפן", "What is stored in your browser", "Ce qui est enregistré dans votre navigateur")}
{P("האתר לא שם עוגיות (cookies) משלו. הוא שומר בדפדפן שלכם (localStorage) רק דברים שבחרתם להשתמש בהם: התאריכים ומספר המבוגרים לחיפוש מלונות וטיסות (גם אם מסרתם אותם בצ'אט) והסימונים ברשימת הציוד, וגם את הבחירה שלכם להפסיק את הסטטיסטיקה, אם בחרתם. נשמר גם סימון שהסרט בעמוד הבית כבר התנגן, כדי שלא יתחיל שוב לבד. לצורך הסטטיסטיקה נשמרים גם מזהה אקראי של הביקור ומקור ההגעה (sessionStorage), והם נמחקים כשסוגרים את הלשונית. מה ששומר הצ'אט מפורט בהמשך. שום דבר מזה לא מזהה אתכם בשם, ואפשר למחוק הכול בכל רגע דרך הגדרות הדפדפן. המדריך האישי וקובץ ה-PDF נבנים כולם בדפדפן ולא נשמרים אצלנו.", "The site sets no cookies of its own. It stores in your browser (localStorage) only what you chose to use: dates and number of adults for hotel and flight searches (also if you gave them in the chat), your ticks on the packing list, and your choice to stop statistics if you made it. It also stores a flag that the home page film has already played, so that it doesn't start by itself again. For statistics, a random visit ID and the referring source are also kept in session storage and are deleted when you close the tab. What the chat stores is described below. None of this identifies you by name, and you can delete it all at any time in your browser settings. My Guide and its PDF are built entirely in your browser and are not stored by us.", "Le site ne dépose aucun cookie qui lui soit propre. Il enregistre dans votre navigateur (localStorage) uniquement ce que vous avez choisi d'utiliser : dates et nombre d'adultes pour la recherche d'hôtels et de vols (y compris si vous les avez indiqués dans le chat), vos coches dans la liste de bagages, et votre choix de désactiver la mesure d'audience le cas échéant. Il enregistre aussi une marque indiquant que le film de la page d'accueil a déjà été lu, afin qu'il ne se relance pas tout seul. Pour la mesure d'audience, un identifiant aléatoire de visite et la provenance sont aussi conservés en sessionStorage et effacés à la fermeture de l'onglet. Ce que le chat conserve est décrit plus bas. Rien de cela ne vous identifie nommément, et vous pouvez tout effacer à tout moment dans les réglages du navigateur. Mon guide et son PDF sont créés entièrement dans votre navigateur et ne sont pas conservés chez nous.")}
{H("מה אנחנו אוספים, למה ועל איזה בסיס", "What we collect, why, and on what basis", "Données collectées, finalités et bases légales")}
<ul>
{LI(("פנייה במייל או בטופס:", "Emails and forms:", "E-mails et formulaires :"), "אם תכתבו לנו או תמלאו טופס הוספת מקום או דיווח, נקבל את מה שכתבתם, כולל שם ופרטי קשר אם מסרתם. נשתמש בזה רק כדי לטפל בפנייה ולעדכן את האתר. מסירת המידע אינה חובה חוקית, אבל בלעדיה לא נוכל לחזור אליכם. הבסיס: ההסכמה שלכם והאינטרס שלנו לענות לפנייה. נשמר עד שנה מסיום הטיפול.", "If you email us or fill in the add-a-place or report form, we receive what you wrote, including your name and contact details if you gave them. We use it only to handle your message and update the site. Providing it is not a legal obligation, but without it we can't reply. Legal basis: your consent and our legitimate interest in answering you (GDPR art. 6(1)(a) and (f)). Kept for up to one year after we finish handling it.", "Si vous nous écrivez ou remplissez le formulaire d'ajout ou de signalement, nous recevons ce que vous avez écrit, y compris votre nom et vos coordonnées si vous les avez indiqués. Nous les utilisons uniquement pour traiter votre demande et mettre à jour le site. Leur communication n'est pas obligatoire, mais sans elles nous ne pouvons pas vous répondre. Base légale : votre consentement et notre intérêt légitime à vous répondre (RGPD art. 6.1.a et f). Conservation : un an au plus après le traitement de la demande.")}
{LI(("סטטיסטיקה אנונימית:", "Anonymous statistics:", "Mesure d'audience anonyme :"), "כדי להבין אילו עמודים שימושיים, נספרים צפיות בעמודים, לחיצות על כפתורים ולחיצות על קישורים יוצאים, יחד עם סוג המכשיר (נייד או מחשב) ומאיפה הגעתם (למשל גוגל). לא נשמרת כתובת IP, הסטטיסטיקה לא כוללת שום דבר שמקלידים ואין מעקב בין אתרים. הנתונים משמשים רק לסטטיסטיקה של האתר הזה, נשמרים בשרת של Cloudflare עד 13 חודשים ואז נמחקים. הבסיס: אינטרס לגיטימי במדידת קהל, שפטורה מהסכמה לפי הנחיות הרגולטור הצרפתי (CNIL).", "To understand which pages are useful, we count page views, button clicks and clicks on outbound links, together with device type (mobile or desktop) and where you came from (for example Google). No IP address is stored, the statistics include nothing you type and there is no cross-site tracking. The data is used only for this site's statistics, is stored on a Cloudflare server for up to 13 months and then deleted. Legal basis: legitimate interest in audience measurement (GDPR art. 6(1)(f)), exempt from consent under the French regulator's (CNIL) guidelines.", "Pour savoir quelles pages sont utiles, nous comptons les pages vues, les clics sur les boutons et sur les liens sortants, avec le type d'appareil (mobile ou ordinateur) et la provenance (par exemple Google). Aucune adresse IP n'est conservée, la mesure n'inclut rien de ce que vous tapez et il n'y a aucun suivi entre sites. Les données servent uniquement aux statistiques de ce site, sont conservées sur un serveur Cloudflare 13 mois au plus puis supprimées. Base légale : intérêt légitime à mesurer l'audience (RGPD art. 6.1.f), exemptée de consentement selon les lignes directrices de la CNIL.")}
{LI(("נתונים טכניים:", "Technical data:", "Données techniques :"), "האתר מאוחסן ב-GitHub Pages ומוגש דרך Cloudflare. כמו בכל אתר, השרתים שלהם רושמים נתונים טכניים כמו כתובת IP וסוג דפדפן, לצורכי אבטחה ותפעול, לפי המדיניות שלהם. הבסיס: אינטרס לגיטימי באבטחת האתר.", "The site is hosted on GitHub Pages and served through Cloudflare. As with any website, their servers log technical data such as IP address and browser type for security and operation, under their own policies. Legal basis: legitimate interest in securing the site (GDPR art. 6(1)(f)).", "Le site est hébergé sur GitHub Pages et diffusé via Cloudflare. Comme pour tout site, leurs serveurs enregistrent des données techniques comme l'adresse IP et le type de navigateur, pour la sécurité et l'exploitation, selon leurs propres politiques. Base légale : intérêt légitime à sécuriser le site (RGPD art. 6.1.f).")}
</ul>
{optout}
<h2 class="he-only" lang="en" dir="ltr" style="text-align:left">Anonymous usage statistics (English)</h2>
<p class="he-only" lang="en" dir="ltr" style="text-align:left">To understand which pages are useful, the site counts page views, button clicks and clicks on outbound links. We use no cookies of our own, store no IP addresses in the statistics and include nothing you type in them. A temporary random ID kept in session storage groups views from the same visit and is deleted when you close the tab. The data is stored on a Cloudflare server for up to 13 months and then deleted. No advertising or cross-site tracking. You can switch it off with the button above.</p>
{chat_privacy(H, P)}
{H("מי עוד מקבל מידע", "Who else receives data", "Destinataires et sous-traitants")}
{P("אנחנו לא מוכרים מידע, ומעבירים אותו רק לספקי שירות שמעבדים אותו עבורנו: GitHub (אחסון האתר), Cloudflare (הגשת האתר, הסטטיסטיקה, שרת הצ'אט וההגנה מבוטים), Anthropic (יצירת התשובות בצ'אט), Tally (טפסים, חברה בבלגיה) וספק הדואר שלנו. GitHub ו-Cloudflare הן חברות אמריקאיות שמצטרפות למסגרת EU-US Data Privacy Framework, שמאפשרת העברת מידע מאירופה לארה״ב באופן חוקי.", "We don't sell data, and we pass it only to service providers that process it on our behalf: GitHub (hosting), Cloudflare (delivery, statistics, the chat server and bot protection), Anthropic (creating the chat answers), Tally (forms, based in Belgium) and our email provider. GitHub and Cloudflare are US companies certified under the EU-US Data Privacy Framework, which allows lawful transfers of data from Europe to the US.", "Nous ne vendons aucune donnée et ne les transmettons qu'aux prestataires qui les traitent pour notre compte : GitHub (hébergement), Cloudflare (diffusion, statistiques, serveur du chat et protection contre les robots), Anthropic (création des réponses du chat), Tally (formulaires, société belge) et notre fournisseur de messagerie. GitHub et Cloudflare sont des sociétés américaines certifiées au titre du EU-US Data Privacy Framework, qui encadre légalement les transferts de données de l'Europe vers les États-Unis.")}
{H("שירותים חיצוניים בעמודים", "Outside services on our pages", "Services externes sur nos pages")}
{P("כדי להציג את האתר אנחנו טוענים תוכן משירותים חיצוניים, ולכן הדפדפן שלכם פונה אליהם ישירות ומעביר להם כתובת IP: Wikimedia Commons (תמונות), OpenStreetMap (אריחי המפה), Open-Meteo (תחזית מזג אוויר), Hebcal (זמני שבת וחגים) ו-cdnjs (ספריות המפה וה-PDF). המיקום שנשלח למזג האוויר ולזמני השבת הוא מיקום היעד, לא המיקום שלכם. לכל אחד מהשירותים מדיניות פרטיות משלו.", "To display the site we load content from outside services, so your browser contacts them directly and shares your IP address: Wikimedia Commons (photos), OpenStreetMap (map tiles), Open-Meteo (weather forecast), Hebcal (Shabbat and holiday times) and cdnjs (map and PDF libraries). The location sent for weather and Shabbat times is the destination's, not yours. Each service has its own privacy policy.", "Pour afficher le site, nous chargeons du contenu depuis des services externes : votre navigateur les contacte directement et leur transmet votre adresse IP. Wikimedia Commons (photos), OpenStreetMap (fond de carte), Open-Meteo (météo), Hebcal (horaires de Chabbat et de fêtes) et cdnjs (bibliothèques de la carte et du PDF). La position envoyée pour la météo et les horaires est celle de la destination, pas la vôtre. Chaque service a sa propre politique de confidentialité.")}
{TRO(P("הבסיס החוקי: האינטרס הלגיטימי שלנו להציג תמונות, מפה, מזג אוויר וזמני שבת (סעיף 6(1)(f) ל-GDPR). אף אחד מהשירותים האלה לא שומר עוגיות דרך העמודים שלנו, והם לא מקבלים מאיתנו שום פרט מזהה מלבד כתובת ה-IP שהדפדפן שולח בכל בקשה. Wikimedia ו-Hebcal נמצאים בארצות הברית, OpenStreetMap בבריטניה, Open-Meteo בשווייץ, ו-cdnjs מוגש על ידי Cloudflare, שמאושרת במסגרת ה-Data Privacy Framework. בעמודים באנגלית ובצרפתית המפה נטענת רק אחרי לחיצה על \"הצגת המפה\".", "Legal basis: our legitimate interest in showing photos, a map, the weather and Shabbat times (GDPR art. 6(1)(f)). None of these services sets cookies through our pages, and they receive nothing that identifies you except the IP address your browser sends with any request. Wikimedia and Hebcal are based in the United States, OpenStreetMap in the United Kingdom and Open-Meteo in Switzerland; cdnjs is served by Cloudflare, which is certified under the EU-US Data Privacy Framework. On our English and French pages the map loads only after you click \"Show map\".", "Base légale : notre intérêt légitime à afficher des photos, une carte, la météo et les horaires de Chabbat (RGPD art. 6.1.f). Aucun de ces services ne dépose de cookies via nos pages, et ils ne reçoivent rien qui vous identifie, hormis l'adresse IP envoyée par votre navigateur à chaque requête. Wikimedia et Hebcal sont établis aux États-Unis, OpenStreetMap au Royaume-Uni et Open-Meteo en Suisse ; cdnjs est servi par Cloudflare, certifiée dans le cadre du Data Privacy Framework UE-États-Unis. Sur nos pages en anglais et en français, la carte ne se charge qu'après un clic sur « Afficher la carte »."))}
{H("קישורי שותפים ועוגיות של אתרים אחרים", "Affiliate links and other sites' cookies", "Liens affiliés et cookies d'autres sites")}
{P("בעמודי היעדים בעברית מוצג רכיב \"חוויות פופולריות\" של Klook. הוא נטען רק כשגוללים אליו, ו-Klook עשויה לשמור בו עוגיות משלה, לפי מדיניות הפרטיות שלה. בנוסף, בעמודי היעדים ובתי חב״ד יש רשימת מלונות של Stay22, שנטענת רק אחרי שבוחרים תאריכים ולוחצים \"הצגת מלונות פנויים\". ברגע הזה הדפדפן פונה ל-Stay22 (חברה קנדית) ומעביר לה כתובת IP ואת התאריכים שבחרתם, ו-Stay22 עשויה לשמור עוגיות משלה, לפי מדיניות הפרטיות שלה. רכיב שלישי ששומר עוגיות הוא של GetYourGuide, ועליו בהמשך.", "Destination and Chabad House pages include a Stay22 hotel list that loads only after you choose dates and tap \"Show available hotels\". At that point your browser contacts Stay22 (a Canadian company) and shares your IP address and chosen dates, and Stay22 may set its own cookies under its privacy policy. It is the only third-party component on our English pages that may set cookies.", "Les pages destinations et Beth Habad proposent une liste d'hôtels Stay22, chargée seulement après avoir choisi vos dates et touché « Voir les hôtels disponibles ». Votre navigateur contacte alors Stay22 (société canadienne) et lui transmet votre adresse IP et les dates choisies ; Stay22 peut déposer ses propres cookies selon sa politique de confidentialité. C'est le seul module tiers de nos pages en français susceptible de déposer des cookies.")}
{P("חלק מהקישורים מובילים לאתרי הזמנה: Booking, Klook, Aviasales, Kiwitaxi, BikesBooking, Localrent, Yesim ו-12Go. קישורי Booking עוברים דרך פלטפורמת השותפים Stay22, וחלק מהאחרים דרך פלטפורמת השותפים Travelpayouts. אנחנו עשויים לקבל עמלה על הזמנה, בלי תוספת למחיר שלכם. ברגע שלחצתם, אתם באתר שלהם, והם עשויים לשמור עוגיות כדי לשייך את ההזמנה אלינו. השימוש שלהם במידע כפוף למדיניות הפרטיות שלהם. אנחנו לא מקבלים מהם את הפרטים האישיים שלכם או את פרטי ההזמנה.", "Some links lead to booking sites: Booking, Klook, Aviasales, Kiwitaxi, BikesBooking, Localrent, Yesim and 12Go. Booking links pass through the Stay22 affiliate platform, and some others through the Travelpayouts affiliate platform. We may earn a commission on a booking, at no extra cost to you. Once you click, you are on their site, and they may set cookies to attribute the booking to us. Their use of data is governed by their own privacy policies. We do not receive your personal details or booking details from them.", "Certains liens mènent à des sites de réservation : Booking, Klook, Aviasales, Kiwitaxi, BikesBooking, Localrent, Yesim et 12Go. Les liens Booking passent par la plateforme d'affiliation Stay22, et certains autres par la plateforme d'affiliation Travelpayouts. Nous pouvons toucher une commission sur une réservation, sans surcoût pour vous. Une fois le lien ouvert, vous êtes sur leur site, qui peut déposer des cookies pour nous attribuer la réservation. Leur utilisation des données relève de leur propre politique de confidentialité. Nous ne recevons ni vos données personnelles ni les détails de votre réservation.")}
{P("GetYourGuide: בעמודי האטרקציות יש קישורים ווידג'ט של GetYourGuide, דרך תוכנית השותפים הישירה שלהם. הווידג'ט נטען מהשרתים של GetYourGuide ומציג סיורים עם תמונות, ולכן הדפדפן פונה אליהם ומעביר כתובת IP. כבר בטעינת הדף הוא שומר בדפדפן שלכם עוגייה עם מזהה אקראי ואת מספר השותף שלנו, כדי לשייך הזמנה אלינו. הווידג'ט מופיע רק בעמודים בעברית. אחרי לחיצה עוברים לאתר שלהם, לפי מדיניות הפרטיות שלהם. אפשר למחוק או לחסום את העוגייה בהגדרות הדפדפן.", "GetYourGuide: attraction pages include GetYourGuide links, through their direct partner program. After a click they may set cookies to attribute the booking to us, under their own privacy policy. On our Hebrew pages there is also a GetYourGuide widget that shows tours with photos. It loads from their servers, receives your IP address and, as soon as the page loads, stores a cookie with a random ID and our partner number in your browser. The widget does not appear on our English pages.", "GetYourGuide : les pages d'activités comportent des liens GetYourGuide, via leur programme de partenariat direct. Après un clic, ils peuvent déposer des cookies pour nous attribuer la réservation, selon leur propre politique de confidentialité. Nos pages en hébreu contiennent aussi un widget GetYourGuide qui affiche des excursions avec photos. Il se charge depuis leurs serveurs, reçoit votre adresse IP et enregistre dans votre navigateur, dès l'ouverture de la page, un cookie avec un identifiant aléatoire et notre numéro de partenaire. Ce widget n'apparaît pas sur nos pages en français.") if GYG_ID else ""}
{H("הזכויות שלכם", "Your rights", "Vos droits")}
{P("לפי חוק הגנת הפרטיות, התשמ״א-1981, אתם יכולים לעיין במידע שנשמר עליכם, לבקש לתקן אותו או למחוק אותו. מבקרים מהאיחוד האירופי זכאים גם, לפי ה-GDPR, לקבל עותק של המידע, להגביל את השימוש בו, להתנגד לשימוש שמבוסס על אינטרס לגיטימי (כולל הסטטיסטיקה) ולחזור בהם מהסכמה. כתבו ל-" + MAIL + " ונענה תוך 30 יום. אפשר גם להתלונן לרשות להגנת הפרטיות בישראל, או לרשות הפיקוח במדינה שלכם באירופה (בצרפת: CNIL).", "Under Israel's Privacy Protection Law 1981 you may access the data we hold about you and ask us to correct or delete it. Visitors from the EU also have the rights under the GDPR to receive a copy of their data (portability), restrict its use, object to processing based on legitimate interest (including statistics) and withdraw consent. Write to " + MAIL + " and we will reply within 30 days. You may also complain to Israel's Privacy Protection Authority or to the supervisory authority in your EU country.", "Selon la loi israélienne de 1981 sur la protection de la vie privée, vous pouvez accéder aux données vous concernant et demander leur rectification ou leur effacement. Les visiteurs de l'UE disposent aussi, en vertu du RGPD, des droits à la portabilité, à la limitation, d'opposition aux traitements fondés sur l'intérêt légitime (y compris la mesure d'audience) et de retrait du consentement. Écrivez à " + MAIL + " : nous répondrons sous 30 jours. Vous pouvez aussi saisir l'Autorité israélienne de protection de la vie privée ou la CNIL (www.cnil.fr).")}
{TRO(H("מבקרים מארצות הברית", "Visitors from the United States", "Visiteurs des États-Unis") + P("אנחנו לא מוכרים ולא משתפים מידע אישי, כפי שהמונחים מוגדרים בחוק הפרטיות של קליפורניה (CCPA/CPRA) ובחוקים דומים במדינות אחרות, ולא משתמשים בו לפרסום ממוקד. לכן אין ממה לבטל הסכמה, ואנחנו מכבדים אותות Global Privacy Control ו-Do Not Track. האתר לא מיועד לילדים מתחת לגיל 13, ואנחנו לא אוספים ביודעין מידע עליהם. לבקשות לפי החוק במדינה שלכם: contact@kohsher.com.", "We do not sell or share personal information, as those terms are defined in the California Consumer Privacy Act (CCPA/CPRA) and similar state laws, and we do not use it for targeted advertising. There is therefore nothing to opt out of, and we honor Global Privacy Control and Do Not Track signals. The site is not directed at children under 13, and we do not knowingly collect information about them. For requests under your state's law, write to contact@kohsher.com.", "Nous ne vendons ni ne partageons d'informations personnelles au sens du California Consumer Privacy Act (CCPA/CPRA) et des lois similaires d'autres États américains, et nous ne les utilisons pas pour de la publicité ciblée. Il n'y a donc rien à refuser, et nous respectons les signaux Global Privacy Control et Do Not Track. Le site ne s'adresse pas aux enfants de moins de 13 ans (moins de 15 ans en France), et nous ne collectons pas sciemment d'informations les concernant. Pour toute demande fondée sur la loi de votre État : contact@kohsher.com."))}
{P("אין באתר קבלת החלטות אוטומטית או פרופיילינג.", "The site involves no automated decision-making or profiling.", "Le site n'effectue aucune prise de décision automatisée ni aucun profilage.")}
{H("אבטחה", "Security", "Sécurité")}
{P("האתר מוגש רק בחיבור מוצפן (HTTPS), וגם הסטטיסטיקה נשלחת בחיבור מוצפן. פניות במייל נשמרות רק כל עוד הן נחוצות.", "The site is served only over an encrypted connection (HTTPS), and statistics are also sent encrypted. Emails are kept only as long as needed.", "Le site est servi uniquement en connexion chiffrée (HTTPS), et les statistiques sont aussi transmises chiffrées. Les e-mails ne sont conservés que le temps nécessaire.")}
{H("עדכונים", "Changes", "Mises à jour")}
{P("אם נשנה את המדיניות, הגרסה העדכנית תופיע כאן עם תאריך העדכון.", "If we change this policy, the current version will appear here with its date.", "Si nous modifions cette politique, la version à jour figurera ici avec sa date.")}
<p class="muted">עודכן ב-{"29.12.2026" if CHAT.get("on") else "22.12.2026"}.</p>
</div>"""
    write("privacy", page("privacy/", "מדיניות פרטיות", "מדיניות הפרטיות של KohSher: בלי הרשמה ובלי עוגיות, סטטיסטיקה אנונימית שאפשר לבטל, מה נשמר בדפדפן, ספקי שירות, קישורי שותפים והזכויות שלכם.", body, active=""))

def terms():
    body = f"""<div class="wrap prose legal">
<div class="eyebrow" style="margin-top:10px">תנאי שימוש</div><h1 style="font-size:40px">תנאי שימוש</h1>
<p style="font-size:19px">השימוש באתר KohSher (kohsher.com) כפוף לתנאים הבאים. הם כתובים בלשון רבים ומתייחסים לכולם.</p>
<h2>מה האתר הוא, ומה הוא לא</h2>
<p>KohSher הוא מדריך מידע עצמאי. אנחנו לא גוף כשרות, לא נותנים הכשר, לא פוסקים הלכה, לא מייצגים את בתי חב״ד או את המסעדות, ולא סוכנות נסיעות.</p>
<h2>כשרות</h2>
<p>הסימון של רמת הכשרות מתאר את גוף ההשגחה לפי המידע שהיה בידינו בתאריך הבדיקה. תעודות מתחלפות, מקומות נסגרים ובעלות משתנה. האחריות לבדוק תעודה בתוקף במקום, ולהחליט לפי מנהגכם ובשאלת רב, היא שלכם.</p>
<h2>דיוק המידע</h2>
<p>{e(L3("מידע על דיווחים בתקשורת, ביקורות של רשויות או הליכים מתמשכים מוצג כדיווח עם ציון המקור והתאריך, ולא כקביעת עובדות. אם דיווח התברר כלא מדויק או שהמצב השתנה, כתבו לנו ונתקן.", "Information about media reports, authority inspections or ongoing proceedings is presented as a report, with the source and date, and not as a statement of fact. If a report turns out to be inaccurate or the situation has changed, write to us and we will correct it.", "Les informations sur des articles de presse, des inspections des autorités ou des procédures en cours sont présentées comme des comptes rendus, avec la source et la date, et non comme des faits établis. Si un compte rendu s'avère inexact ou si la situation a changé, écrivez-nous et nous corrigerons."))}</p>
<p>אנחנו עושים מאמץ שהמידע יהיה נכון ועדכני, וליד כל עמוד מופיע מתי נבדק. עם זאת, המידע ניתן כמות שהוא (AS IS), וייתכנו בו טעויות או שינויים. כתובות, טלפונים, שעות, מחירים, זמני שבת, מרחקי הליכה וכללי ויזה - כדאי לאמת מול המקור לפני שמסתמכים עליהם. מרחקי ההליכה למלונות הם הערכה לפי קו אווירי ותוספת, ולא מסלול מדויק.</p>
{chat_terms()}<h2>הזמנות וקישורים חיצוניים</h2>
<p>{e(L3("הזמנות של מלונות, טיסות, אטרקציות, הסעות, השכרת קטנועים ו-eSIM מתבצעות באתרים חיצוניים, וכפופות לתנאים ולמחירים שלהם. אנחנו לא צד להזמנה ולא אחראים לביצועה, לביטולה או להחזרים. חלק מהקישורים הם קישורי שותפים, ואנחנו עשויים לקבל עמלה בלי תוספת מחיר עבורכם.", "Bookings of hotels, flights, attractions, transfers, scooter rentals and eSIMs are made on outside sites and are subject to their terms and prices. We are not a party to the booking and are not responsible for its fulfilment, cancellation or refunds. Some links are affiliate links, and we may earn a commission at no extra cost to you.", "Les réservations d'hôtels, de vols, d'activités, de transferts, de scooters et d'eSIM se font sur des sites externes et relèvent de leurs conditions et de leurs prix. Nous ne sommes pas partie à la réservation et ne sommes pas responsables de son exécution, de son annulation ni des remboursements. Certains liens sont des liens d'affiliation, et nous pouvons toucher une commission sans surcoût pour vous."))} <a href="{BASE}/about/">{e(L3("פרטים בגילוי הנאות", "Details in our disclosure", "Détails dans notre transparence"))}</a>.</p>
<h2>{e(L3("אטרקציות, סיורים ופעילויות", "Attractions, tours and activities", "Activités, excursions et visites"))}</h2>
<p>{e(L3("המידע על אטרקציות נועד לתכנון בלבד. שעות פתיחה, מחירים, דמי כניסה, עונות פעילות, כללי ביקור ומצב המסלולים משתנים, ולכן בודקים אותם מול המפעיל או האתר הרשמי לפני היציאה. שייט, שחייה, טיפוס, הליכה בשטח ונסיעה בכבישים הרריים כרוכים בסיכון: מקפידים על הוראות הבטיחות של המקום ושל המדריך, ומחליטים לפי הכושר והמצב של כל משתתף. אנחנו לא מפעילים אף אטרקציה ולא אחראים לפעילותה. הטיפים לכשרות ולשבת הם המלצות כלליות ולא פסיקת הלכה.", "Information about attractions is for planning only. Opening hours, prices, entrance fees, seasons, visiting rules and trail conditions change, so check them with the operator or official site before you go. Boat trips, swimming, climbing, hiking and driving on mountain roads carry risk: follow the safety instructions of the venue and the guide, and decide according to each participant's fitness and condition. We do not operate any attraction and are not responsible for its activity. Kosher and Shabbat tips are general recommendations, not halachic rulings.", "Les informations sur les activités servent uniquement à la préparation du voyage. Horaires, prix, droits d'entrée, saisons, règles de visite et état des sentiers changent : vérifiez-les auprès de l'opérateur ou du site officiel avant de partir. Les excursions en bateau, la baignade, l'escalade, la randonnée et la conduite sur les routes de montagne comportent des risques : respectez les consignes de sécurité du lieu et du guide, et décidez selon la forme et l'état de chaque participant. Nous n'exploitons aucune activité et n'en sommes pas responsables. Les conseils de cacheroute et de Chabbat sont des recommandations générales, pas des décisions halakhiques."))}</p>
<p>{e(L3("תמונות שצילמו אחרים מוצגות לפי רישיון Creative Commons או כנחלת הכלל, עם שם הצלם, קישור לקובץ המקור וקישור לרישיון. איורים שנוצרו בבינה מלאכותית מסומנים \"איור להמחשה\", ואינם תיעוד של המקום עצמו.", "Photos taken by others are shown under a Creative Commons licence or as public domain, with the photographer's name, a link to the source file and a link to the licence. AI-generated illustrations are marked \"illustration\" and do not document the place itself.", "Les photos prises par d'autres sont publiées sous licence Creative Commons ou dans le domaine public, avec le nom du photographe, un lien vers le fichier source et un lien vers la licence. Les illustrations générées par IA sont signalées comme \"illustration\" et ne documentent pas le lieu lui-même."))}</p>
<h2>{e(L3("מפות, מזג אוויר וזמני שבת", "Maps, weather and Shabbat times", "Cartes, météo et horaires de Chabbat"))}</h2>
<p>{e(L3("המיקומים במפה נלקחו ממקורות ציבוריים ונבדקו לפי שם המקום, אבל הם להמחשה. לפני שיוצאים, מנווטים לכתובת המלאה. תחזית מזג האוויר מגיעה מ-Open-Meteo, וזמני השבת והחגים מ-Hebcal לפי מיקום היעד. בשאלה הלכתית על זמנים פונים לרב המקומי.", "Map locations come from public sources and were checked by place name, but they are for illustration. Before heading out, navigate to the full address. The weather forecast comes from Open-Meteo, and Shabbat and holiday times from Hebcal for the destination's location. For a halachic question about times, ask the local rabbi.", "Les positions sur la carte proviennent de sources publiques et ont été vérifiées d'après le nom du lieu, mais elles sont indicatives. Avant de partir, naviguez vers l'adresse complète. La météo provient d'Open-Meteo, et les horaires de Chabbat et de fêtes de Hebcal selon la position de la destination. Pour une question de halakha sur les horaires, adressez-vous au rav local."))}</p>
<h2>הגבלת אחריות</h2>
<p>במידה המרבית שהחוק מתיר, KohSher והמפעילים שלו לא יהיו אחראים לנזק ישיר או עקיף שנגרם בעקבות שימוש במידע באתר או הסתמכות עליו.</p>
<h2>תוכן שאתם שולחים</h2>
<p>כששולחים לנו מקום, תיקון או תמונה, אתם מאשרים שמותר לכם לשתף אותם ומרשים לנו לפרסם אותם באתר, בעריכה שלנו. אנחנו רשאים לא לפרסם פנייה.</p>
<h2>קניין רוחני</h2>
<p>העיצוב, הטקסטים, הלוגו והשם KohSher שייכים לנו. התמונות מוויקישיתוף מופיעות לפי הרישיון שלהן, עם קרדיט לצלם. מותר לצטט קטעים קצרים עם קישור לעמוד המקור. העתקה של רשימות או של חלקים גדולים מהאתר אסורה בלי אישור.</p>
<h2>פרטיות ונגישות</h2>
<p><a href="{BASE}/privacy/">מדיניות הפרטיות</a> ו<a href="{BASE}/accessibility/">הצהרת הנגישות</a> הן חלק מהתנאים האלה.</p>
<h2>דין ושיפוט</h2>
<p>על התנאים חל הדין הישראלי, וסמכות השיפוט הבלעדית נתונה לבתי המשפט המוסמכים בישראל.</p>
{TRO("<p>%s</p>" % e(L3("אם אתם צרכנים שגרים באיחוד האירופי או בבריטניה, בחירת הדין הזו לא שוללת מכם את ההגנה של הוראות החוק המחייבות במדינה שבה אתם גרים, ואתם רשאים גם לפנות לבתי המשפט במדינה שלכם. גם מבקרים מארצות הברית שומרים על כל זכות שהחוק במדינה שלהם לא מאפשר לוותר עליה.", "If you are a consumer living in the European Union or the United Kingdom, this choice of law does not deprive you of the protection of the mandatory laws of your country of residence, and you may also bring proceedings in the courts of your country. Visitors from the United States likewise keep any right that their state's law does not allow them to waive.", "Si vous êtes un consommateur résidant dans l'Union européenne ou au Royaume-Uni, ce choix de loi ne vous prive pas de la protection des dispositions impératives de la loi de votre pays de résidence, et vous pouvez également saisir les tribunaux de votre pays. Les visiteurs des États-Unis conservent de même tout droit auquel la loi de leur État ne permet pas de renoncer.")))}
<h2>יצירת קשר</h2>
<p>{MAILA}</p>
<p class="muted">עודכן ב-{"26.12.2026" if CHAT.get("on") else UPD_HE}.</p>
</div>"""
    write("terms", page("terms/", "תנאי שימוש", "תנאי השימוש של KohSher: מה האתר הוא ומה לא, אחריות על כשרות ודיוק המידע, הזמנות חיצוניות וקישורי שותפים.", body, active=""))

# ---------- blog ----------
BLOG_DIR = os.path.join(ROOT, "content/blog")
CATS = {"guide": "מדריכים", "shabbat": "שבת וחגים", "kashrut": "כשרות", "dest": "יעדים", "practical": "לפני הטיסה", "news": "עדכונים"}

ACC_HEADS = ("הרשימה המלאה לפי יעד", "Full list by destination", "Liste complète par destination")
TR_POSTS = set()

def _parse_post(path):
    import markdown
    raw = open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
    if not m: return None
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1); meta[k.strip()] = v.strip().strip('"')
    html_body = markdown.markdown(m.group(2), extensions=["extra", "sane_lists"])
    html_body = re.sub(r"<table>", '<div class="tblw" tabindex="0" role="region" aria-label="טבלה"><table>', html_body).replace("</table>", "</table></div>")
    html_body = re.sub(r"<p>\{ILL:([a-z0-9]+):([^}]+)\}</p>", lambda mm: ill(mm.group(1), mm.group(2)) if os.path.exists(os.path.join(ROOT, "src/illus/ill-%s.webp" % mm.group(1))) else "", html_body)
    for hd in ACC_HEADS:
        if "<h2>%s</h2>" % hd in html_body:
            def _acc(mm):
                n = mm.group(2).count("<tr>") - 1
                return '<details class="pacc"><summary><b>%s</b><span>%d</span></summary>%s</details>' % (mm.group(1), n, mm.group(2))
            _m = re.search(r"(<h2>%s</h2>)(.*?)(?=<h2>|\Z)" % re.escape(hd), html_body, re.S)
            html_body = html_body[:_m.start(2)] + re.sub(r"<h3>(.*?)</h3>(.*?)(?=<h3>|\Z)", _acc, _m.group(2), flags=re.S) + html_body[_m.end(2):]
    html_body = html_body.replace('href="/', 'href="%s/' % BASE)  # קישורים פנימיים יחסיים לשורש האתר
    html_body = re.sub(r'<a href="(https?://(?!%s)[^"]+)"(?![^>]*\srel=)' % re.escape(URL.split("://")[1]), r'<a href="\1" target="_blank" rel="noopener"', html_body)
    html_body = html_body.replace("{YESIM}", e(YESIM))  # קישור שותפים (eSIM), נרשם אחרי סימון הקישורים החיצוניים
    html_body = re.sub(r"\{CARS:([a-z-]+)\}", lambda m_: e(cars(m_.group(1))), html_body)
    html_body = re.sub(r"\{BIKES:([a-z-]+)\}", lambda m_: e(bikes(m_.group(1))), html_body)
    words = len(re.sub(r"<[^>]+>", " ", html_body).split())
    meta.update(body=html_body, minutes=max(2, round(words / 180)))
    return meta

def load_posts():
    posts = []
    if not os.path.isdir(BLOG_DIR): return posts
    for fn in sorted(os.listdir(BLOG_DIR)):
        if not fn.endswith(".md"): continue
        meta = _parse_post(os.path.join(BLOG_DIR, fn))
        if not meta: continue
        meta.update(file=fn)
        meta.setdefault("status", "draft")
        meta["tr"] = {}
        for L in ("en", "fr"):
            vp = os.path.join(BLOG_DIR, L, fn)
            if os.path.exists(vp):
                v = _parse_post(vp)
                if v: meta["tr"][L] = v
        if meta["status"] == "published" and len(meta["tr"]) == 2: TR_POSTS.add("blog/%s/" % meta["slug"])
        posts.append(meta)
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts

def he_date(iso):
    months = ["ינואר", "פברואר", "מרץ", "אפריל", "מאי", "יוני", "יולי", "אוגוסט", "ספטמבר", "אוקטובר", "נובמבר", "דצמבר"]
    y, mth, dd = iso.split("-")
    return "%d ב%s %s" % (int(dd), months[int(mth) - 1], y)

def post_url(p):
    return "blog/%s/" % p["slug"] if p["status"] == "published" else "blog/draft-%s/" % p["draft_key"]

def post_card(p):
    img = '<div class="ph"><img src="%s" alt="" loading="lazy"></div>' % e(p["image"]) if p.get("image") else ""
    return f"""<a class="pcard" href="{BASE}/{post_url(p)}">{img}<div class="pc"><span class="cat">{e(CATS.get(p.get('category'), ''))}</span>
<b>{e(p['title'])}</b><small>{e(p['description'])}</small><span class="pm">{he_date(p['date'])} · {p['minutes']} דק' קריאה</span></div></a>"""

LGS = {
 "he": dict(read="דק' קריאה", checked="נבדק לאחרונה", back="חזרה לבלוג", tldr="בקצרה", next="להמשך התכנון", more="עוד מהבלוג", guide_eyebrow="המדריך שלי", gtitle="כל הכשר של הטיול שלכם, ב-PDF אחד", gtext="זמני שבת לתאריכים שלכם, בתי חב״ד, מסעדות בתעודה וקודי QR למלונות.", gbtn="בונים את המדריך", all="הכול", blog="בלוג", photo="צילום", rss="הבלוג של KohSher"),
 "en": dict(read="min read", checked="Last checked", back="Back to the blog", tldr="In short", next="Plan your trip", more="More from the blog", guide_eyebrow="My Guide", gtitle="All the kosher info for your trip, in one PDF", gtext="Shabbat times for your dates, Chabad Houses, certified restaurants and QR codes for hotels.", gbtn="Build my guide", all="All", blog="Blog", photo="Photo", rss="KohSher blog"),
 "fr": dict(read="min de lecture", checked="Vérifié le", back="Retour au blog", tldr="En bref", next="Pour préparer le voyage", more="Autres articles", guide_eyebrow="Mon guide", gtitle="Tout le casher de votre voyage, en un seul PDF", gtext="Horaires de Chabbat pour vos dates, Beth Habad, restaurants certifiés et QR codes pour les hôtels.", gbtn="Créer mon guide", all="Tout", blog="Blog", photo="Photo", rss="Blog KohSher"),
}
CATS_L = {"en": {"guide": "Guides", "shabbat": "Shabbat and holidays", "kashrut": "Kashrut", "dest": "Destinations", "practical": "Before you fly", "news": "Updates"},
          "fr": {"guide": "Guides", "shabbat": "Chabbat et fêtes", "kashrut": "Cacherout", "dest": "Destinations", "practical": "Avant le départ", "news": "Actualités"}}
def l_date(iso, L):
    if L == "he": return he_date(iso)
    y, mth, dd = iso.split("-")
    if L == "en": return "%d %s %s" % (int(dd), ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"][int(mth) - 1], y)
    return ("1er" if int(dd) == 1 else str(int(dd))) + " " + ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"][int(mth) - 1] + " " + y
def view(p, L):
    if L == "he": return p
    v = dict(p); v.update(p["tr"][L]); return v
def card_l(p, L):
    v = view(p, L); S = LGS[L]; cats = CATS if L == "he" else CATS_L[L]
    img = '<div class="ph"><img src="%s" alt="" loading="lazy"></div>' % e(p["image"]) if p.get("image") else ""
    return f"""<a class="pcard" href="{BASE}/{post_url(p)}">{img}<div class="pc"><span class="cat">{e(cats.get(p.get('category'), ''))}</span>
<b>{e(v['title'])}</b><small>{e(v['description'])}</small><span class="pm">{l_date(p['date'], L)} · {v['minutes']} {S['read']}</span></div></a>"""

BOOK_T = {
 "he": dict(h="מזמינים את הטיול", p="הקישורים למטה הם קישורי שותפים. אנחנו עשויים לקבל עמלה, בלי תוספת מחיר עבורכם.",
            hotel="מלונות ב%s", hotelc="מלונות ליד חב״ד ב%s", flight="טיסות מישראל", esim="eSIM לתאילנד", car="רכב שכור ב%s", bike="קטנוע ב%s", taxi="הסעה מהשדה"),
 "en": dict(h="Book your trip", p="The links below are affiliate links. We may earn a commission, at no extra cost to you.",
            hotel="Hotels in %s", hotelc="Hotels near Chabad in %s", flight="Flights from Israel", esim="eSIM for Thailand", car="Car rental in %s", bike="Scooter rental in %s", taxi="Airport transfer"),
 "fr": dict(h="Réservez votre voyage", p="Les liens ci-dessous sont des liens d'affiliation. Nous pouvons toucher une commission, sans surcoût pour vous.",
            hotel="Hôtels à %s", hotelc="Hôtels près du Beth Habad à %s", flight="Vols depuis Israël", esim="eSIM pour la Thaïlande", car="Location de voiture à %s", bike="Location de scooter à %s", taxi="Transfert depuis l'aéroport"),
}
BOOK_KINDS = {"car-scooter-rental-thailand": ["car", "bike", "hotel"], "best-time-visit-thailand": ["flight", "hotel", "esim"],
              "esim-thailand-israelis": ["esim", "flight", "hotel"], "kosher-trip-thailand-guide": ["hotel", "flight", "esim", "taxi"]}
def book_block(p, d, L):
    """בלוק הזמנה בסוף כתבה: שני עד ארבעה כפתורים לפי נושא הכתבה והיעד."""
    T = BOOK_T[L]; slug = (d or {}).get("slug") or "bangkok"
    dn = (d["name"] if L == "he" else d["en"]) if d else {"he": "בנגקוק", "en": "Bangkok", "fr": "Bangkok"}[L]
    kinds = BOOK_KINDS.get(p["slug"], ["hotel", "flight", "esim"])
    ch = next((c for c in P["chabad"] if c["dest"] == slug and c.get("lat")), None)
    dsl = (d or {}).get("slug"); car_slug = dsl if dsl in CARS else "phuket"; car_n = (next(x for x in DESTS if x["slug"] == car_slug)); cn = car_n["name"] if L == "he" else car_n["en"]
    bike_slug = dsl if dsl in BIKES else "phuket"; bike_n = next(x for x in DESTS if x["slug"] == bike_slug); bn = bike_n["name"] if L == "he" else bike_n["en"]
    items = []
    for k in kinds:
        if k == "hotel":
            if ch and p.get("category") in ("kashrut", "shabbat"): items.append((map_near(ch["lat"], ch["lon"]), T["hotelc"] % dn))
            else: items.append((booking(dn if L != "he" else d["en"] if d else "Bangkok"), T["hotel"] % dn))
        elif k == "flight": items.append((flights("TLV-BKK-r"), T["flight"]))
        elif k == "esim": items.append((YESIM, T["esim"]))
        elif k == "car": items.append((cars(car_slug), T["car"] % cn))
        elif k == "bike": items.append((bikes(bike_slug), T["bike"] % bn))
        elif k == "taxi": items.append((kiwitaxi(slug), T["taxi"]))
    btns = "".join('<a class="btn pri btn2" href="%s" %s>%s</a>' % (e(u), SP, e(t)) for u, t in items)
    return '<section class="sec" id="book"><h2>%s</h2><div class="bkbar">%s</div><p class="small muted">%s</p></section>' % (e(T["h"]), btns, e(T["p"]))

STRIP_T = {
    "he": dict(h="איפה לישון ליד האוכל הכשר: %s", go="מחירים", aria="מחירים ל-%s", near="כל המלונות ליד חב״ד %s", inn="מלונות: %s", gen="מלונות ליד בית חב״ד, לפי יעד", walk="כ-%d דק' הליכה מחב״ד", same="ליד חב״ד", drive="כ-%.1f ק״מ מחב״ד",
               note="קישורי שותפים ל-Booking. ההזמנה לא עולה לכם יותר.", tier={"תקציבי": "תקציבי", "ביניים": "ביניים", "יוקרה": "יוקרה"}),
    "en": dict(h="Where to stay near the kosher food: %s", go="Prices", aria="Prices for %s", near="All hotels near Chabad, %s", inn="Hotels: %s", gen="Hotels near a Chabad House, by destination", walk="about %d min walk from Chabad", same="next to Chabad", drive="about %.1f km from Chabad",
               note="Affiliate links to Booking. Booking costs you nothing extra.", tier={"תקציבי": "Budget", "ביניים": "Mid-range", "יוקרה": "Luxury"}),
    "fr": dict(h="Où dormir près du casher : %s", go="Prix", aria="Prix : %s", near="Tous les hôtels près du Beth Habad, %s", inn="Hôtels : %s", gen="Hôtels près d'un Beth Habad, par destination", walk="à env. %d min à pied du Beth Habad", same="à côté du Beth Habad", drive="à env. %.1f km du Beth Habad",
               note="Liens affiliés vers Booking. La réservation ne vous coûte rien de plus.", tier={"תקציבי": "Économique", "ביניים": "Milieu de gamme", "יוקרה": "Luxe"})}
def post_strip(p, d, L):
    """באמצע כתבה: שלושה מלונות ליד בית חב״ד ביעד; בכתבה כללית - קישור לכל יעד."""
    S = STRIP_T[L]; nm = lambda x: x["name"] if L == "he" else x["en"]
    def near_url(x):
        c = next((c for c in P["chabad"] if c["dest"] == x["slug"] and c.get("lat")), None)
        return map_near(c["lat"], c["lon"]) if c else booking(x["en"])
    if not d:
        if p.get("category") not in ("kashrut", "shabbat", "guide") or p["slug"] == "chabad-houses-thailand": return ""
        ds = [x for s_ in ("bangkok", "phuket", "koh-samui", "chiang-mai") for x in DESTS if x["slug"] == s_]
        return '<section class="hstrip"><h2>%s</h2><div class="bkbar">%s</div><p class="small muted">%s</p></section>' % (e(S["gen"]), "".join('<a class="btn pri" href="%s" %s>%s</a>' % (e(near_url(x)), SP, e(nm(x))) for x in ds), e(S["note"]))
    hs = sorted([(nearest(h)[0], h) for h in P["hotels"] if h["dest"] == d["slug"] and h.get("booking_slug") and nearest(h)], key=lambda x: x[0]); pick = []
    for tier in ("תקציבי", "ביניים", "יוקרה"):
        x = next((x for x in hs if x[1]["tier"] == tier), None)
        if x: pick.append(x)
    dist = lambda m: S["same"] if m < 120 else S["walk"] % max(2, round(m / 80)) if m <= 2000 else S["drive"] % (m / 1300)
    def place_of(h, txt):  # הקרוב ביותר הוא לפעמים בית כנסת שאינו בית חב״ד
        if "חב״ד" in nearest(h)[1]: return txt
        return txt.replace("מחב״ד", "מבית הכנסת").replace("ליד חב״ד", "ליד בית הכנסת").replace("next to Chabad", "next to the synagogue").replace("from Chabad", "from the synagogue").replace("à côté du Beth Habad", "à côté de la synagogue").replace("du Beth Habad", "de la synagogue")
    LX = ("he", "en", "fr").index(L); pre = BASE if L == "he" else "%s/%s" % (BASE, L)
    def okl(h):
        cf = HCONF.get(h["booking_slug"])
        return '<small class="hs-ok">%s <a href="%s/%s">%s</a></small>' % (e(cf["short"][LX]), pre, hurl(h), e(("לפרטים", "Details", "Détails")[LX])) if cf else ""
    for m, h in hs:  # מלון שאישר לנו מפתח לשבת מופיע תמיד בכתבות על היעד
        if m <= 1500 and SHB.get(h["booking_slug"], (None,))[0] == "hotel" and (m, h) not in pick: pick.append((m, h))
    lis = "".join('<li><span><strong><bdi dir="ltr">%s</bdi></strong><small>%s · %s</small>%s</span><a class="btn pri" href="%s" %s aria-label="%s">%s</a></li>' % (
        e(h["name"]), e(S["tier"][h["tier"]]), e(place_of(h, dist(m))), okl(h), e(booking_hotel(h["booking_slug"])), SP, e(S["aria"] % h["name"]), e(S["go"])) for m, h in sorted(pick, key=lambda x: x[0]))
    jew = [c["name"] for c in P["chabad"] if c["dest"] == d["slug"] and c.get("lat")]
    has = any("חב״ד" in n for n in jew) or any("בית הכנסת" in n for n in jew)
    syn = lambda txt: txt if any("חב״ד" in n for n in jew) else txt.replace("ליד חב״ד", "ליד בית הכנסת").replace("near Chabad", "near the synagogue").replace("près du Beth Habad", "près de la synagogue")
    return '<section class="hstrip"><h2>%s</h2>%s<div class="bkbar"><a class="btn pri" href="%s" %s>%s</a></div><p class="small muted">%s</p></section>' % (
        e((S["h"] if has else S["inn"]) % nm(d)), "<ul>%s</ul>" % lis if lis else "", e(near_url(d)), SP, e((syn(S["near"]) if has else S["inn"]) % nm(d)), e(S["note"]))
def mid_post(h, extra):
    pos = [m.start() for m in re.finditer(r"<h2", h)]
    return h if not extra else h[:pos[2]] + extra + h[pos[2]:] if len(pos) > 2 else h + extra

def blog():
    posts = load_posts()
    pub = [p for p in posts if p["status"] == "published"]
    for p in posts:
        draft = p["status"] != "published"
        d = next((x for x in DESTS if x["slug"] == p.get("dest")), None)
        more = [x for x in pub if x is not p][:3]
        langs = ["he"] + ([] if draft else [L for L in ("en", "fr") if L in p["tr"]])
        for L in langs:
            v = view(p, L); S = LGS[L]; cats = CATS if L == "he" else CATS_L[L]
            dest_cta = ""
            if d:
                dn = d["name"] if L == "he" else d["en"]
                ct = {"he": ("כל הכשר ב%s" % dn, "חב״ד, מסעדות בתעודה, זמני שבת ומלונות במרחק הליכה"),
                      "en": ("All the kosher info for %s" % dn, "Chabad, certified restaurants, Shabbat times and hotels within walking distance"),
                      "fr": ("Tout le casher à %s" % dn, "Beth Habad, restaurants certifiés, horaires de Chabbat et hôtels à distance de marche")}[L]
                dest_cta = f"""<a class="rcard dcta" href="{BASE}/d/{d['slug']}/"><div class="ph"><img src="{e(thumb(d['img']['u'], 500))}" alt="" loading="lazy"></div>
<b>{e(ct[0])}</b><small>{e(ct[1])}</small></a>"""
            banner = '<div class="note" style="border:2px dashed var(--pri);margin-top:12px"><b>טיוטה לאישור.</b> העמוד הזה לא מופיע באתר ולא בגוגל עד שיאושר.</div>' if draft else ""
            img = ""
            if p.get("image"):
                cr = '<a class="credit" href="%s" %s>%s: %s · %s</a>' % (e(p.get("image_src", "")), EXT, S["photo"], e(p.get("image_by", "")), e(p.get("image_lic", ""))) if p.get("image_by") else ""
                iu = p["image"]
                if "/thumb/" in iu and re.search(r"/\d+px-", iu):
                    sa = ' srcset="%s 480w, %s 720w, %s 960w, %s 1280w" sizes="(max-width:700px) 100vw, 1100px"' % (e(thumb(iu, 480)), e(thumb(iu, 720)), e(thumb(iu, 960)), e(thumb(iu, 1280)))
                    iu = thumb(iu, 1280)
                else:
                    sa = ""
                from PIL import Image
                wh = ""
                if "/assets/illus/" in iu:
                    _fp = os.path.join(ROOT, "src/illus", iu.split("/assets/illus/")[1].split("?")[0])
                    if os.path.exists(_fp):
                        _w, _h = Image.open(_fp).size
                        wh = ' width="%d" height="%d"' % (_w, _h)
                    cr = '<figcaption class="credit" style="font-family:system-ui,-apple-system,Arial,sans-serif">%s</figcaption>' % e(L3("איור שנוצר בבינה מלאכותית, לא צילום של המקום", "AI-generated illustration, not a photo of the place", "Illustration générée par IA, pas une photo du lieu"))
                img = '<figure class="pimg%s">%s<img src="%s"%s%s alt="%s" fetchpriority="high" decoding="async">%s</figure>' % (" pill" if "/assets/illus/" in iu else "", "", e(iu), sa, wh, e(v.get("image_alt", v["title"])), cr)
            body = f"""<div class="wrap">
<div class="apphead"><a class="iconbtn" href="{BASE}/blog/" aria-label="{S['back']}">{icon('back')}</a><span class="muted">{e(cats.get(p.get('category'), S['blog']))}</span><span style="width:44px"></span></div>
{banner}
<article class="post">
<h1 class="ptitle" style="margin-top:14px">{e(v['title'])}</h1>
<p class="rating">{l_date(p['date'], L)} · {v['minutes']} {S['read']} · <span>{S['checked']} {l_date(p.get('verified', p['date']), L)}</span></p>
{img}
<p class="lead">{e(v['description'])}</p>
{('<div class="tldr"><b>' + S['tldr'] + '</b><p>' + e(v['summary']) + '</p></div>') if v.get('summary') else ''}
<div class="prose pbody">{mid_post(v['body'], post_strip(p, d, L))}</div>
</article>
{book_block(p, d, L)}
{('<section class="sec"><h2>' + S['next'] + '</h2><div class="rail">' + dest_cta + '</div></section>') if dest_cta else ''}
<section class="sec accent"><div class="eyebrow">{S['guide_eyebrow']}</div><h2 style="margin-top:6px">{S['gtitle']}</h2><p>{S['gtext']}</p><a class="btn pri" href="{BASE}/my-guide/{('?d=' + d['slug']) if d else ''}">{S['gbtn']}</a></section>
{('<section class="sec"><h2>' + S['more'] + '</h2><div class="plist">' + ''.join(card_l(x, L) for x in more if (L == 'he' or L in x['tr'])) + '</div></section>') if more else ''}
</div>"""
            ld = [] if draft else [{
                "@context": "https://schema.org", "@type": "BlogPosting", "headline": v["title"], "description": v["description"],
                "datePublished": p["date"], "dateModified": p.get("verified", p["date"]), "inLanguage": "he",
                "mainEntityOfPage": URL + "/" + post_url(p), "image": p.get("image"),
                "author": {"@type": "Organization", "name": CFG["site_name"], "url": URL + "/"},
                "publisher": {"@type": "Organization", "name": CFG["site_name"], "logo": {"@type": "ImageObject", "url": URL + "/assets/logo-full.png"}},
                "wordCount": len(re.sub(r"<[^>]+>", " ", v["body"]).split()), "articleSection": cats.get(p.get("category"), "Blog"), "isAccessibleForFree": True,
                "isPartOf": {"@type": "Blog", "name": S["rss"], "url": URL + "/blog/"},
                "about": [{"@type": "Place", "name": "Thailand" if L != "he" else "תאילנד"}] + ([{"@type": "Place", "name": d["name"] if L == "he" else d["en"]}] if d else []),
                "speakable": {"@type": "SpeakableSpecification", "cssSelector": [".lead", ".tldr"]},
                **({"abstract": v["summary"]} if v.get("summary") else {}),
            }, breadcrumb([(S["blog"] if L != "he" else "בית", ""), (S["blog"], "blog/"), (v["title"], post_url(p))] if L == "he" else [("Home" if L == "en" else "Accueil", ""), (S["blog"], "blog/"), (v["title"], post_url(p))])]
            if L == "he" and ld: ld[-1] = breadcrumb([("בית", ""), ("בלוג", "blog/"), (p["title"], post_url(p))])
            if not draft:
                fq = re.search(r"<h2>(?:שאלות נפוצות|Frequently asked questions|FAQ|Questions fréquentes|FAQ)</h2>(.*?)(?=<h2>|\Z)", v["body"], re.S)
                if fq:
                    qa = [(re.sub(r"<[^>]+>", "", a).strip(), re.sub(r"<[^>]+>", " ", b).strip()) for a, b in re.findall(r"<h3>(.*?)</h3>(.*?)(?=<h3>|\Z)", fq.group(1), re.S)]
                    if qa: ld.append(faq_ld(qa))
                rows = re.findall(r"<tr>\s*<td><a href=\"[^\"]*query=([-0-9.]+),([-0-9.]+)\"[^>]*>(.*?)</a></td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>", v["body"], re.S)
                if rows:
                    ld.append({"@context": "https://schema.org", "@type": "ItemList", "name": v["title"], "numberOfItems": len(rows), "itemListElement": [
                        {"@type": "ListItem", "position": i + 1, "item": {"@type": p.get("listtype", "Restaurant"), "name": re.sub(r"<[^>]+>", "", n), **({"servesCuisine": re.sub(r"<[^>]+>", "", k)} if not p.get("listtype") else {}),
                         "geo": {"@type": "GeoCoordinates", "latitude": float(la), "longitude": float(lo)}}} for i, (la, lo, n, k, lv, _) in enumerate(rows)]})
            extra = '<meta name="robots" content="noindex,nofollow">\n' if draft else '<link rel="alternate" type="application/rss+xml" title="הבלוג של KohSher" href="%s/blog/feed.xml">\n' % URL
            wp = post_url(p).rstrip("/") if L == "he" else "_tr/%s/%s" % (L, post_url(p).rstrip("/"))
            write(wp, page(post_url(p), v["title"], v["description"], body, active="", jsonld=ld, extra_head=extra, og_img=p.get("image")))

    cats = sorted({p.get("category") for p in pub if p.get("category")})
    chips = '<div class="chips" data-chips="#plist"><button class="chip" data-f="all" aria-pressed="true">הכול</button>' + "".join('<button class="chip" data-f="%s" aria-pressed="false">%s</button>' % (c, e(CATS.get(c, c))) for c in cats) + "</div>"
    listing = "".join(post_card(p).replace('<a class="pcard"', '<a class="pcard" data-tags="%s"' % e(p.get("category", "")), 1) for p in pub)
    body = f"""<div class="wrap">
<div class="greet"><div><p class="muted">בלוג</p><h1>מהשטח</h1></div><a class="iconbtn" href="{BASE}/blog/feed.xml" aria-label="RSS">{icon('book')}</a></div>
{ill("blog", "יומן מסע פתוח עם ציורים של סירת לונגטייל ומקדש, קפה קר ומצלמה", "ill hero-ill")}
<p class="muted" style="margin:8px 0 0">כתבות מעשיות לטיול כשר בתאילנד: שבת, אוכל, יעדים ומה שחשוב לדעת לפני הטיסה. כל כתבה נבדקת מול מקורות לפני פרסום.</p>
<p class="note xl-only">{e(L3("הכתבות בבלוג כתובות כרגע בעברית בלבד.", "Blog articles are currently in Hebrew only.", "Les articles du blog sont pour l'instant uniquement en hébreu."))} <a href="{URL}/blog/">{e(L3("לבלוג בעברית", "Open the Hebrew blog", "Ouvrir le blog en hébreu"))}</a></p>
<div class="he-only">{chips}
<div class="plist" id="plist">{listing or '<p class="note">הכתבה הראשונה בדרך.</p>'}</div></div>
</div>"""
    write("blog", page("blog/", "בלוג: טיול כשר בתאילנד", "כתבות מעשיות על טיול כשר בתאילנד: שבת עם חב״ד, אוכל כשר, יעדים, ויזה ומה שחשוב לדעת לפני הטיסה.", body, active="",
                       extra_head='<link rel="alternate" type="application/rss+xml" title="הבלוג של KohSher" href="%s/blog/feed.xml">\n' % URL))
    for L in ("en", "fr"):
        trp = [x for x in pub if L in x["tr"]]
        if not trp: continue
        S = LGS[L]; cl = CATS_L[L]
        cs = sorted({x.get("category") for x in trp if x.get("category")})
        chips_l = '<div class="chips" data-chips="#plist"><button class="chip" data-f="all" aria-pressed="true">%s</button>' % S["all"] + "".join('<button class="chip" data-f="%s" aria-pressed="false">%s</button>' % (c, e(cl.get(c, c))) for c in cs) + "</div>"
        lst = "".join(card_l(x, L).replace('<a class="pcard"', '<a class="pcard" data-tags="%s"' % e(x.get("category", "")), 1) for x in trp)
        gr = {"en": ("Blog", "From the field", "Practical articles for a kosher trip to Thailand: Shabbat, food, destinations and what to know before you fly. Every article is checked against sources before publishing.", "Blog: kosher travel in Thailand", "Practical articles on kosher travel in Thailand: Shabbat with Chabad, kosher food, destinations, visa and what to know before you fly."),
              "fr": ("Blog", "Depuis le terrain", "Articles pratiques pour un voyage casher en Thaïlande : Chabbat, nourriture, destinations et ce qu'il faut savoir avant le départ. Chaque article est vérifié auprès des sources avant publication.", "Blog : voyage casher en Thaïlande", "Articles pratiques sur le voyage casher en Thaïlande : Chabbat avec Habad, cuisine casher, destinations, visa et ce qu'il faut savoir avant le départ.")}[L]
        bl = f"""<div class="wrap">
<div class="greet"><div><p class="muted">{gr[0]}</p><h1>{gr[1]}</h1></div><a class="iconbtn" href="{BASE}/blog/feed.xml" aria-label="RSS">{icon('book')}</a></div>
{ill("blog", "Open travel journal with drawings of a longtail boat and a temple, iced coffee and a camera", "ill hero-ill")}
<p class="muted" style="margin:8px 0 0">{e(gr[2])}</p>
{chips_l}
<div class="plist" id="plist">{lst}</div>
</div>"""
        write("_tr/%s/blog" % L, page("blog/", gr[3], gr[4], bl, active="", extra_head='<link rel="alternate" type="application/rss+xml" title="KohSher blog" href="%s/blog/feed.xml">\n' % URL))
    # RSS
    from email.utils import format_datetime
    from datetime import datetime, timezone
    items = "".join("<item><title>%s</title><link>%s/%s</link><guid>%s/%s</guid><pubDate>%s</pubDate><description>%s</description></item>\n" % (
        e(p["title"]), URL, post_url(p), URL, post_url(p), format_datetime(datetime.fromisoformat(p["date"]).replace(hour=7, tzinfo=timezone.utc)), e(p["description"])) for p in pub[:30])
    rss = '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>KohSher - הבלוג</title><link>%s/blog/</link><description>טיול כשר בתאילנד</description><language>he</language>\n%s</channel></rss>\n' % (URL, items)
    open(os.path.join(OUT, "blog", "feed.xml"), "w", encoding="utf-8").write(rss)
    return pub

def notfound():
    body = f"""<div class="wrap prose" style="padding:40px 14px">{ill("lost", "שלט עץ עם חיצים ריקים, מפה ומצפן על חוף טרופי", "ill hero-ill")}<h1 style="font-size:40px">העמוד לא נמצא</h1>
<p>אולי הקישור השתנה. נסו מהיעדים:</p><p>{' · '.join('<a href="%s/d/%s/">%s</a>' % (BASE, d['slug'], e(d['name'])) for d in DESTS)}</p></div>"""
    write("404.html", page("404.html", "העמוד לא נמצא", "העמוד לא נמצא", body, active=""))

# ---------- assets & machine files ----------
def assets():
    a = os.path.join(OUT, "assets"); os.makedirs(a, exist_ok=True)
    for f in ["style.css", "chat.css", "chat.js", "app.js", "guide.js", "pack.js", "t.js", "film.js"]:
        shutil.copy(os.path.join(ROOT, "src", f), os.path.join(a, f))
    region_name = {r: REGIONS[r]["name"] for r in REGIONS}
    data = {
        "updated": UPD_HE,
        "dests": [{"slug": d["slug"], "name": d["name"], "en": d["en"], "url": URL + "/d/%s/" % d["slug"], "lat": d["lat"], "lon": d["lon"], "regionName": region_name[d["region"]], "img": thumb(d["img"]["u"], 960), "kit": kit_data(d["slug"])} for d in DESTS],
        "food": [{k: f.get(k) for k in ["dest", "name", "kind", "level", "phone", "hours", "addr"]} for f in P["food"]],
        "shops": [{k: f.get(k) for k in ["dest", "name", "kind", "level", "phone", "hours", "addr"]} for f in P["shops"]],
        "chabad": [{k: c.get(k) for k in ["dest", "name", "rabbi", "addr", "phone", "services"]} for c in P["chabad"]],
        "attr": [{"dest": x["dest"], "name": x["name"], "time": x.get("time"), "tip": x.get("tip"), "url": attr_url(x), "bk": bool(x.get("klook")), "img": thumb((x.get("img") or {}).get("u", ""), 500) if x.get("img") else ""} for x in ATTR],
        "site": URL, "hotels": [{"dest": h["dest"], "name": h["name"], "tier": h["tier"], "walk": walk_label(h),
                    "booking": booking_hotel(h["booking_slug"]), "img": hotel_img(h), "info": h.get("fit") or ""} for h in P["hotels"]],
    }
    js = "window.KT_DATA=%s;window.KT_DEST=KT_DATA.dests;" % json.dumps(data, ensure_ascii=False)
    open(os.path.join(a, "data.js"), "w", encoding="utf-8").write(js)
    for f in ["logo-mark.png", "logo-full.png", "icon-512.png", "favicon-64.png", "favicon-32.png", "apple-touch-icon.png", "thailand-map.webp", "thailand-map.jpg", "thailand-map-en.webp", "thailand-map-en.jpg", "thailand-map-fr.webp", "thailand-map-fr.jpg", "tier-budget.svg", "tier-mid.svg", "tier-luxury.svg"] + ["ic-%s.svg" % x for x in ("flight", "transfer", "scooter", "car", "esim", "ticket", "tours")]:
        shutil.copy(os.path.join(ROOT, "src/brand", f), os.path.join(a, f))
    shutil.copy(os.path.join(ROOT, "src/brand/favicon-32.png"), os.path.join(OUT, "favicon.ico"))
    shutil.copytree(os.path.join(ROOT, "src/illus"), os.path.join(a, "illus"), dirs_exist_ok=True)
    shutil.copytree(os.path.join(ROOT, "src/fonts"), os.path.join(a, "fonts"), dirs_exist_ok=True)
    shutil.copytree(os.path.join(ROOT, "src/film"), os.path.join(a, "film"), dirs_exist_ok=True)
    if os.path.isdir(os.path.join(ROOT, "src/attr")): shutil.copytree(os.path.join(ROOT, "src/attr"), os.path.join(a, "attr"), dirs_exist_ok=True)
    if os.path.exists(os.path.join(ROOT, "src/brand/og.jpg")):
        shutil.copy(os.path.join(ROOT, "src/brand/og.jpg"), os.path.join(a, "og.jpg"))
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    if not CFG["base_path"]:
        open(os.path.join(OUT, "CNAME"), "w").write(CFG["base_url"].split("://")[1] + "\n")

INDEXNOW_KEY = "030c7e0f554cf7b5e22898add4a905c3"

LM_FILE = os.path.join(ROOT, "data/lastmod.json")
def _page_hash(path):
    f = os.path.join(OUT, path, "index.html") if path else os.path.join(OUT, "index.html")
    if not os.path.exists(f): return None
    h = open(f, encoding="utf-8").read()
    h = re.sub(r"\?v=[0-9a-f]{8}", "", h)
    for s in (UPD, UPD_HE): h = h.replace(s, "")
    return hashlib.md5(h.encode("utf-8")).hexdigest()
def lastmod_for(path, state, today):
    """lastmod אמיתי: התאריך משתנה רק כשתוכן העמוד השתנה."""
    hv = _page_hash(path)
    if hv is None: return UPD
    cur = state.get(path)
    if not cur or cur["h"] != hv: state[path] = {"h": hv, "d": today}
    return state[path]["d"]

def _pl(n, one, many=None):
    return "%d %s" % (n, one if n == 1 else (many or one + "s"))

def machine(pub=()):
    _state = json.load(open(LM_FILE, encoding="utf-8")) if os.path.exists(LM_FILE) else {}
    import datetime as _dtm; _today = _dtm.date.today().isoformat()
    urls = ["", "kashrut/", "info/", "shabbat/", "my-guide/", "join/", "about/", "blog/", "accessibility/", "privacy/", "terms/", "etiquette/"] + ["d/%s/" % d["slug"] for d in DESTS] + ["chabad/%s/" % c["slug"] for c in P["chabad"]] + ["%s/" % k for k in HOLI] + ["packing-list/", "hotels/"] + sorted(hurl(h) for h in P["hotels"] if hurl(h)) + sorted(u for u in HE_ONLY if u.endswith("/attractions/") and not APAGES[u.split("/")[1]].get("draft")) + sorted(u for u in HE_ONLY if u.count("/") == 4 and "/attractions/" in u) + sorted(u for u in HE_ONLY if u.endswith("/airport-transfer/")) + [post_url(p) for p in pub]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
    lm = {post_url(p): p.get("verified", p["date"]) for p in pub}
    def alt(u):
        return ('<xhtml:link rel="alternate" hreflang="he" href="%s/%s"/>' % (URL, u) + "".join('<xhtml:link rel="alternate" hreflang="%s" href="%s/%s/%s"/>' % (l, URL, l, u) for l in LANGS)
                + '<xhtml:link rel="alternate" hreflang="x-default" href="%s/%s"/>' % (URL, u))
    for u in urls:
        bi = (u not in lm or u in TR_POSTS) and u not in HE_ONLY
        sm += "<url><loc>%s/%s</loc><lastmod>%s</lastmod>%s</url>\n" % (URL, u, lm.get(u) or lastmod_for(u, _state, _today), alt(u) if bi else "")
        if bi:
            for l in LANGS: sm += "<url><loc>%s/%s/%s</loc><lastmod>%s</lastmod>%s</url>\n" % (URL, l, u, lastmod_for(l + "/" + u, _state, _today), alt(u))
    json.dump(_state, open(LM_FILE, "w", encoding="utf-8"), indent=0, sort_keys=True)
    sm += "</urlset>\n"
    open(os.path.join(OUT, "sitemap.xml"), "w").write(sm)
    bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Google-Extended", "Applebot-Extended", "CCBot", "Bingbot"]
    rb = "".join("User-agent: %s\nAllow: /\n\n" % b for b in bots) + "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % URL
    open(os.path.join(OUT, "robots.txt"), "w").write(rb)
    lines = ["# KohSher - Kosher Thailand (כל מה שכשר בתאילנד)", "",
             "> Independent Hebrew, English and French guide for kosher-keeping travelers in Thailand: Chabad Houses, certified kosher restaurants with their kashrut level, Shabbat times, and hotels within walking distance of Chabad. Last verified %s." % UPD, "",
             "KohSher is a Hebrew-language source (with English and French versions) for kosher food and Chabad Houses in Thailand: every Chabad House and synagogue with its own page, and every certified kosher restaurant marked with its kashrut level. Main pages: a page for each Chabad House under %s/chabad/... (listed below) and all kosher restaurants by destination at %s/blog/kosher-restaurants-thailand/." % (URL, URL), "",
             "Kashrut levels used on the site: 'mehadrin' = Thai Kashrut Services / Chabad Thailand (chalav Yisrael); 'igud' = Igud HaRabanim, a private Israeli body that allows chalav akum. Places with doubtful or unconfirmed supervision are not listed.", "",
             "## Key facts (as of %s)" % UPD,
             "- Entry for Israelis: from 15 September 2026, Israeli passport holders get 30 days visa-free in Thailand (previously 60). Every traveler must fill the free Thailand Digital Arrival Card (TDAC) on the official site, up to 3 days before arrival. Source: %s/en/info/" % URL,
             "- Jewish community: %d Chabad Houses and community synagogues across %d destinations (Chabad Houses: %s; plus %s). Source: %s/en/shabbat/" % (len(P["chabad"]), len({c["dest"] for c in P["chabad"]}), ", ".join(dname(c["dest"])["en"] + (" (Khao San)" if c["slug"] == "bangkok-khao-san" else "") for c in P["chabad"] if "חב״ד" in c["name"]), ", ".join("%s in %s" % (TRL(c["name"], "en"), dname(c["dest"])["en"]) for c in P["chabad"] if "חב״ד" not in c["name"]), URL),
             "- Kosher food: %d listed places (restaurants, cafés, bakeries), of which %d have verified supervision: %d Mehadrin (Chabad / Thai Kashrut Services) and %d Igud HaRabanim - plus %d places to buy kosher groceries. Source: %s/en/kashrut/" % (len(P["food"]), sum(f.get("level") != "verify" for f in P["food"]), sum(f.get("level") == "mehadrin" for f in P["food"]), sum(f.get("level") == "igud" for f in P["food"]), len(P.get("shops", [])), URL),
             "- Kashrut levels: Mehadrin = chalav Yisrael milk, glatt (chalak) meat and a mashgiach on site, under Chabad Thailand / Thai Kashrut Services. Igud HaRabanim = a private Israeli supervision that allows regular (non-supervised) milk. Always ask to see a valid certificate. Source: %s/en/kashrut/" % URL,
             "- Shabbat meals: offered at %s. Register in advance, usually by WhatsApp. Source: %s/en/shabbat/" % ("; ".join("%s (%s)" % (TRL(c["name"], "en"), dname(c["dest"])["en"]) for c in P["chabad"] if any("סעודות שבת" in x for x in c.get("services", []))), URL), "",
             "## Destinations"]
    for d in DESTS:
        lines.append("- [%s / %s](%s/d/%s/): %s, %s, %s. Attractions: %s/d/%s/attractions/" % (d["en"], d["name"], URL, d["slug"], _pl(len(by_dest("food", d["slug"])), "certified food place"), _pl(len(by_dest("chabad", d["slug"])), "Chabad House/community", "Chabad Houses/communities"), _pl(len(by_dest("hotels", d["slug"])), "hotel reviewed", "hotels reviewed"), URL, d["slug"]))
    lines += ["", "## Chabad Houses and synagogues (Hebrew)"] + ["- [%s / %s](%s/chabad/%s/): %s, %s" % (TRL(c["name"], "en"), c["name"], URL, c["slug"], dname(c["dest"])["en"], TRL(c["addr"], "en")) for c in P["chabad"]] + [
              "- [All Chabad Houses in Thailand by destination](%s/blog/chabad-houses-thailand/)" % URL]
    lines += ["", "## Kosher restaurants",
              "- [Kosher restaurants in Thailand: all certified places by destination, with kashrut level (Hebrew)](%s/blog/kosher-restaurants-thailand/)" % URL]
    lines += ["", "## Guides",
              "- [Kashrut levels in Thailand](%s/kashrut/)" % URL,
              "- [Visa and entry for Israelis: 30 days visa-free from 15 Sep 2026, TDAC required](%s/info/)" % URL,
              "- [Shabbat times and Chabad Shabbat meals](%s/shabbat/)" % URL,
              "- [Shabbat-friendly hotels in Thailand: walking minutes to Chabad or a synagogue, regular keys, staff help](%s/hotels/)" % URL,
              "- [Etiquette in Thailand for Israeli travelers](%s/etiquette/)" % URL,
              "- [Personal PDF guide builder](%s/my-guide/)" % URL, ""]
    if pub:
        lines += ["## Blog (Hebrew)"] + ["- [%s](%s/%s): %s" % (p["title"], URL, post_url(p), p.get("summary") or p["description"]) for p in pub[:40]] + [""]
    lines += ["## Attractions pages (Hebrew)"] + ["- [%s](%s/d/%s/attractions/): %s" % (APAGES[k]["title"], URL, k, APAGES[k]["desc"]) for k in APAGES if not APAGES[k].get("draft")] + [""]
    lines += ["## English version", "The full site is also available in English under %s/en/ (same data, same kashrut labels)." % URL,
              "- [Home (English)](%s/en/)" % URL] + ["- [Kosher %s (English)](%s/en/d/%s/)" % (d["en"], URL, d["slug"]) for d in DESTS] + [
              "- [Kashrut levels (English)](%s/en/kashrut/)" % URL, "- [Practical Thailand guide (English)](%s/en/info/)" % URL,
              "- [Shabbat times (English)](%s/en/shabbat/)" % URL, "- [Shabbat-friendly hotels in Thailand (English)](%s/en/hotels/)" % URL, "- [Etiquette (English)](%s/en/etiquette/)" % URL, "",
              "## Version française", "Le site complet existe aussi en français sous %s/fr/ (mêmes données, mêmes labels de cacherout)." % URL,
              "- [Accueil (français)](%s/fr/)" % URL] + ["- [%s casher (français)](%s/fr/d/%s/)" % (d["en"], URL, d["slug"]) for d in DESTS] + [
              "- [Niveaux de cacherout](%s/fr/kashrut/)" % URL, "- [Guide pratique de la Thaïlande](%s/fr/info/)" % URL,
              "- [Horaires de Chabbat](%s/fr/shabbat/)" % URL, "- [Hôtels pour Chabbat en Thaïlande](%s/fr/hotels/)" % URL, "- [Savoir-vivre en Thaïlande](%s/fr/etiquette/)" % URL, ""]
    lines += ["## Site", "- [About and affiliate disclosure](%s/about/)" % URL, "- [Accessibility statement](%s/accessibility/)" % URL,
              "- [Privacy policy](%s/privacy/)" % URL, "- [Terms of use](%s/terms/)" % URL, "- [Full data for LLMs](%s/llms-full.txt)" % URL, "- [Full data for LLMs - English](%s/en/llms-full.txt)" % URL, "- [Données complètes pour LLM - français](%s/fr/llms-full.txt)" % URL,
              "", "Contact: %s" % CFG.get("contact_email", ""), ""]
    open(os.path.join(OUT, "llms.txt"), "w", encoding="utf-8").write("\n".join(lines))
    # llms-full.txt: כל הנתונים במבנה טקסט שמודלי שפה יכולים לצטט
    LVN = {"mehadrin": "Mehadrin - Chabad Thailand (Thai Kashrut Services)", "igud": "Regular - Igud HaRabanim", "verify": "To verify", "products": "Packaged products with a recognized hechsher - check each item"}
    F = ["# KohSher - full data (Kosher Thailand)", "",
         "Source: %s - independent guide (Hebrew, English, French) for kosher-keeping travelers in Thailand. Data verified %s. Always check a valid kashrut certificate on site." % (URL, UPD), ""]
    for d in DESTS:
        G = GUIDES[d["slug"]]
        F += ["## %s (%s) - %s/d/%s/" % (d["en"], d["name"], URL, d["slug"]), "", d["intro"], "",
              "When to go: " + G["season"], "Getting there: " + d["getting"], "Getting around: " + G["around"],
              "Shabbat: " + d["shabbat"], "Mikveh: " + (d.get("mikveh") or "none known"), "Kosher food beyond restaurants: " + G["food"], "", "### Chabad / synagogues"]
        for c in by_dest("chabad", d["slug"]):
            F.append("- %s | %s | phone %s | services: %s" % (c["name"], c["addr"], c.get("phone") or "-", ", ".join(c["services"])))
        fd = by_dest("food", d["slug"])
        if fd:
            F += ["", "### Certified kosher food"]
            for f in fd:
                F.append("- %s | %s | %s | supervision: %s | %s | phone %s | hours %s" % (f["name"], f["kind"], LVN[f["level"]], f.get("sup") or "-", f["addr"], f.get("phone") or "-", f.get("hours") or "-"))
        sh = by_dest("shops", d["slug"])
        if sh:
            F += ["", "### Kosher shops and supermarkets"]
            for f in sh:
                F.append("- %s | %s | %s | %s | %s | phone %s%s" % (f["name"], f["kind"], LVN[f["level"]], f.get("sup") or "-", f["addr"], f.get("phone") or "-", (" | " + f["note"]) if f.get("note") else ""))
        hs = sorted(by_dest("hotels", d["slug"]), key=lambda h: (nearest(h) or (9e9,))[0])
        if hs:
            F += ["", "### Hotels near Chabad (sorted by estimated walking distance)"]
            for h in hs:
                F.append("- %s | %s | %s | %s" % (h["name"], h["tier"], walk_label(h), h["info"] + (" " + HCONF[h["booking_slug"]]["card"][0] if h["booking_slug"] in HCONF else "")))
            F += ["", "Source: %s/hotels/" % URL]
        F += ["", "### Where to stay"] + ["- %s: %s" % (a, b) for a, b in G["stay"]]
        if d["slug"] in APAGES:
            A_ = APAGES[d["slug"]]
            F += ["", "### Top attractions (Hebrew page: %s/d/%s/attractions/)" % (URL, d["slug"])] + ["- %s | %s | %s | best: %s | kids: %s | %s" % (it["h"], it["area"], it["time"], it["when"], it["kids"], it["body"]) for it in A_["items"]]
        F += ["", "### FAQ"] + ["Q: %s\nA: %s" % (q, a) for q, a in G["faq"]] + [""]
    open(os.path.join(OUT, "llms-full.txt"), "w", encoding="utf-8").write("\n".join(F))
    # IndexNow
    open(os.path.join(OUT, INDEXNOW_KEY + ".txt"), "w").write(INDEXNOW_KEY)

# ---------- English version (docs/en) ----------
LANGS = {
    "en": {"file": "data/en.json", "og": "en_US", "booking": ".en-gb.html", "map": "thailand-map-en.", "label": "EN", "name": "English",
           "wa": ("Hi, I found you through KohSher.com", "Hi, I found you through KohSher.com. I'd like to register for a Shabbat meal. Number of guests: "),
           "regions": {"north": "The North", "central": "Central", "gulf": "Gulf of Thailand", "andaman": "Andaman Sea"}},
    "fr": {"file": "data/fr.json", "og": "fr_FR", "booking": ".fr.html", "map": "thailand-map-fr.", "label": "FR", "name": "Français",
           "wa": ("Bonjour, je vous ai trouvés via KohSher.com", "Bonjour, je vous ai trouvés via KohSher.com. Je souhaite m'inscrire au repas de Chabbat. Nombre de personnes : "),
           "regions": {"north": "Le Nord", "central": "Le Centre", "gulf": "Golfe de Thaïlande", "andaman": "Mer d'Andaman"}},
}

# תוכן ייעודי לקהל הצרפתי (יהודי צרפת ועולים דוברי צרפתית). מוזרק רק לעמודי fr, אחרי התרגום.
def FR_X():
    fp, ft = fly_attr("PAR-BKK-r"), fly_attr("TLV-BKK-r")
    return {
    "home": f"""<div class="card frwel"><span class="eyebrow">Bienvenue</span><h2>Vous partez de France ou d'Israël ?</h2>
<p>De Paris, Lyon, Marseille ou Nice, ou d'Israël après votre alya : KohSher est fait pour les voyageurs qui gardent la cacherout et le Chabbat, en famille comme entre amis. Les adresses casher, les Beth Habad et les hôtels à distance de marche, tout au même endroit.</p>
<div class="frcols"><div><h3>Depuis la France</h3><ul><li>Vols directs Paris-CDG - Bangkok, environ 11 h</li><li>Passeport français : 30 jours sans visa</li><li>Décalage : +6 h en hiver, +5 h en été</li></ul><a class="btn pri ic ic-flight" {fp} {SP}>Vols Paris - Bangkok</a></div>
<div><h3>Depuis Israël</h3><ul><li>Vols directs Tel-Aviv - Bangkok</li><li>Passeport israélien : 30 jours sans visa</li><li>Décalage : +5 h en hiver, +4 h en été</li></ul><a class="btn pri ic ic-flight" {ft} {SP}>Vols Tel-Aviv - Bangkok</a></div></div>
<p class="small">Au Beth Habad, on parle surtout hébreu et anglais. Quelques mots d'hébreu aident, et l'accueil est chaleureux dans tous les cas. Repère cacherout : <b>Mehadrin Habad</b> = halav Israël et viande glatt, le niveau le plus strict sur place. <a href="{BASE}/kashrut/">Les niveaux expliqués</a></p></div>""",
    "info": f"""<div class="card frwel"><h2>Voyageurs francophones : l'essentiel</h2><ul>
<li><b>Passeport français :</b> depuis le 15 septembre 2026, 30 jours sans visa (au lieu de 60). Prolongation possible de 30 jours au bureau de l'immigration, pour environ 1 900 bahts.</li>
<li><b>Franco-israéliens :</b> pour Israël, sortez et rentrez avec le passeport israélien. En Thaïlande, présentez le même passeport à l'entrée et à la sortie, et remplissez le TDAC avec ce passeport.</li>
<li><b>Vols depuis Paris :</b> vols directs Paris-CDG - Bangkok, environ 11 h. Thai Airways propose deux vols par jour depuis le 1er décembre 2026. <a {fp} {SP}>Comparer les prix</a></li>
<li><b>Repas casher à bord :</b> demandez le repas casher (code KSML) au moins 48 h avant le vol et reconfirmez-le à l'enregistrement.</li>
<li>La suite de cette page est écrite d'abord pour les départs d'Israël : les règles de visa détaillées plus bas concernent le passeport israélien.</li></ul></div>""",
    }

def make_en(L="en"):
    LC = LANGS[L]
    import sys, re as _re
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    from i18n import translate_doc, nmask, nunmask, HE
    from bs4 import BeautifulSoup, NavigableString
    from urllib.parse import urlsplit, parse_qs, quote_plus as qp, unquote_plus
    table = json.load(open(os.path.join(ROOT, LC["file"]), encoding="utf-8"))
    for _he, _tr in AUTO.items():
        _v = _tr[0] if L == "en" else _tr[1]
        if "{n0}" in _he: table[_he] = _v; continue
        _k, _kn = nmask(_he)
        if "{n0}" in _v or not _kn: table[_k] = _v; continue
        # ממסכים בתרגום רק מספרים שמופיעים גם במקור, לפי הסדר; מספר שקיים רק בתרגום נשאר כמו שהוא
        _used = set()
        def _mrep(m, _kn=_kn, _used=_used):
            for i, x in enumerate(_kn):
                if x == m.group(0) and i not in _used: _used.add(i); return "{n%d}" % i
            return m.group(0)
        table[_k] = _re.sub(r"\d+", _mrep, _v)
    for _k in [k for k in table if k.endswith(" | KohSher")]:
        table.setdefault(_k[:-10], table[_k][:-10] if table[_k].endswith(" | KohSher") else table[_k])
    TAIL = {}
    for _k, _v in table.items():
        if _k.startswith("<0>") and "</0> " in _k and "</0>" in _v and _k.count("<") == 2:
            _tv = _v.split("</0>", 1)[1].strip(); TAIL.setdefault(_k.split("</0> ", 1)[1], _tv[:1].upper() + _tv[1:])
    def tr_text(t):
        if not t or not HE.search(t): return t
        k, nums = nmask(t.strip())
        if k in table: return nunmask(table[k], nums)
        if k in TAIL: return nunmask(TAIL[k], nums)
        return _re.sub(r"\s+", " ", HE.sub("", t)).strip() if HE.search(t) else t
    PHRASES = sorted({x[k] for x in P["food"] + P["chabad"] + P["shops"] for k in ("name", "addr") if x.get(k) and HE.search(x[k])}, key=len, reverse=True)
    WA_EN = {WA_HELLO: LC["wa"][0], WA_HELLO + ". אשמח להירשם לסעודת שבת. מספר סועדים: ": LC["wa"][1]}
    def fix_href(h):
        if "tally.so/r/" in h:
            m = _re.search(r"tally\.so/r/(\w+)", h); fid = m.group(1)
            nid = CFG["forms"].get("i18n", {}).get(fid, {}).get(L)
            if nid: h = h.replace(fid, nid).replace("lang=he", "lang=" + L)
            return h
        if h.startswith("https://wa.me/") and "text=" in h:
            base, q = h.split("?", 1); t = unquote_plus(parse_qs(q).get("text", [""])[0])
            return base + "?text=" + qp(WA_EN.get(t, tr_text(t)))
        if h.startswith("https://www.google.com/maps/search/") and "query=" in h:
            base, q = h.split("query=", 1); q = unquote_plus(q); base = base.replace("hl=iw", "hl=" + L)
            for ph in PHRASES:
                if ph in q: q = q.replace(ph, tr_text(ph))
            return base + "query=" + qp(tr_text(q))
        if "booking.com/" in h:
            return h.replace(".he.html", LC["booking"])
        if "tp.media/r?" in h or "12go.asia/" in h:
            return partner_lang(h, L)
        if h.startswith(URL + "/") and not any(h.startswith(URL + "/%s/" % x) for x in LANGS) and not h.startswith(URL + "/assets/") and "." not in h[len(URL):].split("/")[-1].split("#")[0]:
            return URL + "/" + L + h[len(URL):]
        if h.startswith(BASE + "/") and not any(h.startswith(BASE + "/%s/" % x) for x in LANGS) and not h.startswith(BASE + "/assets/"):
            last = h[len(BASE):].split("#")[0].split("?")[0].split("/")[-1]
            pth = h[len(BASE) + 1:].split("#")[0].split("?")[0]
            if pth in HE_ONLY or (pth.startswith("blog/") and pth != "blog/" and pth not in TR_POSTS): return h
            if "." not in last: return BASE + "/" + L + h[len(BASE):]
        return h
    missing = set(); n = 0
    pages = []
    for root, dirs, files in os.walk(OUT):
        rel = os.path.relpath(root, OUT)
        if rel.split(os.sep)[0] in LANGS or rel.startswith("assets") or "draft-" in rel or rel.split(os.sep)[0] == "_tr": continue
        if rel.startswith("blog" + os.sep) or rel == "blog": continue
        if rel.replace(os.sep, "/") + "/" in HE_ONLY: continue  # הבלוג נבנה בנפרד לכל שפה (_tr)
        for f in files:
            if f.endswith(".html"): pages.append((os.path.join(rel, f), os.path.join(OUT, rel, f)))
    _trd = os.path.join(OUT, "_tr", L)
    for root, dirs, files in os.walk(_trd):
        for f in files:
            if f.endswith(".html"): pages.append((os.path.relpath(os.path.join(root, f), _trd), os.path.join(root, f)))
    for relf, src in pages:
        soup = BeautifulSoup(open(src, encoding="utf-8").read(), "lxml")
        for _x in soup.select(".he-only"): _x.decompose()
        path = "" if relf == "index.html" else (relf[:-len("index.html")] if relf.endswith("index.html") else relf)
        path = path.replace(os.sep, "/").lstrip("./") if path not in ("", ".") else ""
        translate_doc(soup, table, missing)
        if L == "fr":
            # יציאה מפריז כברירת מחדל בכרטיסי טיסה כלליים (לא באלה שמדברים במפורש על ישראל)
            for _el in soup.find_all(attrs={"data-fly": True}):
                if _el["data-fly"].startswith("TLV-") and not re.search(r"Isra|Tel", _el.get_text()):
                    _el["data-fly"] = "PAR-" + _el["data-fly"][4:]
                    if _el.get("href"): _el["href"] = _el["href"].replace("/search/TLV", "/search/PAR").replace("%2Fsearch%2FTLV", "%2Fsearch%2FPAR")
            # טיפוגרפיה צרפתית: רווח צר לא שביר לפני : ; ? !
            for _t in soup.find_all(string=True):
                if _t.parent.name in ("script", "style"): continue
                _NX = r"(?=[A-ZÉ]|comité |centre |restaurant |site )"
                if _re.search(r"\b(?:à|de) le " + _NX, _t):
                    _new = _re.sub(r"\bde le " + _NX, "du ", _re.sub(r"\bà le " + _NX, "au ", str(_t)))
                    _ns = NavigableString(_new); _t.replace_with(_ns); _t = _ns
                if not _re.search(r" [:;?!»]|« ", _t): continue
                _t.replace_with(_re.sub(r"« ", "«\u00a0", _re.sub(r" »", "\u00a0»", _re.sub(r" ([:;?!])(?=\s|$|<|\W)", "\u202f\\1", str(_t)))))
        _fx = FR_X() if L == "fr" else {}
        for _x in soup.select(".fr-only"):
            k = _x.get("data-fr")
            if L == "fr" and k in _fx: _x.replace_with(BeautifulSoup(_fx[k].replace(" ?", "\u202f?").replace(" :", "\u00a0:"), "html.parser"))
            else: _x.decompose()
        soup.html["lang"] = L; soup.html["dir"] = "ltr"
        for b in soup.find_all(attrs={"dir": "rtl"}):
            if not HE.search(b.get_text()): b["dir"] = "ltr"
        for el in soup.find_all(href=True):
            if el.name == "link" and el.get("hreflang"): continue
            if el.name == "link" and el.get("rel") and "canonical" in el["rel"]: el["href"] = URL + "/" + L + "/" + path; continue
            el["href"] = fix_href(el["href"])
        for el in soup.find_all(attrs={"data-raw": True}): el["data-raw"] = fix_href(el["data-raw"])
        for el in soup.find_all(attrs={"data-base": True}): el["data-base"] = BASE + "/" + L
        for m in soup.find_all("meta"):
            if m.get("property") == "og:url": m["content"] = URL + "/" + L + "/" + path
            if m.get("property") == "og:locale": m["content"] = LC["og"]
            if m.get("property") == "og:locale:alternate" and m.get("content") == LC["og"]: m["content"] = "he_IL"
        for el in soup.find_all(["img", "source"]):
            for at in ("src", "srcset"):
                if el.get(at) and "/assets/thailand-map." in el[at]: el[at] = el[at].replace("/assets/thailand-map.", "/assets/" + LC["map"])
        for sc in soup.find_all("script", src=True):
            sc["src"] = sc["src"].replace("/assets/data.js", "/assets/data.%s.js" % L)
        for _a in soup.find_all("a", href="https://greekosher.com/"): _a["href"] = "https://greekosher.com/%s/" % L
        for _a in soup.find_all("a", href="https://shabbatmap.com/"): _a["href"] = "https://shabbatmap.com/%s/" % L
        for sc in soup.find_all("script", type="application/ld+json"):
            txt = sc.string
            txt = _re.sub(r'"(https://kohsher\.com)/(?!en/|fr/|assets/)([^"]*)"', lambda m: '"%s/%s/%s"' % (m.group(1), L, m.group(2)) if "." not in m.group(2).split("/")[-1] else m.group(0), txt)
            txt = txt.replace(".he.html", LC["booking"])
            txt = txt.replace('"inLanguage": "he"', '"inLanguage": "%s"' % L).replace('"he-IL"', '"%s"' % L)
            sc.string = txt
        for sc in soup.find_all("script", src=False):
            if sc.string and "my-guide" in (sc.string or ""): pass
        sws = soup.find_all("a", class_="langsw")
        for sw in sws:
            tl = sw.get("hreflang")
            if tl == L:
                sw["href"] = BASE + "/" + path; sw["hreflang"] = "he"; sw["lang"] = "he"; sw.string = "עברית"
        if relf == "404.html":
            pass
        outp = os.path.join(OUT, L, relf)
        os.makedirs(os.path.dirname(outp), exist_ok=True)
        def _trim(t, n, title=False):
            t = " ".join(t.split())
            if len(t) <= n: return t
            c = t[:n]
            for sep in ([":", " - ", ","] if title else [". ", "; ", ", "]):
                i = c.rfind(sep)
                if i >= (30 if title else 90): return c[:i].rstrip(" .,;:-") + ("" if title or sep == ". " else "…") + ("." if (not title and sep == ". ") else "")
            i = c.rfind(" ")
            return c[:i].rstrip(" .,;:-") + "…"
        _tt = soup.find("title")
        if _tt and _tt.string:
            _tx = _tt.string
            if len(_tx) > 70 and _tx.endswith(" | KohSher"): _tx = _tx[:-10]
            _tt.string = _trim(_tx, 70, True)
        for _m in soup.find_all("meta"):
            if (_m.get("name") in ("description", "twitter:description") or _m.get("property") == "og:description") and _m.get("content"):
                _m["content"] = _trim(_m["content"], 160)
        _o = "<!doctype html>\n" + str(soup.html)
        _o = re.sub(r'<title>(.*?) \| KohSher</title>', lambda m: m.group(0) if len(html.unescape(m.group(0)[7:-8])) <= 65 else '<title>%s</title>' % m.group(1), _o, count=1)
        open(outp, "w", encoding="utf-8").write(_o)
        n += 1
    # llms-full בשפת היעד
    def tr_part(x):
        if not HE.search(x): return x
        m = _re.match(r"^(\s*(?:[-#]+\s*)?)(.*?)(\s*)$", x, _re.S)
        pre, core, post = m.group(1), m.group(2), m.group(3)
        if core.startswith("Q: ") or core.startswith("A: "):
            return pre + core[:3] + tr_part(core[3:]) + post
        if core.startswith("hours "): return pre + "hours " + tr_loose(core[6:]) + post
        if ": " in core and not HE.search(core.split(": ", 1)[0]):
            k, v = core.split(": ", 1); return pre + k + ": " + tr_part(v) + post
        if pre.strip() == "-" and ": " in core:
            k, v = core.split(": ", 1)
            if nmask(core)[0] not in table and TAGRE.sub("", "x") == "x":
                return pre + tr_loose(k) + ": " + tr_loose(v) + post
        return pre + tr_loose(core) + post
    TAGRE = _re.compile(r"</?\d+/?>")
    TL = {}
    for k, v in table.items():
        if "<" in k: TL.setdefault(TAGRE.sub("", k).strip(), TAGRE.sub("", v).strip())
    DAYS = {"en": ("Sun-Thu", "Fri"), "fr": ("Dim-jeu", "Ven")}[L]
    def tr_loose(core):
        k, nums = nmask(core)
        if k in table: return nunmask(table[k], nums)
        for pre in ("", "מתי לנסוע: ", "מקווה: "):
            kk = (pre + k).strip()
            if kk in TL:
                v = nunmask(TL[kk], nums)
                return v.split(": ", 1)[1] if pre and ": " in v else v
        if ", " in core and all(nmask(x)[0] in table for x in core.split(", ")):
            return ", ".join(tr_text(x) for x in core.split(", "))
        c2 = _re.sub(r"א-ה", DAYS[0], core); c2 = _re.sub(r"(^|· )ו ", lambda m: m.group(1) + DAYS[1] + " ", c2)
        return tr_text(c2)
    LF = []
    for line in open(os.path.join(OUT, "llms-full.txt"), encoding="utf-8").read().split("\n"):
        if line.startswith("## ") and "(" in line and HE.search(line):
            line = _re.sub(r" \([^)]*[\u0590-\u05FF][^)]*\)", "", line).replace(URL + "/d/", URL + "/" + L + "/d/")
        LF.append(" | ".join(tr_part(x) for x in line.split(" | ")) if HE.search(line) else line.replace(URL + "/d/", URL + "/" + L + "/d/"))
    LF[0] = "# KohSher - full data (Kosher Thailand) - %s version" % LC["name"]
    open(os.path.join(OUT, L, "llms-full.txt"), "w", encoding="utf-8").write("\n".join(LF))
    leftover_l = [l for l in LF if HE.search(l)]
    if leftover_l: print("%s llms-full lines with Hebrew: %d" % (L, len(leftover_l)))
    # data.en.js
    region_en = LC["regions"]
    data = {
        "updated": UPD_HE,
        "dests": [{"slug": d["slug"], "name": d["en"], "en": d["en"], "url": URL + "/" + L + "/d/%s/" % d["slug"], "lat": d["lat"], "lon": d["lon"], "regionName": region_en[d["region"]], "img": thumb(d["img"]["u"], 960), "kit": {k: (partner_lang(v, L) if isinstance(v, str) else v) for k, v in kit_data(d["slug"]).items()}} for d in DESTS],
        "food": [{k: (tr_text(f.get(k)) if isinstance(f.get(k), str) else f.get(k)) for k in ["dest", "name", "kind", "level", "phone", "hours", "addr"]} for f in P["food"]],
        "shops": [{k: (tr_text(f.get(k)) if isinstance(f.get(k), str) else f.get(k)) for k in ["dest", "name", "kind", "level", "phone", "hours", "addr"]} for f in P["shops"]],
        "chabad": [dict({k: tr_text(c.get(k)) if isinstance(c.get(k), str) else c.get(k) for k in ["dest", "name", "rabbi", "addr", "phone"]}, services=[tr_text(x) for x in c["services"]]) for c in P["chabad"]],
        "attr": [{"dest": x["dest"], "name": tr_text(x["name"]), "time": tr_text(x.get("time")), "tip": tr_text(x.get("tip")), "url": partner_lang(attr_url(x), L), "bk": bool(x.get("klook")), "img": thumb((x.get("img") or {}).get("u", ""), 500) if x.get("img") else ""} for x in ATTR],
        "site": URL + "/" + L, "hotels": [{"dest": h["dest"], "name": h["name"], "tier": tr_text(h["tier"]), "walk": tr_text(walk_label(h)),
                    "booking": booking_hotel(h["booking_slug"]).replace(".he.html", LC["booking"]), "img": hotel_img(h), "info": tr_text(h.get("fit") or "")} for h in P["hotels"]],
    }
    js = "window.KT_DATA=%s;window.KT_DEST=KT_DATA.dests;" % json.dumps(data, ensure_ascii=False)
    open(os.path.join(OUT, "assets", "data.%s.js" % L), "w", encoding="utf-8").write(js)
    leftover = [x for x in json.dumps(data, ensure_ascii=False).split('"') if HE.search(x)]
    if missing or leftover:
        print("%s missing translations: %d" % (L, len(missing)))
        open(os.path.join(ROOT, L + "-missing.txt"), "w", encoding="utf-8").write("\n".join(sorted(missing)) + "\n--- data.en.js ---\n" + "\n".join(leftover))
    print(L, "pages:", n)

# ---------- עמוד הבית כעמוד-על ----------
def support():
    return '<p class="support">' + e(L3("KohSher הוא אתר עצמאי וחינמי למטיילים ששומרים כשרות. כשמזמינים מלון, טיסה או אטרקציה דרך הקישורים באתר, אנחנו מקבלים עמלה קטנה מהספק, והמחיר שלכם נשאר אותו מחיר. כך אנחנו ממשיכים לבדוק ולעדכן את המידע.",
        "KohSher is an independent, free site for kosher-keeping travelers. When you book a hotel, flight or attraction through our links, we receive a small commission from the provider, and your price stays the same. That's how we keep checking and updating the information.",
        "KohSher est un site indépendant et gratuit pour les voyageurs qui mangent casher. Quand vous réservez un hôtel, un vol ou une activité via nos liens, nous recevons une petite commission du fournisseur, et votre prix reste le même. C'est ainsi que nous continuons à vérifier et mettre à jour les informations.")) + '</p>'
RS = {"hotel": ("שבת במרחק הליכה מחב״ד", "Walk to Chabad on Shabbat", "Chabbat à pied du Beth Habad"),
      "hotel_syn": ("שבת במרחק הליכה מבית הכנסת", "Walk to shul on Shabbat", "Chabbat à pied de la synagogue"),
      "hotel_hillel": ("שבת במרחק הליכה מבית הלל", "Walk to Hillel on Shabbat", "Chabbat à pied du Beth Hillel"),
      "fly": ("נועלים תאריכים - והטיול ביומן", "Lock in your dates", "Bloquez vos dates"),
      "transfer": ("נהג עם שלט מחכה ביציאה", "A driver waiting with your name", "Un chauffeur vous attend"),
      "esim": ("מחוברים ברגע הנחיתה", "Online the moment you land", "Connecté dès l'atterrissage")}
def bk(name, why):
    """שם הכפתור + שורת סיבה מתחת. name = (he,en,fr). התיוג ב-t.js קורא רק את השם (bsub מוחרג)."""
    r = RS[why]
    REG("<0><1>%s</1><3>%s</3></0>" % (name[0], r[0]), "<0><1>%s</1><3>%s</3></0>" % (name[1], r[1]), "<0><1>%s</1><3>%s</3></0>" % (name[2], r[2]))
    L3(*name); L3(*r)
    return '<span class="bt"><span class="bn">%s</span><span class="bsub">%s</span></span>' % (e(name[0]), e(r[0]))
def hotel_why(ch_name):
    return "hotel" if "חב״ד" in ch_name else ("hotel_hillel" if "הלל" in ch_name else "hotel_syn")
def home_bar():
    kh = next(c for c in P["chabad"] if c["slug"] == "bangkok-khao-san")
    b = '<div class="bkbar homebar">'
    b += f'<a class="btn pri btn2" href="{map_near(kh["lat"], kh["lon"])}" {SP}>' + bk(("מלונות ליד חב״ד בבנגקוק", "Hotels near Chabad in Bangkok", "Hôtels près du Beth Habad à Bangkok"), "hotel") + '</a>'
    b += f'<a class="btn sec2 btn2 ic ic-flight" {fly_attr("TLV-BKK-r")} {SP}>' + bk(("טיסות לבנגקוק", "Flights to Bangkok", "Vols pour Bangkok"), "fly") + '</a>'
    b += f'<a class="btn sec2 btn2 ic ic-transfer" href="{e(kiwitaxi("bangkok"))}" {SP}>' + bk(("הסעה מהשדה", "Airport transfer", "Transfert aéroport"), "transfer") + '</a>'
    if YESIM: b += f'<a class="btn sec2 btn2 ic ic-esim" href="{e(YESIM)}" {SP}>' + bk(("eSIM לתאילנד", "eSIM for Thailand", "eSIM pour la Thaïlande"), "esim") + '</a>'
    return b + '</div>' + support()
def namelist(items):
    ns = [f["name"] for f in items]
    return L3(": " + ", ".join(ns), ": " + ", ".join(TRL(n, "en") for n in ns), ": " + ", ".join(TRL(n, "fr") for n in ns))
def home_index():
    cols = ""
    for d in DESTS:
        sl = d["slug"]
        ch = by_dest("chabad", sl); fd = by_dest("food", sl); sh = by_dest("shops", sl); hs = by_dest("hotels", sl)
        li = "".join('<li class="ix-ch"><a href="%s/chabad/%s/">%s</a></li>' % (BASE, c["slug"], e(c["name"])) for c in ch)
        if fd: li += '<li class="ix-food"><a href="%s/d/%s/#food">%s</a>: %s</li>' % (BASE, sl, L3("אוכל כשר", "Kosher food", "Nourriture casher"), e(namelist(fd)[2:]))
        if sh: li += '<li><a href="%s/d/%s/#shops">%s</a>: %s</li>' % (BASE, sl, L3("חנויות", "Shops", "Épiceries"), e(namelist(sh)[2:]))
        if any(c.get("mikveh") for c in ch) or d.get("mikveh"): li += '<li><a href="%s/d/%s/#chabad">%s</a></li>' % (BASE, sl, L3("מקווה", "Mikveh", "Mikvé"))
        if hs: li += '<li><a href="%s/d/%s/#hotels">%s</a></li>' % (BASE, sl, L3(("מלון אחד ליד %s" % ("חב״ד" if any("חב״ד" in c["name"] for c in ch) else "בית הכנסת")) if len(hs) == 1 else "%d מלונות ליד %s" % (len(hs), "חב״ד" if any("חב״ד" in c["name"] for c in ch) else "בית הכנסת"), ("One hotel near %s" % ("Chabad" if any("חב״ד" in c["name"] for c in ch) else "the synagogue")) if len(hs) == 1 else "%d hotels near %s" % (len(hs), "Chabad" if any("חב״ד" in c["name"] for c in ch) else "the synagogue"), ("Un hôtel près %s" % ("du Beth Habad" if any("חב״ד" in c["name"] for c in ch) else "de la synagogue")) if len(hs) == 1 else "%d hôtels près %s" % (len(hs), "du Beth Habad" if any("חב״ד" in c["name"] for c in ch) else "de la synagogue")))
        cols += '<div class="ixcol"><h3><a href="%s/d/%s/">%s</a></h3><ul>%s</ul></div>' % (BASE, sl, e(L3("%s כשר" % d["name"], "Kosher %s" % d["en"], "%s casher" % d["en"])), li)
    guides = [("packing-list/", L3("רשימת ציוד להורדה", "Downloadable packing list", "Liste de bagages à télécharger")), ("kashrut/", "רמות כשרות"), ("shabbat/", "שבת וחגים"), ("chanukah/", L3("חנוכה בתאילנד", "Hanukkah in Thailand", "Hanoucca en Thaïlande")), ("pesach/", L3("פסח בתאילנד", "Passover in Thailand", "Pessa'h en Thaïlande")), ("rosh-hashana/", L3("ראש השנה בתאילנד", "Rosh Hashanah in Thailand", "Roch Hachana en Thaïlande")), ("info/", "ויזה ומידע למטייל"), ("etiquette/", "כללי התנהגות"), ("my-guide/", "המדריך שלי (PDF)"), ("blog/", "בלוג"), ("join/", "הוספת מקום")]
    g = "".join('<li><a href="%s/%s">%s</a></li>' % (BASE, u, t) for u, t in guides)
    return ('<section class="sec" id="index"><details class="ixdet"><summary><h2>' + L3("כל תאילנד הכשרה במקום אחד", "All of kosher Thailand in one place", "Toute la Thaïlande casher en un seul endroit") + '</h2></summary><p class="sub">'
            + L3("כל היעדים, בתי חב״ד, המסעדות, החנויות, המקוואות והמלונות הקרובים, וכל המדריכים.", "Every destination, Chabad House, restaurant, shop, mikveh and nearby hotel, plus all the guides.", "Toutes les destinations, Beth Habad, restaurants, épiceries, mikvés et hôtels proches, et tous les guides.")
            + '</p><div class="ixgrid">' + cols + '<div class="ixcol"><h3>' + L3("מדריכים", "Guides", "Guides") + '</h3><ul>' + g + '</ul></div></div></details></section>')

# ---------- רשימת ציוד ----------
from packing import PACK
def packing_page():
    ttl = L3("רשימת ציוד לתאילנד %d למטייל ששומר כשרות" % YEAR, "Thailand packing list %d for kosher travelers" % YEAR, "Liste de bagages Thaïlande %d pour voyageurs casher" % YEAR)
    L3(ttl + " | KohSher", AUTO[ttl][0] + " | KohSher", AUTO[ttl][1] + " | KohSher")
    desc = L3("רשימת ציוד מלאה לטיול כשר בתאילנד: מסמכים, אוכל כשר מהארץ, ציוד לשבת, ביגוד לפי אזור ועונה, בריאות, ומה אסור להכניס. אפשר לסמן ולהוריד כ-PDF.", "A complete packing list for a kosher trip to Thailand: documents, kosher food from home, Shabbat gear, clothing by region and season, health, and what you may not bring. Tick it off and download as PDF.", "Une liste complète pour un voyage casher en Thaïlande : documents, nourriture casher, matériel de Chabbat, vêtements selon la région et la saison, santé, et ce qui est interdit. À cocher et à télécharger en PDF.")
    chips = '<div class="chips no-print" data-pk role="toolbar">' + "".join('<button class="chip" type="button" data-t="%s" aria-pressed="true">%s</button>' % (t, e(L3(*g))) for k, t, g, _ in PACK if t) + '</div>'
    secs = ""; n = 0
    for k, t, g, items in PACK:
        li = ""
        for it in items:
            n += 1
            nm = L3(it[0], it[1], it[2]); note = L3(it[3], it[4], it[5]) if it[3] else ""
            if it[3]: REG(_nmask("<0/><1><2>%s</2><4>%s</4></1>" % (it[0], it[3]))[0], _nmask("<0/><1><2>%s</2><4>%s</4></1>" % (it[1], it[4]))[0], _nmask("<0/><1><2>%s</2><4>%s</4></1>" % (it[2], it[5]))[0])
            else: REG("<0/><1><2>%s</2></1>" % it[0], "<0/><1><2>%s</2></1>" % it[1], "<0/><1><2>%s</2></1>" % it[2])
            extra = ""
            if "eSIM" in it[0] and YESIM: extra = f' <a class="ic ic-esim no-print" href="{e(YESIM)}" {SP}>' + L3("להזמנה", "Get it", "Commander") + '</a>'
            if "תרופות הקבועות" in it[0]: extra = f' <a class="no-print" href="{BASE}/info/#meds">' + L3("מה מותר להכניס", "What's allowed", "Ce qui est autorisé") + '</a>'
            li += f'<li class="pk{" warn" if it[6] else ""}"><label><input type="checkbox" data-id="{k}{n}"><span><b>{e(nm)}</b>{("<small>" + e(note) + "</small>") if note else ""}</span></label>{extra}</li>'
        more = ('<p class="note">' + e(L3("מוצרים ארוזים קונים גם במקום:", "You can also buy packaged products locally:", "On trouve aussi des produits emballés sur place :")) + ' <a href="%s" target="_blank" rel="noopener">' % "https://www.thaikashrut.com/category/kosher-product-list.html" + e(L3("רשימת המוצרים הכשרים בתאילנד של ועד הכשרות", "Thai Kashrut Services kosher product list", "Liste des produits casher de Thai Kashrut Services")) + '</a></p>') if k == "kosher" else ""
        secs += f'<section class="pksec" data-t="{t or ""}"><h2>{e(L3(*g))}</h2><ul class="pklist">{li}</ul>{more}</section>'
    qs = [(L3("מה צריך להיות ברשימת ציוד לתאילנד?", "What belongs on a packing list for Thailand?", "Que mettre sur une liste de bagages pour la Thaïlande ?"),
           L3("מסמכים (דרכון בתוקף לחצי שנה לפחות ואישור כניסה), ביטוח, ביגוד קל ולבוש צנוע למקדשים, ציוד לשבת, אוכל כשר ארוז לימים בלי חב״ד, ותרופות קבועות עם מרשם. ברשימה למעלה הכל מחולק לפי נושאים, עם אזהרות על מה שאסור להכניס.", "Documents (a passport valid for at least six months and entry approval), insurance, light clothes and modest wear for temples, Shabbat gear, packaged kosher food for days without Chabad, and regular medication with a prescription. The list above is split by topic, with warnings about what you may not bring.", "Documents (passeport valable au moins six mois et autorisation d'entrée), assurance, vêtements légers et tenue correcte pour les temples, matériel de Chabbat, nourriture casher emballée pour les jours sans Beth Habad, et médicaments habituels avec ordonnance. La liste ci-dessus est classée par thème, avec des avertissements sur ce qui est interdit.")),
          (L3("מה לארוז לטיול בתאילנד?", "What should I pack for Thailand?", "Que mettre dans sa valise pour la Thaïlande ?"),
           L3("בגדים קלים, לבוש שמכסה כתפיים וברכיים לארמון ולמקדשים (למי שמבקר), סוודר דק למזגנים, קרם הגנה ודוחה יתושים, מתאם חשמל ותרופות קבועות עם מרשם. בצפון בחורף צריך גם פליז ללילות.", "Light clothes, something covering shoulders and knees for the palace and temples (if you visit), a thin sweater for air conditioning, sunscreen and mosquito repellent, a plug adapter and regular medication with a prescription. In the north in winter, add a fleece for the nights.", "Des vêtements légers, une tenue couvrant épaules et genoux pour le palais et les temples (si vous les visitez), un pull léger pour la climatisation, crème solaire et anti-moustiques, un adaptateur et vos médicaments avec ordonnance. Dans le nord en hiver, une polaire pour les nuits.")),
          (L3("איזה אוכל כשר לקחת לתאילנד?", "What kosher food should I take to Thailand?", "Quelle nourriture casher emporter en Thaïlande ?"),
           L3("חטיפים וקרקרים בהכשר, טונה, מנות חמות מוכנות ויין או מיץ ענבים לקידוש, לימים שאין בהם אוכל כשר בדרך. בשר לא מביאים, ואת רוב הארוחות אפשר לאכול בבתי חב״ד ובמסעדות בתעודה.", "Certified snacks and crackers, tuna, ready-to-eat hot meals and wine or grape juice for Kiddush, for days without kosher food on the way. Don't bring meat; most meals can be eaten at Chabad and certified restaurants.", "En-cas et crackers certifiés, thon, plats chauds prêts à manger et vin ou jus de raisin pour le Kiddouch, pour les jours sans nourriture casher. Pas de viande ; la plupart des repas se prennent au Beth Habad et dans les restaurants certifiés.")),
          (L3("מה אסור להכניס לתאילנד?", "What can't you bring into Thailand?", "Qu'est-il interdit d'apporter en Thaïlande ?"),
           L3("סיגריות אלקטרוניות, חלק מהתרופות בלי היתר, יותר מליטר אלכוהול בלי מכס, ורחפן בלי רישום.", "E-cigarettes, some medications without a permit, more than a liter of alcohol duty-free, and an unregistered drone.", "Les cigarettes électroniques, certains médicaments sans autorisation, plus d'un litre d'alcool en franchise, et un drone non enregistré."))]
    body = f"""<div class="wrap prose packing">
<div class="no-print">{ill("kosher", "מזוודה עם גביע קידוש, פמוטים, קרש חיתוך ופירות טרופיים", "ill hero-ill")}</div>
<div class="pkhead print-only"><img src="{BASE}/assets/logo-mark.png" alt="KohSher" width="178" height="40"><span>kohsher.com/packing-list</span></div>
<div class="eyebrow" style="margin-top:10px">{e(L3("בונוס להורדה", "Free download", "Bonus à télécharger"))}</div><h1 style="font-size:38px">{e(ttl)}</h1>
<p style="font-size:19px">{e(desc)}</p>
<p>{e(L3("רשימת ציוד לתאילנד צריכה להתאים לטיול: חוף בדרום, צפון קריר בחורף, שבת באמצע הדרך או חג. לכן הרשימה מחולקת לפי נושאים, ואפשר לסנן רק את מה שרלוונטי לכם, לסמן תוך כדי אריזה ולשמור כ-PDF.", "A packing list for Thailand has to fit your trip: beaches in the south, a cool north in winter, a Shabbat on the way or a holiday. So the list is split by topic, and you can filter only what's relevant, tick as you pack and save it as a PDF.", "Une liste de bagages pour la Thaïlande doit coller à votre voyage : plages au sud, nord frais en hiver, un Chabbat en route ou une fête. La liste est donc classée par thème : filtrez ce qui vous concerne, cochez en faisant vos bagages et enregistrez-la en PDF."))}</p>
<div class="bkbar no-print"><button class="btn pri" type="button" data-pkpdf>{e(L3("להורדה כ-PDF", "Download as PDF", "Télécharger en PDF"))}</button><button class="btn sec2" type="button" onclick="window.print()">{e(L3("הדפסה", "Print", "Imprimer"))}</button><button class="btn sec2" type="button" data-pkreset>{e(L3("לנקות סימונים", "Clear ticks", "Effacer les coches"))}</button></div>
<p class="small muted no-print">{e(L3("מה שתסמנו נשמר בדפדפן שלכם. ה-PDF כולל את הסימונים ואת הסינון שבחרתם. מסננים לפי סוג הטיול:", "Your ticks are saved in your browser. The PDF reflects your ticks and filter. Filter by trip type:", "Vos coches sont enregistrées dans votre navigateur. Le PDF reprend vos coches et votre filtre. Filtrez selon votre voyage :"))}</p>
{chips}
<p class="small">{REG("<0>!</0> מסומן באדום: אזהרה או משהו שכדאי לשים לב אליו במיוחד.", "<0>!</0> Marked in red: a warning or something to watch out for.", "<0>!</0> En rouge : un avertissement ou un point d'attention.") or ""}<span class="pkwarn">!</span> {e(L3("מסומן באדום: אזהרה או משהו שכדאי לשים לב אליו במיוחד.", "Marked in red: a warning or something to watch out for.", "En rouge : un avertissement ou un point d'attention."))}</p>
<div class="pksecs">{secs}</div>
<h2 class="no-print">{e(L3("שאלות נפוצות", "FAQ", "Questions fréquentes"))}</h2>{faq_html(qs)}
<p class="no-print"><a href="{BASE}/info/">{e(L3("כל המידע לפני הטיסה", "Everything before you fly", "Tout avant le départ"))}</a> · <a href="{BASE}/my-guide/">{e(L3("המדריך האישי עם זמני שבת", "Your personal guide with Shabbat times", "Votre guide personnel avec les horaires de Chabbat"))}</a></p>
<p class="small muted">KohSher.com · {UPD_HE}</p>
</div>
<script>(function(){{var K='kt_pack';var s={{}};try{{s=JSON.parse(localStorage.getItem(K)||'{{}}')}}catch(e){{}}
document.querySelectorAll('.pk input').forEach(function(c){{c.checked=!!s[c.dataset.id];c.addEventListener('change',function(){{s[c.dataset.id]=c.checked;try{{localStorage.setItem(K,JSON.stringify(s))}}catch(e){{}}}})}});
var r=document.querySelector('[data-pkreset]');r&&r.addEventListener('click',function(){{s={{}};try{{localStorage.removeItem(K)}}catch(e){{}}document.querySelectorAll('.pk input').forEach(function(c){{c.checked=false}})}});
document.querySelectorAll('[data-pk] .chip').forEach(function(b){{b.addEventListener('click',function(){{var on=b.getAttribute('aria-pressed')!=='true';b.setAttribute('aria-pressed',on);document.querySelectorAll('.pksec[data-t="'+b.dataset.t+'"]').forEach(function(x){{x.hidden=!on}})}})}});}})();</script>"""
    write("packing-list", page("packing-list/", ttl, desc, body, active="", jsonld=[faq_ld(qs)], scripts='<script src="%s/assets/pack.js?v=%s" defer></script>' % (BASE, ASSET_V)))

# ---------- עמודי חגים ----------
HOLI = {
 "chanukah": dict(he="חנוכה", en="Hanukkah", fr="Hanoucca",
   title=("חנוכה בתאילנד: הדלקות נרות בבתי חב״ד ומלונות קרובים", "Hanukkah in Thailand: candle lightings at Chabad and nearby hotels", "Hanoucca en Thaïlande : allumages au Beth Habad et hôtels proches"),
   dates=("חנוכה 2026: הנר הראשון ב-4 בדצמבר 2026, הנר האחרון ב-11 בדצמבר. חנוכה 2027: הנר הראשון ב-24 בדצמבר 2027.", "Hanukkah 2026: first candle on December 4, 2026, last candle on December 11. Hanukkah 2027: first candle on December 24, 2027.", "Hanoucca 2026 : première bougie le 4 décembre 2026, dernière le 11 décembre. Hanoucca 2027 : première bougie le 24 décembre 2027."),
   lead=("חנוכה נופל על העונה העמוסה בתאילנד. בתי חב״ד מארגנים הדלקות נרות ומסיבות חנוכה למטיילים, עם סופגניות ולביבות. את המועד והמקום בכל יעד בודקים מול בית חב״ד.", "Hanukkah falls in Thailand's peak season. Chabad Houses hold candle lightings and Hanukkah parties for travelers, with sufganiyot and latkes. Check the time and place in each destination with the Chabad House.", "Hanoucca tombe en pleine haute saison en Thaïlande. Les Beth Habad organisent des allumages et des fêtes de Hanoucca pour les voyageurs, avec beignets et latkes. Vérifiez l'heure et le lieu de chaque destination auprès du Beth Habad."),
   tips=[("להדליק בחדר במלון", "Lighting in a hotel room", "Allumer dans une chambre d'hôtel", "ברוב המלונות אסור להדליק אש בחדר. מבקשים מהקבלה מקום בטוח, או מדליקים בבית חב״ד. יש חנוכיות חשמליות למי שאין ברירה, אבל בהן לא מברכים.", "Most hotels don't allow open flames in rooms. Ask reception for a safe spot, or light at the Chabad House. Electric menorahs are an option when there's no choice, but no blessing is said over them.", "La plupart des hôtels interdisent les flammes dans les chambres. Demandez un endroit sûr à la réception, ou allumez au Beth Habad. Les hanoukiot électriques sont une solution de dernier recours, mais sans bénédiction."),
         ("נרות ושמן", "Candles and oil", "Bougies et huile", "נרות חנוכה ושמן זית אפשר לקבל או לקנות בבתי חב״ד. ביעדים הקטנים כדאי להביא מהארץ.", "Hanukkah candles and olive oil are available at the Chabad Houses. For smaller destinations, bring them from home.", "Bougies de Hanoucca et huile d'olive sont disponibles au Beth Habad. Pour les petites destinations, apportez-les de chez vous.")]),
 "pesach": dict(he="פסח", en="Passover", fr="Pessa'h",
   title=("פסח בתאילנד %d: סדר בבתי חב״ד ומלונות קרובים" % YEAR, "Passover in Thailand %d: Chabad seders and nearby hotels" % YEAR, "Pessa'h en Thaïlande %d : sedarim au Beth Habad et hôtels proches" % YEAR),
   dates=("ליל הסדר %d: 21 באפריל %d." % (YEAR, YEAR), "Seder night %d: April 21, %d." % (YEAR, YEAR), "Soir du Seder %d : 21 avril %d." % (YEAR, YEAR)) if YEAR == 2027 else ("", "", ""),
   lead=("הסדרים של חב״ד בתאילנד הם מהגדולים בעולם, עם אלפי מטיילים ישראלים, ובקוסמוי במיוחד. ההרשמה נפתחת שבועות מראש ונסגרת כשהמקומות נגמרים, והמלונות הקרובים לבית חב״ד מתמלאים.", "Chabad's seders in Thailand are among the largest in the world, with thousands of Israeli travelers, especially on Koh Samui. Registration opens weeks ahead and closes when places run out, and hotels near the Chabad House fill up.", "Les sedarim du Beth Habad en Thaïlande comptent parmi les plus grands du monde, avec des milliers de voyageurs israéliens, surtout à Koh Samui. Les inscriptions ouvrent des semaines à l'avance et ferment quand les places sont prises, et les hôtels proches se remplissent."),
   tips=[("אוכל כשר לפסח", "Kosher for Passover food", "Nourriture casher pour Pessa'h", "בפסח רוב המסעדות הכשרות סגורות או עובדות אחרת. את הארוחות של כל החג מזמינים מראש מבית חב״ד, ומוצרים כשרים לפסח קונים במכולות של חב״ד.", "During Passover most kosher restaurants close or work differently. Order meals for the whole holiday from the Chabad House in advance, and buy kosher-for-Passover products at the Chabad shops.", "Pendant Pessa'h, la plupart des restaurants casher ferment ou changent de fonctionnement. Commandez à l'avance les repas de toute la fête au Beth Habad, et achetez les produits casher pour Pessa'h dans les épiceries du Habad."),
         ("להזמין מוקדם", "Book early", "Réserver tôt", "פסח הוא שיא עונה לישראלים בתאילנד. מזמינים מלון במרחק הליכה ונרשמים לסדר עוד לפני שסוגרים טיסות.", "Passover is peak season for Israelis in Thailand. Book a hotel within walking distance and sign up for the seder before you book flights.", "Pessa'h est la haute saison des Israéliens en Thaïlande. Réservez un hôtel à distance de marche et inscrivez-vous au Seder avant même de prendre vos vols.")]),
 "rosh-hashana": dict(he="ראש השנה", en="Rosh Hashanah", fr="Roch Hachana",
   title=("ראש השנה בתאילנד %d: תפילות וסעודות בבתי חב״ד" % YEAR, "Rosh Hashanah in Thailand %d: Chabad services and meals" % YEAR, "Roch Hachana en Thaïlande %d : offices et repas au Beth Habad" % YEAR),
   dates=("ערב ראש השנה %d: 1 באוקטובר %d. יום כיפור: 11 באוקטובר." % (YEAR, YEAR), "Rosh Hashanah eve %d: October 1, %d. Yom Kippur: October 11." % (YEAR, YEAR), "Veille de Roch Hachana %d : 1er octobre %d. Yom Kippour : 11 octobre." % (YEAR, YEAR)) if YEAR == 2027 else ("", "", ""),
   lead=("בראש השנה ובחגי תשרי בתי חב״ד בתאילנד מקיימים תפילות, תקיעת שופר וסעודות חג למטיילים. ראש השנה שנופל סמוך לשבת יוצר שלושה ימי חג רצופים, ולכן כדאי לישון במרחק הליכה.", "On Rosh Hashanah and the Tishrei holidays, Chabad Houses in Thailand hold services, shofar blowing and holiday meals for travelers. When Rosh Hashanah runs into Shabbat there are three holy days in a row, so stay within walking distance.", "Pour Roch Hachana et les fêtes de Tichri, les Beth Habad de Thaïlande organisent offices, sonnerie du chofar et repas de fête pour les voyageurs. Quand Roch Hachana touche au Chabbat, cela fait trois jours de fête d'affilée : dormez à distance de marche."),
   tips=[("שופר ותשליך", "Shofar and Tashlich", "Chofar et Tachlikh", "את תקיעת השופר שומעים בבית חב״ד. בערים על החוף נוהגים לעשות תשליך בים, בתיאום עם בית חב״ד.", "Hear the shofar at the Chabad House. In beach towns, Tashlich is often held by the sea, coordinated with Chabad.", "On entend le chofar au Beth Habad. Dans les villes balnéaires, le Tachlikh se fait souvent au bord de la mer, avec le Beth Habad."),
         ("יום כיפור", "Yom Kippur", "Yom Kippour", "בבתי חב״ד הגדולים יש תפילות כל היום וסעודה מפסקת ושבירת צום. נרשמים מראש לסעודות.", "The larger Chabad Houses hold all-day services and pre- and post-fast meals. Sign up for the meals in advance.", "Les grands Beth Habad organisent des offices toute la journée et des repas avant et après le jeûne. Inscrivez-vous à l'avance aux repas.")]),
}
def holiday_page(key):
    H = HOLI[key]
    ttl = L3(*H["title"]); L3(ttl + " | KohSher", H["title"][1] + " | KohSher", H["title"][2] + " | KohSher")
    lead = L3(*H["lead"])
    dates = L3(*H["dates"]) if H["dates"][0] else ""
    kh = next(c for c in P["chabad"] if c["slug"] == "koh-samui" if key == "pesach") if key == "pesach" else next(c for c in P["chabad"] if c["slug"] == "bangkok-khao-san")
    bar = '<div class="bkbar">' + f'<a class="btn pri btn2" href="{map_near(kh["lat"], kh["lon"])}" {SP}>' + bk(("מלונות ליד חב״ד ב%s" % dname(kh["dest"])["name"], "Hotels near Chabad in %s" % dname(kh["dest"])["en"], "Hôtels près du Beth Habad à %s" % dname(kh["dest"])["en"]), "hotel") + '</a>'
    bar += f'<a class="btn sec2 btn2 ic ic-flight" {fly_attr("TLV-BKK-r")} {SP}>' + bk(("טיסות לבנגקוק", "Flights to Bangkok", "Vols pour Bangkok"), "fly") + '</a>'
    if YESIM: bar += f'<a class="btn sec2 btn2 ic ic-esim" href="{e(YESIM)}" {SP}>' + bk(("eSIM", "eSIM", "eSIM"), "esim") + '</a>'
    bar += '</div>'
    wtxt = L3(WA_HELLO + ". אשמח להירשם ל%s. מספר משתתפים: " % H["he"], "Hi, I found you through KohSher.com. I'd like to register for %s. Number of people: " % H["en"], "Bonjour, je vous ai trouvés via KohSher.com. Je souhaite m'inscrire pour %s. Nombre de personnes : " % H["fr"])
    rows = ""
    for c in P["chabad"]:
        if not any("סעודות" in sv or "מניין" in sv or "בית כנסת" in sv or "תפילות" in sv for sv in c["services"]): continue
        d = dname(c["dest"])
        b = (f'<a class="btn sec2 wabtn" href="{wa_link(c["phone"], wtxt)}" {EXT}>{WA_ICON} ' + L3("הרשמה בוואטסאפ", "Sign up on WhatsApp", "S'inscrire sur WhatsApp") + '</a>') if c.get("phone") and wa(c["phone"]) else (('<a class="btn sec2" dir="ltr" href="%s">%s</a>' % (tel(c["phone"]), e(c["phone"]))) if c.get("phone") else "")
        rows += f'<div class="hrow"><div><h3><a href="{BASE}/chabad/{c["slug"]}/">{e(c["name"])}</a></h3><p class="small muted">{e(L3("%s · %s" % (d["name"], c["addr"]), "%s · %s" % (d["en"], TRL(c["addr"], "en")), "%s · %s" % (d["en"], TRL(c["addr"], "fr"))))}</p></div>{b}</div>'
    hot = ""
    for sl in ("bangkok", "koh-samui", "phuket", "chiang-mai"):
        hs = sorted(by_dest("hotels", sl), key=lambda h: (nearest(h) or (9e9,))[0])[:3]
        if hs: hot += '<h3 style="margin-top:16px">' + e(dname(sl)["name"]) + '</h3>' + hotel_concept(hs, dname(sl), [x for x in P["chabad"] if x["dest"] == sl], "hh-" + sl, ruler=False, tools=False)
    tips = "".join('<h3>%s</h3><p>%s</p>' % (e(L3(t[0], t[1], t[2])), e(L3(t[3], t[4], t[5]))) for t in H["tips"])
    qs = [(L3("איפה חוגגים %s בתאילנד?" % H["he"], "Where to celebrate %s in Thailand?" % H["en"], "Où fêter %s en Thaïlande ?" % H["fr"]),
           L3("בבתי חב״ד בבנגקוק, קוסמוי, פוקט, צ'יאנג מאי, פאי וקופנגן, ובבית הלל בקראבי. נרשמים מראש בוואטסאפ לבית של היעד.", "At the Chabad Houses in Bangkok, Koh Samui, Phuket, Chiang Mai, Pai and Koh Phangan, and at Hillel House in Krabi. Sign up in advance on WhatsApp with the local house.", "Dans les Beth Habad de Bangkok, Koh Samui, Phuket, Chiang Mai, Pai et Koh Phangan, et à la Maison Hillel de Krabi. Inscrivez-vous à l'avance sur WhatsApp auprès de la maison locale.")),
          (L3("מתי נרשמים?", "When should I sign up?", "Quand s'inscrire ?"),
           L3("כמה שיותר מוקדם. בחגים המקומות נגמרים, וההרשמה נסגרת בדרך כלל כמה ימים לפני החג.", "As early as possible. Places run out over the holidays, and registration usually closes a few days before.", "Le plus tôt possible. Les places partent vite pendant les fêtes, et les inscriptions ferment généralement quelques jours avant.")),
          (L3("איפה לישון בחג?", "Where should I stay over the holiday?", "Où dormir pendant la fête ?"),
           L3("במרחק הליכה מבית חב״ד, כמו בשבת. ברשימה למטה המלונות הקרובים ביותר בכל יעד.", "Within walking distance of the Chabad House, as on Shabbat. Below are the closest hotels in each destination.", "À distance de marche du Beth Habad, comme pour Chabbat. Ci-dessous, les hôtels les plus proches de chaque destination."))]
    body = f"""<div class="wrap prose">
<div class="eyebrow" style="margin-top:10px">{e(L3("חגים בתאילנד", "Holidays in Thailand", "Fêtes en Thaïlande"))}</div><h1 style="font-size:38px">{e(ttl)}</h1>
<p style="font-size:19px">{e(lead)}</p>{('<p class="note">' + e(dates) + '</p>') if dates else ''}
{bar}
<h2>{e(L3("איפה נרשמים לפי יעד", "Where to sign up, by destination", "Où s'inscrire, par destination"))}</h2>
<div class="hlist">{rows}</div>
<h2>{e(L3("מלונות קרובים לבית חב״ד", "Hotels close to the Chabad House", "Hôtels proches du Beth Habad"))}</h2>
{DATEBAR}{hot}{support()}
<h2>{e(L3("טיפים לחג", "Holiday tips", "Conseils pour la fête"))}</h2>{tips}
<h2>{e(L3("שאלות נפוצות", "FAQ", "Questions fréquentes"))}</h2>{faq_html(qs)}
<p><a href="{BASE}/shabbat/">{e(L3("זמני שבת בכל יעד", "Shabbat times in every destination", "Horaires de Chabbat dans chaque destination"))}</a> · <a href="{BASE}/">{e(L3("כל תאילנד הכשרה", "All of kosher Thailand", "Toute la Thaïlande casher"))}</a></p>
</div>"""
    write(key, page(key + "/", ttl, lead, body, active="", jsonld=[faq_ld(qs)]))

# ---------- עמוד לכל בית חב״ד / בית כנסת ----------
JW_IS_CHABAD = lambda n: "חב״ד" in n


def chabad_page(c):
    d = dname(c["dest"]); slug = c["slug"]
    X, XE = d["name"], d["en"]
    nm_he = c["name"]; nm_en, nm_fr = TRL(nm_he, "en"), TRL(nm_he, "fr")
    full = nm_he if X in nm_he else "%s, %s" % (nm_he, X)
    full_en = nm_en if XE in nm_en else "%s, %s" % (nm_en, XE)
    full_fr = nm_fr if XE in nm_fr else "%s, %s" % (nm_fr, XE)
    h1 = L3("%s %d" % (full, YEAR), "%s %d" % (full_en, YEAR), "%s %d" % (full_fr, YEAR))
    _hs = any(h["dest"] == d["slug"] and h.get("lat") for h in P["hotels"])
    if _hs and JW_IS_CHABAD(nm_he):
        ttl = L3("%s %d: שבת, אוכל כשר ומלונות ליד בית חב״ד" % (re.sub(r" \([A-Za-z ]+\)", "", full), YEAR), "%s %d: Shabbat, kosher food, hotels near Chabad" % (full_en, YEAR), "%s %d : Chabbat, casher, hôtels près du Beth Habad" % (full_fr, YEAR))
    else:
        ttl = L3("%s %d: שבת, אוכל כשר ומלונות" % (re.sub(r" \([A-Za-z ]+\)", "", full), YEAR), "%s %d: Shabbat, kosher food, hotels" % (full_en, YEAR), "%s %d : Chabbat, casher, hôtels" % (full_fr, YEAR))
    # דפים עם הרבה חשיפות ובלי קליקים: גוגל כבר מציג כתובת וטלפון, אז הכותרת אומרת מה יש כאן מעבר לזה
    if slug in ("koh-phangan", "koh-samui", "pai", "chiang-mai"):
        ttl = L3("%s: סעודות שבת, מסעדה ומלונות בהליכה %d" % (nm_he, YEAR), "%s: Shabbat meals, restaurant, hotels nearby %d" % (full_en, YEAR), "%s : repas de Chabbat, restaurant, hôtels %d" % (full_fr, YEAR))
    # "chabad pattaya" במקום 3.9 בלי קליקים: הכותרת עונה מיד שאין בעיר בית חב״ד ואיפה עושים שבת
    if slug == "pattaya":
        ttl = L3("חב״ד בפטאיה? בית הכנסת משה ויוסף: שבת ומלונות %d" % YEAR, "Chabad Pattaya? Moshe ve-Yosef Synagogue: Shabbat, hotels %d" % YEAR, "Habad Pattaya ? Synagogue Moché ve-Yossef : Chabbat, hôtels %d" % YEAR)
    L3(ttl + " | KohSher", AUTO[ttl][0] + " | KohSher", AUTO[ttl][1] + " | KohSher")
    REG("<0>/</0><2>%s</2>" % nm_he, "<0>/</0><2>%s</2>" % nm_en, "<0>/</0><2>%s</2>" % nm_fr)
    desc = L3("%s: כתובת, טלפון, סעודות שבת, מניין, זמני שבת ומלונות במרחק הליכה." % full, "%s: address, phone, Shabbat meals, minyan, Shabbat times and hotels within walking distance." % full_en, "%s : adresse, téléphone, repas de Chabbat, minyan, horaires de Chabbat et hôtels à distance de marche." % full_fr)
    if slug == "chiang-mai":
        desc = L3("בית חב״ד צ'יאנג מאי (יש שכותבים גם בית חב״ד צ'אנג מאי): כתובת, טלפון, סעודות שבת, מקווה, זמני שבת ומלונות במרחק הליכה.", "Chabad Chiang Mai: address, phone, Shabbat meals, mikveh, Shabbat times and hotels within walking distance.", "Beth Habad Chiang Mai : adresse, téléphone, repas de Chabbat, mikvé, horaires de Chabbat et hôtels à distance de marche.")
    if slug == "koh-samui":
        desc = L3("בית חב״ד קוסמוי (נכתב גם קו סמוי וקוסומוי) נמצא בבופוט, באזור חוף צ'אוונג. סעודות שבת בהרשמה בוואטסאפ עד יום חמישי, מניין יומי, מסעדה ומקווה.", "Chabad Koh Samui is in Bophut, in the Chaweng Beach area. Shabbat meals by WhatsApp registration by Thursday, a daily minyan, a restaurant and a mikveh.", "Beth Habad de Koh Samui, à Bophut près de Chaweng Beach : repas de Chabbat sur inscription WhatsApp avant jeudi, minyan quotidien, restaurant et mikvé.")
    if slug == "koh-phangan":
        desc = L3("בית חב״ד קופנגן (נכתב גם חב״ד קו פנגן) נמצא באזור שרי תנו: מסעדה בשרית, מכולת כשרה וסעודות שבת. איך נרשמים, זמני שבת ומלונות במרחק הליכה.", "Chabad Koh Phangan is in the Sri Thanu area: a meat restaurant, a kosher grocery and Shabbat meals. How to register, Shabbat times and hotels within walking distance.", "Beth Habad de Koh Phangan, secteur de Sri Thanu : restaurant de viande, épicerie casher et repas de Chabbat. Inscription, horaires et hôtels à distance de marche.")
    if slug == "pattaya":
        desc = L3("חב״ד בפטאיה: אין בעיר בית חב״ד. השבת מתקיימת בבית הכנסת משה ויוסף שבמלון Shilat Avenue. כתובת, טלפון, זמני שבת ומלונות במרחק הליכה.", "Chabad Pattaya: there is no Chabad House in the city. Shabbat is held at the Moshe ve-Yosef synagogue in the Shilat Avenue hotel. Address, phone, Shabbat times.", "Habad Pattaya : la ville n'a pas de Beth Habad. Le Chabbat a lieu à la synagogue Moché ve-Yossef, à l'hôtel Shilat Avenue. Adresse, téléphone, horaires de Chabbat.")
    if slug == "phuket":
        desc = L3("בית חב״ד פוקט, תאילנד, נמצא בפטונג: מניין יומי, מסעדה בשרית, קפה חלבי, מכולת, מקווה וסעודות שבת בהרשמה בוואטסאפ עד יום חמישי.", "Chabad Phuket, Thailand, is in Patong: daily minyan, meat restaurant, dairy café, grocery, mikveh and Shabbat meals by WhatsApp registration by Thursday.", "Beth Habad de Phuket, Thaïlande, à Patong : minyan quotidien, restaurant de viande, café laitier, épicerie, mikvé et repas de Chabbat sur inscription WhatsApp.")
    tu = transfer_url(d["slug"])
    bar = '<div class="bkbar">'
    bar += f'<a class="btn pri btn2" href="{map_near(c["lat"], c["lon"])}" {SP}>' + bk(("מלונות במרחק הליכה", "Hotels within walking distance", "Hôtels à distance de marche"), hotel_why(c["name"])) + '</a>'
    bar += f'<a class="btn sec2 btn2 ic ic-flight" {fly_attr(FLY[d["slug"]][0])} {SP}>' + bk(("טיסה", "Flight", "Vol"), "fly") + '</a>'
    if tu: bar += f'<a class="btn sec2 btn2 ic ic-transfer" href="{e(tu)}" {SP}>' + bk(("הסעה מהשדה", "Airport transfer", "Transfert aéroport"), "transfer") + '</a>'
    if YESIM: bar += f'<a class="btn sec2 btn2 ic ic-esim" href="{e(YESIM)}" {SP}>' + bk(("eSIM", "eSIM", "eSIM"), "esim") + '</a>'
    bar += '</div>'
    # שאלות ותשובות
    daily = any("מניין" in sv or "תפילות" in sv for sv in c["services"])
    meals = any("סעודות שבת" in sv for sv in c["services"])
    JWh = "בית חב״ד" if "חב״ד" in nm_he else ("בית הלל" if "הלל" in nm_he else "בית הכנסת")
    JWe = {"בית חב״ד": ("the Chabad House", "le Beth Habad"), "בית הלל": ("Hillel House", "la Maison Hillel"), "בית הכנסת": ("the synagogue", "la synagogue")}[JWh]
    qs = []
    qs.append((L3("איך נרשמים לסעודת שבת ב%s?" % nm_he, "How do you sign up for a Shabbat meal at %s?" % nm_en, "Comment s'inscrire au repas de Chabbat à %s ?" % nm_fr),
               L3("שולחים הודעת וואטסאפ עד יום חמישי, עם מספר הסועדים. בשבתות עמוסות ובחגים נרשמים מוקדם יותר.", "Send a WhatsApp message by Thursday with the number of guests. On busy Shabbatot and holidays, sign up earlier.", "Envoyez un message WhatsApp avant jeudi avec le nombre de personnes. Pour les Chabbats chargés et les fêtes, inscrivez-vous plus tôt.") if meals else
               L3("כדאי לברר מראש מול %s אם יש ארוחות שבת ומה המחיר." % JWh, "Check in advance with %s whether there are Shabbat meals and what they cost." % JWe[0], "Renseignez-vous à l'avance auprès de %s sur les repas de Chabbat et leur prix." % JWe[1])))
    qs.append((L3("יש מניין ב%s?" % nm_he, "Is there a minyan at %s?" % nm_en, "Y a-t-il un minyan à %s ?" % nm_fr),
               L3("כן, יש מניין יומי. את השעות כדאי לבדוק מראש בוואטסאפ.", "Yes, there is a daily minyan. Check the times in advance on WhatsApp.", "Oui, il y a un minyan quotidien. Vérifiez les horaires à l'avance sur WhatsApp.") if daily else
               L3("יש תפילות בשבת. במהלך השבוע כדאי לתאם מראש בוואטסאפ.", "There are services on Shabbat. On weekdays, coordinate in advance on WhatsApp.", "Il y a des offices le Chabbat. En semaine, organisez-vous à l'avance sur WhatsApp.")))
    qs.append((L3("יש מקווה ב%s?" % X, "Is there a mikveh in %s?" % XE, "Y a-t-il un mikvé à %s ?" % XE),
               L3("כן, יש מקווה, בתיאום מראש.", "Yes, there is a mikveh, by appointment.", "Oui, il y a un mikvé, sur rendez-vous.") if (c.get("mikveh") or d.get("mikveh")) else
               L3("לא ידוע לנו על מקווה ביעד. המקוואות הקרובים נמצאים בבתי חב״ד הגדולים.", "We don't know of a mikveh here. The nearest are at the larger Chabad Houses.", "Nous ne connaissons pas de mikvé ici. Les plus proches sont dans les grands Beth Habad.")))
    qs.append((L3("איפה לישון קרוב ל%s?" % nm_he, "Where to stay near %s?" % nm_en, "Où dormir près de %s ?" % nm_fr),
               L3("בשבת מרחק הליכה קובע. למטה המלונות שבדקנו ממוינים לפי המרחק, וכפתור לחיפוש כל המלונות עד קילומטר.", "On Shabbat, walking distance is what matters. Below are the hotels we checked, sorted by distance, plus a search for every hotel within a kilometer.", "Le Chabbat, c'est la distance à pied qui compte. Ci-dessous, les hôtels vérifiés triés par distance, et une recherche de tous les hôtels à moins d'un kilomètre.")))
    extra = []
    if slug == "chiang-mai":
        extra.append((L3("איפה נמצא בית חב״ד צ'אנג מאי?", "Where is Chabad Chiang Mai?", "Où se trouve le Beth Habad de Chiang Mai ?"),
                      L3("בית חב״ד צ'אנג מאי, שנכתב גם צ'יאנג מאי, נמצא ברחוב Chang Klan, ליד הבזאר הלילי. יש בו מסעדה בשרית, סעודות שבת בהרשמה ומקווה בתיאום מראש.", "Chabad Chiang Mai is on Chang Klan Road, near the Night Bazaar. It has a meat restaurant, Shabbat meals by registration and a mikveh by appointment.", "Le Beth Habad de Chiang Mai se trouve sur Chang Klan Road, près du Night Bazaar. Il propose un restaurant de viande, des repas de Chabbat sur inscription et un mikvé sur rendez-vous.")))
    if slug == "koh-samui":
        extra.append((L3("איפה נמצא בית חב״ד קו סמוי?", "Where is Chabad Koh Samui?", "Où se trouve le Beth Habad de Koh Samui ?"),
                      L3("בית חב״ד קוסמוי, שנכתב גם קו סמוי או קוסומוי, נמצא בכתובת 39/8 Moo 3 בבופוט, באזור חוף צ'אוונג. יש בו מניין יומי, מסעדה בשרית, פיצרייה חלבית, מאפייה, מינימרקט ומקווה. לסעודת שבת נרשמים בהודעת וואטסאפ עד יום חמישי.", "Chabad Koh Samui is at 39/8 Moo 3 in Bophut, in the Chaweng Beach area. It has a daily minyan, a meat restaurant, a dairy pizzeria, a bakery, a mini-market and a mikveh. To join a Shabbat meal, send a WhatsApp message by Thursday.", "Le Beth Habad de Koh Samui se trouve au 39/8 Moo 3 à Bophut, dans le secteur de Chaweng Beach. Il propose un minyan quotidien, un restaurant de viande, une pizzeria laitière, une boulangerie, une supérette et un mikvé. Pour un repas de Chabbat, envoyez un message WhatsApp avant jeudi.")))
    if slug == "koh-phangan":
        extra.append((L3("איפה נמצא בית חב״ד קו פנגן?", "Where is Chabad Koh Phangan?", "Où se trouve le Beth Habad de Koh Phangan ?"),
                      L3("בית חב״ד קופנגן, שנכתב גם חב״ד קו פנגן, נמצא באזור שרי תנו בצד המערבי של האי. יש בו מסעדה בשרית, מכולת כשרה וסעודות שבת בהרשמה בוואטסאפ. במקורות ישנים מופיעה כתובת בהאד רין, ולכן כדאי לוודא את המיקום מול בית חב״ד לפני שמגיעים.", "Chabad Koh Phangan is in the Sri Thanu area on the west side of the island. It has a meat restaurant, a kosher grocery and Shabbat meals by WhatsApp registration. Older sources list an address in Haad Rin, so confirm the location with the Chabad House before you go.", "Le Beth Habad de Koh Phangan se trouve dans le secteur de Sri Thanu, sur la côte ouest de l'île. Il propose un restaurant de viande, une épicerie casher et des repas de Chabbat sur inscription WhatsApp. D'anciennes sources indiquent une adresse à Haad Rin : vérifiez l'emplacement auprès du Beth Habad avant d'y aller.")))
    if slug == "krabi-hillel":
        extra.append((L3("יש בית חב״ד בקראבי?", "Is there a Chabad in Krabi?", "Y a-t-il un Beth Habad à Krabi ?"),
                      L3("בקראבי אין בית חב״ד. המרכז היהודי באזור הוא בית הלל באאו נאנג, עם שלוש תפילות ביום, סעודות שבת בתשלום, מסעדה ומשלוחים למלונות. לפני שמגיעים שולחים הודעת וואטסאפ ומוודאים שעות.", "There is no Chabad House in Krabi. The Jewish center in the area is Hillel House in Ao Nang, with three daily prayers, paid Shabbat meals, a restaurant and delivery to hotels. Send a WhatsApp message before you go to confirm the hours.", "Il n'y a pas de Beth Habad à Krabi. Le centre juif de la région est la Maison Hillel à Ao Nang, avec trois offices par jour, des repas de Chabbat payants, un restaurant et des livraisons aux hôtels. Envoyez un message WhatsApp avant d'y aller pour vérifier les horaires.")))
    if slug == "pai":
        extra.append((L3("מה יש בבית חב״ד פאי?", "What does Chabad Pai offer?", "Que propose le Beth Habad de Pai ?"),
                      L3("בית חב״ד פאי הוא הכתובת הכשרה היחידה בעיירה: בית כנסת, מסעדה בשרית וסעודות שבת בהרשמה בוואטסאפ עד יום חמישי. אין בפאי חנות כשרה ואין מקווה, ולכן מביאים אוכל ארוז מצ'יאנג מאי.", "Chabad Pai is the only kosher address in town: a synagogue, a meat restaurant and Shabbat meals by WhatsApp registration by Thursday. Pai has no kosher shop and no mikveh, so bring packed food from Chiang Mai.", "Le Beth Habad de Pai est la seule adresse casher de la ville : une synagogue, un restaurant de viande et des repas de Chabbat sur inscription WhatsApp avant jeudi. Pai n'a ni épicerie casher ni mikvé : apportez des produits emballés de Chiang Mai.")))
        extra.append((L3("איך מגיעים לבית חב״ד פאי?", "How do you get to Chabad Pai?", "Comment rejoindre le Beth Habad de Pai ?"),
                      L3("בית חב״ד נמצא על Rural Rd 4024 בוויאנג טאי, קצת מחוץ למרכז העיירה. מהרחוב הראשי מגיעים בהליכה קצרה או בקטנוע, ובשבת כדאי לישון במרחק הליכה. הדרך לפאי מצ'יאנג מאי היא כ-130 ק״מ, כארבע שעות במיניוואן.", "Chabad Pai is on Rural Rd 4024 in Wiang Tai, a little outside the town center. It is a short walk or scooter ride from the main street, and on Shabbat it is best to stay within walking distance. Pai is about 130 km from Chiang Mai, roughly four hours by minivan.", "Le Beth Habad de Pai se trouve sur Rural Rd 4024 à Wiang Tai, un peu à l'écart du centre. On y va à pied ou en scooter depuis la rue principale, et le Chabbat mieux vaut dormir à distance de marche. Pai est à environ 130 km de Chiang Mai, soit quatre heures en minivan.")))
        extra.append((L3("איפה אוכלים כשר מחוץ לבית חב״ד בפאי?", "Where can you eat kosher in Pai outside Chabad?", "Où manger casher à Pai en dehors du Beth Habad ?"),
                      L3("מחוץ לבית חב״ד אין בפאי אוכל כשר, גם לא במפלים, בתצפיות ובמערות שבעמק. בטיולי יום יוצאים עם אוכל ארוז או חוזרים לארוחה בבית חב״ד.", "Outside Chabad there is no kosher food in Pai, including at the waterfalls, viewpoints and caves in the valley. On day trips, take packed food or come back to Chabad for a meal.", "En dehors du Beth Habad, il n'y a pas de nourriture casher à Pai, ni aux cascades, points de vue et grottes de la vallée. En excursion, emportez des produits emballés ou revenez manger au Beth Habad.")))
    qa_html = "".join('<h2>%s</h2>%s' % (e(q), qa(e(a))) for q, a in extra + qs[:3])
    # מלונות לפי מרחק מהמקום הזה
    hs = [h for h in P["hotels"] if h["dest"] == d["slug"] and h.get("lat")]
    hs.sort(key=lambda h: dist_m(h["lat"], h["lon"], c["lat"], c["lon"]))
    hotels_html = hotel_concept(hs[:8], d, [c], "h-" + slug)
    _short = re.sub(r" \([A-Za-z ]+\)", "", nm_he)
    hotels_h = L3("מלונות ליד %s" % _short, "Hotels near %s" % nm_en, "Hôtels près de %s" % nm_fr) if hs else qs[3][0]
    others = [x for x in P["chabad"] if x["dest"] == d["slug"] and x is not c]
    oth = ("<h2>" + L3("עוד בתי כנסת ב%s" % X, "More synagogues in %s" % XE, "Autres synagogues à %s" % XE) + "</h2><ul>" + "".join('<li><a href="%s/chabad/%s/">%s</a></li>' % (BASE, x["slug"], e(x["name"])) for x in others) + "</ul>") if others else ""
    nf = sum(1 for x in by_dest("food", d["slug"]) if x.get("level") != "verify")
    food_line = L3(("ב%s יש מקום אוכל אחד בתעודה, עם רמת הכשרות שלו." % X if nf == 1 else "ב%s יש %d מקומות אוכל בתעודה, עם רמת הכשרות של כל אחד." % (X, nf)), ("%s has 1 certified kosher place to eat, with its kashrut level." % XE if nf == 1 else "%s has %d certified kosher places to eat, each with its kashrut level." % (XE, nf)), ("%s compte 1 adresse certifiée casher, avec son niveau de cacherout." % XE if nf == 1 else "%s compte %d adresses certifiées casher, chacune avec son niveau de cacherout." % (XE, nf))) if nf else L3("האוכל הכשר ב%s עובר דרך %s." % (X, JWh), "Kosher food in %s goes through %s." % (XE, JWe[0]), "À %s, la nourriture casher passe par %s." % (XE, JWe[1]))
    food_h = L3("אוכל כשר ב%s" % X, "Kosher food in %s" % XE, "Nourriture casher à %s" % XE)
    if slug == "krabi-hillel":
        food_h = L3("מסעדת בית הלל קראבי", "The Hillel House restaurant in Krabi", "Le restaurant de la Maison Hillel à Krabi")
        food_line = L3("בבית הלל באאו נאנג (יש שכותבים גם \"בית הילל קראבי\") פועלת מסעדה, ויש משלוחים למלונות. לפני שמגיעים שולחים הודעת וואטסאפ, בודקים את שעות הפתיחה ומבקשים לראות תעודת כשרות בתוקף.", "Hillel House in Ao Nang (also written Beit Hillel Krabi) has a restaurant and delivers to hotels. Before you go, send a WhatsApp message, check the opening hours and ask to see a valid kashrut certificate.", "La Maison Hillel à Ao Nang (aussi appelée Beit Hillel Krabi) a un restaurant et livre aux hôtels. Avant d'y aller, envoyez un message WhatsApp, vérifiez les horaires et demandez à voir un certificat de cacherout en cours de validité.")
    food_more = ""
    if slug == "krabi-hillel":
        food_more = '<p>' + L3("עוד על אוכל", "More on", "En savoir plus sur la nourriture") + ' <a href="%s/blog/krabi-kosher-ao-nang/">%s</a> ' % (BASE, e(L3("כשר בקראבי ובאאו נאנג", "kosher food in Krabi and Ao Nang", "casher à Krabi et Ao Nang"))) + L3("- במדריך המלא.", "- in the full guide.", "- dans le guide complet.") + '</p>'
    if slug in ("bangkok-sukhumvit", "bangkok-khao-san"):
        food_more = '<p>' + L3("כל המקומות בקאו סאן ובסוקומוויט:", "Every place in Khao San and Sukhumvit:", "Toutes les adresses à Khao San et Sukhumvit :") + ' <a href="%s/blog/kosher-restaurants-bangkok/">%s</a>.</p>' % (BASE, e(L3("מסעדות כשרות בבנגקוק", "kosher restaurants in Bangkok", "restaurants casher à Bangkok")))
    if slug == "pai":
        desc = L3("בית חב״ד פאי, הכתובת הכשרה היחידה בעיירה: בית כנסת, מסעדה בשרית וסעודות שבת בהרשמה. כתובת, טלפון ומלונות במרחק הליכה.", "Chabad Pai, the only kosher address in town: synagogue, meat restaurant and Shabbat meals by registration. Address, phone and hotels within walking distance.", "Beth Habad de Pai, la seule adresse casher de la ville : synagogue, restaurant de viande et repas de Chabbat sur inscription. Adresse, téléphone et hôtels à proximité.")
    bbox = "%f,%f,%f,%f" % (c["lon"] - .006, c["lat"] - .004, c["lon"] + .006, c["lat"] + .004)
    osm = poi_map(d, [c], by_dest("food", d["slug"]), by_dest("shops", d["slug"]), hs, (c["lat"], c["lon"]))
    body = f"""<div class="wrap">
<nav class="crumbs" aria-label="פירורי לחם"><a href="{BASE}/">בית</a><span>/</span><a href="{BASE}/d/{d['slug']}/">{e(X)}</a><span>/</span><b>{e(nm_he)}</b></nav>
<div class="prose" style="max-width:none"><div class="eyebrow" style="margin-top:10px">{e(X)}</div><h1 style="font-size:36px">{e(h1)}</h1>
<p class="lead2">{e(desc)}</p></div>
{bar}
<div class="dlayout solo"><div class="dmain">
<section class="sec chtop"><div>{chabad_block(c, d)}</div><div>{osm}</div></section>
<section class="sec">{qa_html}</section>
<section class="sec">{shabbat_card(d)}</section>
<section class="sec" id="hotels"><h2>{e(hotels_h)}</h2>{qa(e(qs[3][1]))}{hotels_html}{hotel_more([c], d)}{hotels_link(d)}{support()}</section>
<section class="sec"><h2>{e(food_h)}</h2><p>{e(food_line)}</p>{food_more}<a class="btn sec2" href="{BASE}/d/{d['slug']}/#food">{e(L3("לכל האוכל הכשר ב%s" % X, "All kosher food in %s" % XE, "Toute la nourriture casher à %s" % XE))}</a></section>
<section class="sec">{oth}<p><a href="{BASE}/d/{d['slug']}/">{e(L3("המדריך המלא ל%s הכשרה" % X, "The full guide to kosher %s" % XE, "Le guide complet de %s casher" % XE))}</a> · <a href="{BASE}/">{e(L3("כל תאילנד הכשרה", "All of kosher Thailand", "Toute la Thaïlande casher"))}</a></p></section>
<p class="small muted">{e(L3("נבדק לאחרונה", "Last checked", "Dernière vérification"))}: {UPD_HE}</p>
</div></div></div>"""
    ld = [{"@context": "https://schema.org", "@type": ["PlaceOfWorship", "Synagogue"], "name": nm_he, "url": URL + "/chabad/%s/" % slug,
           "address": {"@type": "PostalAddress", "streetAddress": c["addr"], "addressLocality": XE, "addressCountry": "TH"},
           "geo": {"@type": "GeoCoordinates", "latitude": c["lat"], "longitude": c["lon"]}, **({"telephone": c["phone"]} if c.get("phone") else {})},
          faq_ld(extra + qs), breadcrumb([("בית", ""), (X, "d/%s/" % d["slug"]), (nm_he, "chabad/%s/" % slug)])]
    write("chabad/" + slug, page("chabad/%s/" % slug, ttl, desc, body, active="", jsonld=ld, og_img=d["img"]["u"]))

CHAT_NAMES = {"bkk-lumphini": ("Lumphini Park", "Parc Lumphini"), "bkk-jimthompson": ("Jim Thompson House", "Maison de Jim Thompson"), "cnx-umong": ("Wat Umong forest temple", "Temple Wat Umong dans la forêt"),
              "kpg-phaeng": ("Phaeng Waterfall and Domsila Viewpoint", "Cascade Phaeng et point de vue Domsila"), "kpg-fullmoon": ("Full Moon Party", "Full Moon Party"), "kpg-haadyao": ("Haad Yao Beach", "Plage de Haad Yao"),
              "pai-yunlai": ("Yun Lai Viewpoint", "Point de vue Yun Lai"), "pai-santichon": ("Santichon Chinese Village", "Village chinois de Santichon"), "pai-whitebuddha": ("White Buddha, Wat Phra That Mae Yen", "Bouddha blanc, Wat Phra That Mae Yen"), "pty-jomtien": ("Jomtien Beach", "Plage de Jomtien")}
def walk_from_x(h, L, tr):
    """מרחק מלא: כמה, ומאיפה בדיוק. למשל: כ-3 דק' הליכה מבית חב״ד פוקט."""
    n = nearest(h)
    if not n: return ""
    m, nm = n[0], tr(n[1]).strip(); mn = max(1, round(m / 80)); km = "%.1f" % (m / 1000)
    fr = ("du " if nm.startswith("Beth") else "de la " if nm.startswith("Synagogue") else "de ") + nm
    the = "" if nm.startswith(("Chabad", "Hillel")) else "the "
    if m < 25: return {"he": "באותו בניין עם " + nm, "en": "In the same building as " + the + nm, "fr": "Dans le même bâtiment que " + {"du ": "le ", "de la ": "la "}.get(fr[:len(fr) - len(nm)], "") + nm}[L]
    if m > 2500: return {"he": "%s ק״מ מ%s, צריך רכב" % (km, nm), "en": "%s km from %s%s, by car" % (km, the, nm), "fr": "À %s km %s, en voiture" % (km.replace(".", ","), fr)}[L]
    if mn == 1: return {"he": "כדקה הליכה מ" + nm, "en": "About a 1-minute walk from " + the + nm, "fr": "À environ 1 min à pied " + fr}[L]
    return {"he": "כ-%d דק' הליכה מ%s" % (mn, nm), "en": "About %d minutes' walk from %s%s" % (mn, the, nm), "fr": "À environ %d min à pied %s" % (mn, fr)}[L]

def chat_src():
    """מאגר הפריטים של הצ'אט: שמות, עובדות וקישורי שותפים, בשלוש שפות. נבנה ל-chat/kb-src.json."""
    mk = lambda u: u.replace("marker=%s&" % TP["marker"], "marker=%s.chat&" % TP["marker"]) if "tp.media/r?" in u else u
    out = {}; HF = json.load(open(os.path.join(ROOT, "chat/facts/hotels.json"), encoding="utf-8"))
    for L in ("he", "en", "fr"):
        tr = (lambda x: x) if L == "he" else (lambda x, L=L: TRL(x, L))
        ln = lambda u, L=L: mk(partner_lang(u, L))
        pre = "" if L == "he" else L + "/"
        gm = lambda q, L=L: gmaps(q).replace("&hl=iw", {"he": "&hl=iw", "en": "&hl=en", "fr": "&hl=fr"}[L])
        items = {}
        for d in DESTS:
            s = d["slug"]; du = "/%sd/%s/" % (pre, s)
            for i, c in enumerate(by_dest("chabad", s)):
                items["c-%s-%d" % (s, i + 1)] = {"t": "chabad", "d": s, "n": tr(c["name"]), "f": [", ".join(tr(x) for x in c["services"]), c["addr"], c.get("phone") or ""],
                                                 "u": ("/%schabad/%s/" % (pre, c["slug"])) if c.get("slug") else du + "#chabad", "nav": gm(tr(c["name"]) + " " + c["addr"] + " " + d["en"])}
            for kind, k in (("food", "f"), ("shops", "s")):
                for i, f in enumerate(by_dest(kind, s)):
                    items["%s-%s-%d" % (k, s, i + 1)] = {"t": kind, "d": s, "n": tr(f["name"]), "lv": f["level"], "f": [tr(f["kind"]), tr(f.get("sup") or ""), tr(f["addr"]), f.get("phone") or "", tr(f.get("hours") or ""), tr(f.get("note") or "")],
                                                         "u": du + "#" + kind, "nav": gm(tr(f["name"]) + " " + tr(f["addr"]) + " Thailand")}
            hs = sorted([h for h in by_dest("hotels", s) if not HF.get(h["booking_slug"] or "", {}).get("closed")], key=lambda h: (nearest(h) or (9e9,))[0])
            for i, h in enumerate(hs):
                b = h["booking_slug"]; hf = HF.get(b or ("zenseana" if "Zenseana" in h["name"] else ""), {})
                bk = booking_hotel(b) if b else booking(h["name"] + " " + d["en"])
                items["h-%s-%d" % (s, i + 1)] = {"t": "hotel", "d": s, "n": h["name"], "f": [tr(h["tier"]), tr(walk_label(h)), tr((nearest(h) or (0, ""))[1]), tr(h.get("info") or ""), tr(h.get("flag") or "")],
                                                 "c": hf.get("c", {}).get(L) or tr(h.get("info") or ""), "w": walk_from_x(h, L, tr), "x2": hf.get("f", ""), "a": hf.get("a", ""), "bk": bk if L == "he" else bk.replace(".he.html", LANGS[L]["booking"])}
            A = APAGES.get(s, {}); byid = {x["id"]: x for x in ATTR if x["dest"] == s}; seen = set()
            for it in A.get("items", []) + [{"ref": k} for k in byid]:
                r = it["ref"]
                if r in seen: continue
                seen.add(r); x = byid.get(r, {}); dt = ADET.get(s, {}).get(r, {})
                q = it.get("q") or x.get("q") or it.get("h") or x["name"]; name = x.get("name") or it["h"]; nm = tr(name)
                if L != "he" and re.search("[א-ת]", nm): nm = q if not re.search("[א-ת]", q) else CHAT_NAMES[r][0 if L == "en" else 1]
                gids = it.get("gyg") or []; kid = it.get("klook") or x.get("klook")
                if GYG_ID and gids and A.get("gyg_loc"): bx, bn = "https://www.getyourguide.com/%s%s/-t%s/?partner_id=%s&cmp=kohsher-chat" % ({"he": "he-il/", "en": "", "fr": "fr-fr/"}[L], A["gyg_loc"], gids[0], GYG_ID), "GetYourGuide"
                elif kid: bx, bn = ln(klook_activity(kid)), "Klook"
                else: bx, bn = "https://www.getyourguide.com/%ss/?q=%s&partner_id=%s&cmp=kohsher-chat" % ({"he": "he-il/", "en": "", "fr": "fr-fr/"}[L], quote_plus(q if d["en"].lower() in q.lower() else q + " " + d["en"]), GYG_ID), "GetYourGuide"
                full = [it.get("h", ""), it.get("area", ""), it.get("time", ""), it.get("when", ""), ("ילדים: " + it["kids"]) if it.get("kids") else "", it.get("body", ""), it.get("tip", "")]
                for k, v in dt.items():
                    if k in ("s", "t", "d"): continue
                    full += [" - ".join(map(str, z)) if isinstance(z, list) else str(z) for z in v] if isinstance(v, list) else [str(v)]
                items["a-" + r] = {"t": "tour", "d": s, "n": nm, "f": [tr(x.get("blurb") or "") or it.get("body", "")[:160], tr(x.get("time") or it.get("time") or "")], "x2": "\n".join(z for z in full if z),
                                   "x": bx, "b": bn, "wp": 1 if re.search(r"בודהה|וואט |מקדש(?! פילים)|Buddha|\bWat\b|Temple", name + " " + it.get("h", "") + " " + q) and "פילים" not in name else 0, "ls": 0 if (gids and A.get("gyg_loc")) or kid else 1, "nav": gm(q + " " + d["en"] + " Thailand")}
                if L == "he" and dt: items["a-" + r]["u"] = "/d/%s/attractions/%s/" % (s, dt["s"])
            # קישור לחיפוש מלונות סביב בית חב״ד או בית הכנסת. קיים בכל יעד, גם כשאין באתר רשימת מלונות
            for i, c in enumerate(by_dest("chabad", s)):
                near = map_near(c["lat"], c["lon"], "kohsher-chat")
                items["o-near-%s-%d" % (s, i + 1)] = {"t": "near", "d": s, "nm": tr(c["name"]), "x": near if L == "he" else near.replace("ljs=en&currency=ILS", "ljs=" + L), "b": "Stay22"}
            items["o-transfer-" + s] = {"t": "transfer", "d": s, "x": ln(transfer_url(s)), "b": "Kiwitaxi" if s in KIWI else "Klook"} if transfer_url(s) else None
            items["o-car-" + s] = {"t": "car", "d": s, "x": ln(cars(s)), "b": "Localrent"} if s in CARS else None
            items["o-bike-" + s] = {"t": "bike", "d": s, "x": ln(bikes(s)), "b": "BikesBooking"} if s in BIKES else None
            items["o-flight-" + s] = {"t": "flight", "d": s, "fly": FLY[s][0], "tpl": mk(tp_tpl("aviasales")), "x": mk(flights(FLY[s][0])), "b": "Aviasales"}
        items["o-esim"] = {"t": "esim", "d": "", "x": ln(YESIM), "b": "Yesim"}
        out[L] = {"dests": [{"s": d["slug"], "n": tr(d["name"]), "en": d["en"], "he": d["name"], "lat": d["lat"], "lon": d["lon"],
                             "f": {k: tr(d.get(k) or "") for k in ("tagline", "getting", "shabbat", "mikveh")}} for d in DESTS],
                  "items": {k: v for k, v in items.items() if v}}
    json.dump(out, open(os.path.join(ROOT, "chat/kb-src.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

exec(compile(open(os.path.join(ROOT, "src/hotel_pages.py"), encoding="utf-8").read(), "src/hotel_pages.py", "exec"), globals())

if __name__ == "__main__":
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    assets(); home()
    for d in DESTS: dest_page(d)
    for _s in APAGES: attr_page(_s)
    attr_detail_pages(); transfer_pages()
    for c in P["chabad"]: chabad_page(c)
    hotels_hub()
    for k in HOLI: holiday_page(k)
    packing_page()
    kashrut(); info(); shabbat(); nocert(); guide(); join(); about(); accessibility(); site_info(); privacy(); terms(); etiquette(); pub = blog(); notfound(); machine(pub)
    for L in LANGS: make_en(L)
    # תוכן שנועד רק לגרסאות התרגום (tr-only) יוצא מהעמודים בעברית
    for _r, _ds, _fs in os.walk(OUT):
        if os.path.relpath(_r, OUT).split(os.sep)[0] in LANGS: continue
        for _f in _fs:
            if _f.endswith(".html"):
                _p = os.path.join(_r, _f); _t = open(_p, encoding="utf-8").read()
                if 'data-tro="1"' in _t:
                    open(_p, "w", encoding="utf-8").write(re.sub(r'<div class="tr-only" data-tro="1">.*?</div><!--/tro-->', "", _t, flags=re.S))
    # Stay22: כל קישור Booking בעמודים עוטף בקישור שותפים (התאריכים עדיין נכנסים לקישור הפנימי ב-JS)
    for _r, _, _fs in os.walk(OUT):
        for _f in _fs:
            if _f.endswith(".html"):
                _p = os.path.join(_r, _f); _t = open(_p, encoding="utf-8").read(); _t2 = stay22(_t)
                if _t2 != _t: open(_p, "w", encoding="utf-8").write(_t2)
    # כל קישור שותפים נושא את העמוד שממנו לחצו, כדי לדעת איזה עמוד מכניס (בלי שום מידע על הגולש)
    for _r, _, _fs in os.walk(OUT):
        for _f in _fs:
            if _f == "index.html":
                _p = os.path.join(_r, _f); _t = open(_p, encoding="utf-8").read(); _id = page_mark(os.path.relpath(_r, OUT))
                _t2 = re.sub(r"(marker=815182)(?=&)", r"\1.ks_" + _id, _t)
                _t2 = re.sub(r"(campaign=kohsher(?:-[a-z]+)*|[&;]cmp=kohsher(?:-[a-z]+)*)(?=[&\"'])", r"\1-p_" + _id, _t2)
                if _t2 != _t: open(_p, "w", encoding="utf-8").write(_t2)
    # גילוי נאות על קישורי שותפים בראש כל עמוד באנגלית ובצרפתית שיש בו קישורי הזמנה (FTC ודיני הגנת הצרכן באיחוד)
    _AFF = re.compile(r'href="[^"]*(tp\.media/r|booking\.com|klook\.com|kiwitaxi|12go\.asia|yesim|localrent|bikesbooking|getyourguide|agoda|aviasales|//www\.trip\.com)', re.I)
    _AN = {"en": ('<p class="affnote" role="note"><b>Affiliate links:</b> this page contains booking links. If you book through them, we may earn a commission from the provider at no extra cost to you. It never affects which places we list or how we rate their kashrut. <a href="%s/en/about/">How we earn</a></p>'),
           "fr": ('<p class="affnote" role="note"><b>Liens affiliés :</b> cette page contient des liens de réservation. Si vous réservez par leur intermédiaire, nous pouvons percevoir une commission du prestataire, sans surcoût pour vous. Cela n\'influence jamais les adresses que nous présentons ni le niveau de cacherout que nous indiquons. <a href="%s/fr/about/">Comment nous sommes rémunérés</a></p>')}
    for L in LANGS:
        for _r, _, _fs in os.walk(os.path.join(OUT, L)):
            for _f in _fs:
                if not _f.endswith(".html"): continue
                _p = os.path.join(_r, _f); _t = open(_p, encoding="utf-8").read()
                if (_AFF.search(_t) or "my-guide" in _r) and "</h1>" in _t and 'class="affnote"' not in _t:
                    _i = _t.index("</h1>") + 5
                    _t = _t[:_i] + _AN[L] % BASE + _t[_i:]
                    open(_p, "w", encoding="utf-8").write(_t)
    # ווידג'ט Klook: בצרפתית locale=fr (בעברית ובאנגלית en)
    for _r, _, _fs in os.walk(os.path.join(OUT, "fr")):
        for _f in _fs:
            if _f.endswith(".html"):
                _p = os.path.join(_r, _f); _t = open(_p, encoding="utf-8").read()
                if "tpscr.com/content" in _t:
                    open(_p, "w", encoding="utf-8").write(_t.replace("&amp;locale=en&amp;city_id=", "&amp;locale=fr&amp;city_id="))
    localize_wm_images()
    machine(pub)  # שוב אחרי שכל גרסאות השפה נכתבו, כדי ש-lastmod ייגזר מהתוכן הסופי
    shutil.rmtree(os.path.join(OUT, "_tr"), ignore_errors=True)
    # מאגר הידע של הצ'אט נבנה תמיד יחד עם האתר. אם הוא נכשל - הבנייה כולה נעצרת, כדי שלא יתפרסם מאגר ישן
    chat_src()
    import subprocess
    subprocess.run(["node", os.path.join(ROOT, "chat/build-kb.mjs")], check=True)
    import newtab; newtab.run(OUT)  # קישור לאתר אחר נפתח בלשונית חדשה. תמיד אחרון
    n = sum(len(f) for _, _, f in os.walk(OUT))
    print("built", n, "files into", OUT)
