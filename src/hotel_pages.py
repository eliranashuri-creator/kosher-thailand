# עמודי מלונות לשומרי שבת: עמוד השוואה (hotels/) ועמוד לכל מלון. נטען מתוך build.py ומשתמש בפונקציות שלו.
# רמות אמינות למידע על שבת: official = כתוב באתר המלון. reported = מופיע במדריכי טיולים כשרים, לא אושר מול המלון. אין = לא ידוע לנו.
SHB = {  # booking_slug: (מפתח, עזרה בדלתות, )
 "centra-by-centara-avenue-pattaya": ("official", None), "bedtime-samui": ("reported", "reported"), "banana-fan-sea-resort": ("reported", None),
 "avani-chaweng-samui-resort": (None, "reported"), "mercure-samui-chaweng-tana": (None, "reported"), "movenpick-myth-phuket-patong-resort": (None, "reported"),
 "four-points-by-sheraton-phuket-patong-beach-resort": (None, "reported"), "chillax-heritage": (None, "reported"), "new-siam-riverside": (None, "reported")}
def _H(slug, rooms, ci, co, addr, am, fam, note, floors=None): return dict(slug=slug, rooms=rooms, ci=ci, co=co, addr=addr, am=am.split(), fam=fam, note=note)
HP = {  # עובדות מאתרי המלונות עצמם (chat/facts/hotels.json)
 "kimpton-kitalay-samui-an-ihg": _H("kimpton-kitalay-samui", 138, "15:00", "12:00", "Choeng Mon, Koh Samui", "beach pool kids gym spa lift",
   ("יש חדרים מחוברים, מועדון ילדים ושירות בייביסיטר.", "Connecting rooms, a kids' club and babysitting are available.", "Chambres communicantes, club enfants et baby-sitting disponibles."),
   ("עמדת בוקר כשרה פועלת במלון מדי יום, מטעם בייקרי 26 (השגחת איגוד הרבנים, רמה רגילה). המלון רחוק מבית חב״ד, ולכן הוא מתאים יותר לימי חול.", "A kosher breakfast corner by Bakery 26 (Igud HaRabanim supervision, regular level) runs at the hotel daily. The hotel is far from Chabad, so it suits weekdays better.", "Un coin petit-déjeuner casher de Bakery 26 (supervision Igoud HaRabanim, niveau courant) fonctionne chaque jour à l'hôtel. L'hôtel est loin du Beth Habad : il convient mieux en semaine.")),
 "grand-beach-resort-samui": _H("centara-reserve-samui", None, None, None, "38/2 Moo 3, Bophut, Koh Samui", "beach pool gym spa",
   ("סוויטות וחדרי Luxury Ocean מתאימים לשלושה מבוגרים ושני ילדים. חלק מחדרי ה-Deluxe מיועדים לשני מבוגרים בלבד.", "Suites and Luxury Ocean rooms fit three adults and two children. Some Deluxe rooms are for two adults only.", "Les suites et chambres Luxury Ocean accueillent trois adultes et deux enfants. Certaines chambres Deluxe sont réservées à deux adultes."),
   ("בארוחת הבוקר יש עמדת חביתות לשומרי כשרות עם כלים חד-פעמיים. זו עמדה בתוך חדר האוכל הרגיל, ולכן שואלים את המלון מי משגיח עליה.", "Breakfast includes an omelette station for kosher keepers with disposable dishes. It is a station inside the regular dining room, so ask the hotel who supervises it.", "Le petit-déjeuner propose un coin omelettes pour les clients casher avec vaisselle jetable. Il se trouve dans la salle à manger ordinaire : demandez à l'hôtel qui le supervise.")),
 "avani-chaweng-samui-resort": _H("avani-chaweng-samui", 80, "15:00", "12:00", "Chaweng Beach, Koh Samui", "beach pool gym lift adults",
   ("המלון למבוגרים בלבד, מגיל 18.", "Adults only, from age 18.", "Réservé aux adultes, à partir de 18 ans."),
   ("המלון צמוד למועדון חוף עם מוזיקה, אז מי שמחפש ליל שבת שקט מבקש חדר בצד הרחוק ממנו.", "The hotel is next to a beach club with music, so for a quiet Friday night ask for a room on the far side.", "L'hôtel jouxte un club de plage avec musique : pour un vendredi soir calme, demandez une chambre du côté opposé.")),
 "banana-fan-sea-resort": _H("banana-fan-sea-resort", 74, None, None, "201 Moo 2, Chaweng Beach Road, Koh Samui", "beach pool",
   ("יש כמה סוגי חדרים, עד וילה של שני חדרי שינה על החוף, ולפי המידע שלנו עד 6 אנשים בחדר.", "Room types go up to a two-bedroom beachfront villa, with up to 6 people per room according to our information.", "Plusieurs types de chambres, jusqu'à une villa de deux chambres en bord de plage, et jusqu'à 6 personnes par chambre selon nos informations."),
   ("המלון נמצא בקצה הדרומי של חוף צ'אוונג, באותו אזור כמו בית חב״ד ורוב המסעדות הכשרות.", "The hotel is at the south end of Chaweng Beach, in the same area as Chabad and most of the kosher restaurants.", "L'hôtel se trouve à l'extrémité sud de Chaweng Beach, dans le même secteur que le Beth Habad et la plupart des restaurants casher.")),
 "mercure-samui-chaweng-tana": _H("mercure-samui-chaweng-tana", 85, "14:00", "12:00", "Chaweng Beach Road, Koh Samui", "beach pool gym access",
   ("עד 3 אנשים בחדר. משפחה גדולה יותר תצטרך שני חדרים או וילה.", "Up to 3 people per room. A larger family will need two rooms or a villa.", "Jusqu'à 3 personnes par chambre. Une famille plus nombreuse aura besoin de deux chambres ou d'une villa."),
   ("יש שני אגפים, אחד בגן ואחד על החוף, והכביש עובר ביניהם. כשמזמינים בודקים באיזה אגף החדר.", "There are two wings, garden and beach, with the road between them. Check which wing your room is in when you book.", "Il y a deux ailes, jardin et plage, séparées par la route. Vérifiez dans quelle aile se trouve votre chambre.")),
 "the-library": _H("the-library-samui", 46, None, None, "14/1 Moo 2, Bophut, Koh Samui", "beach pool gym spa",
   ("סטודיו, סוויטות ווילות. מתאים בעיקר לזוגות.", "Studios, suites and villas. Mostly suits couples.", "Studios, suites et villas. Convient surtout aux couples."),
   ("הקבלה פתוחה 24 שעות, וזה עוזר כשצריך מישהו שיפתח דלת בשעה מאוחרת.", "Reception is open 24 hours, which helps if you need someone to open a door late.", "La réception est ouverte 24h/24, pratique s'il faut quelqu'un pour ouvrir une porte tard.")),
 "movenpick-myth-phuket-patong-resort": _H("movenpick-myth-patong", 235, "15:00", "12:00", "27/9 Rat Uthit 200 Pee Road, Patong, Phuket", "pool kidspool gym spa parking access",
   ("סוויטה משפחתית לארבעה, עם מיטה זוגית ושתי מיטות יחיד. חדרי Deluxe מתאימים לעד 3.", "The Family Suite sleeps four, with one king and two single beds. Deluxe rooms fit up to 3.", "La Family Suite accueille quatre personnes, avec un lit king et deux lits simples. Les chambres Deluxe conviennent jusqu'à 3 personnes."),
   ("חוף פטונג נמצא במרחק 1.2 ק״מ, כ-18 דקות הליכה. בימי חול יש הסעה חינם לחוף.", "Patong Beach is 1.2 km away, about an 18-minute walk. There is a free beach shuttle on weekdays outside Shabbat.", "La plage de Patong est à 1,2 km, soit environ 18 minutes à pied. Une navette gratuite dessert la plage.")),
 "four-points-by-sheraton-phuket-patong-beach-resort": _H("four-points-patong", 600, "15:00", "12:00", "198/8-9 Thawewong Road, Patong, Phuket", "beach pool kidspool kids gym parking",
   ("מועדון ילדים וגן משחקים בחינם, בריכות ילדים ובייביסיטר.", "Free kids' club and playground, kids' pools and babysitting.", "Club enfants et aire de jeux gratuits, bassins enfants et baby-sitting."),
   ("זה ריזורט גדול מאוד. מבקשים חדר בקומה נמוכה וקרוב לכניסה, כדי לקצר את ההליכה בתוך המלון בשבת.", "This is a very large resort. Ask for a room on a low floor near the entrance, to shorten the walk inside the hotel on Shabbat.", "C'est un très grand complexe. Demandez une chambre à un étage bas, près de l'entrée, pour marcher moins dans l'hôtel le Chabbat.")),
 "phuket-graceland-resort-and-spa": _H("phuket-graceland-resort", 600, None, None, "Patong, Phuket", "pool",
   ("יש חדרי משפחה, גם עם גישה ישירה לבריכה, וברוב החדרים שתי מיטות.", "There are family rooms, some with direct pool access, and most rooms have two beds.", "Chambres familiales, certaines avec accès direct à la piscine, et la plupart des chambres ont deux lits."),
   ("כמעט לכל חדר יש מרפסת. גם כאן מדובר בריזורט גדול, אז מבקשים חדר קרוב לכניסה.", "Almost every room has a balcony. This too is a large resort, so ask for a room near the entrance.", "Presque toutes les chambres ont un balcon. C'est aussi un grand complexe : demandez une chambre près de l'entrée.")),
 "ibis-patong-phuket": _H("ibis-phuket-patong", None, "14:00", "12:00", "10 Chalermphrakiat Road, Patong, Phuket", "pool parking access",
   ("חדר משפחה לארבעה, עם מיטה זוגית ומיטת קומתיים. חדר רגיל מתאים לעד 3.", "The Family Room sleeps four, with a double and a bunk bed. A standard room fits up to 3.", "La chambre familiale accueille quatre personnes, avec un lit double et des lits superposés. Une chambre standard convient jusqu'à 3 personnes."),
   ("המלון נמצא כ-5 דקות הליכה מחוף פטונג, ולכן בשבת אפשר להגיע ברגל גם לבית חב״ד וגם לים.", "The hotel is about 5 minutes' walk from Patong Beach, so on Shabbat both Chabad and the sea are walkable.", "L'hôtel est à environ 5 minutes à pied de la plage : le Chabbat, le Beth Habad et la mer sont accessibles à pied.")),
 "chillax-heritage": _H("chillax-heritage-khaosan", None, None, None, "10 Phra Athit Road, Bangkok", "pool",
   ("חדרי Deluxe ו-Premier בלבד, מיטה זוגית או שתי מיטות. מתאים בעיקר לזוגות.", "Deluxe and Premier rooms only, king or twin beds. Mostly suits couples.", "Chambres Deluxe et Premier uniquement, lit king ou lits jumeaux. Convient surtout aux couples."),
   ("הבריכה על הגג. מי שלא משתמש במעלית בשבת מבקש חדר בקומה נמוכה.", "The pool is on the roof. If you don't use the elevator on Shabbat, ask for a low floor.", "La piscine est sur le toit. Si vous n'utilisez pas l'ascenseur le Chabbat, demandez un étage bas.")),
 "riva-surya-bangkok": _H("riva-surya-bangkok", 68, None, None, "23 Phra Athit Road, Bangkok", "pool gym",
   ("חדרים בגודל 30-48 מ״ר, ברובם מרפסת.", "Rooms are 30-48 sqm, most with a balcony.", "Chambres de 30 à 48 m², la plupart avec balcon."),
   ("המלון על הנהר, באותו רחוב כמו Chillax Heritage, וקרוב לסירות הנהר ולארמון הגדול לימי חול.", "The hotel is on the river, on the same street as Chillax Heritage, and close to the river boats and the Grand Palace for weekdays.", "L'hôtel est au bord du fleuve, dans la même rue que Chillax Heritage, proche des bateaux et du Grand Palais pour les jours de semaine.")),
 "hilton-garden-inn-bangkok-silom": _H("hilton-garden-inn-bangkok-silom", None, "15:00", "12:00", "320 Silom Road, Bangkok", "pool gym parking",
   ("יש עריסות לפי בקשה.", "Cribs are available on request.", "Lits bébé disponibles sur demande."),
   ("בית הכנסת הספרדי אבן חן נמצא במלון. בקומת המרתף פועל מועדון עם מוזיקה חיה, אז מבקשים חדר בקומה שקטה.", "The Sephardi synagogue Even Chen is inside the hotel. A live-music club operates in the basement, so ask for a quiet floor.", "La synagogue séfarade Even Hen se trouve dans l'hôtel. Un club avec musique live occupe le sous-sol : demandez un étage calme.")),
 "sheraton-grande-sukhumvit-a-luxury-collection": _H("sheraton-grande-sukhumvit", 420, "15:00", "12:00", "250 Sukhumvit Road, Bangkok", "pool gym spa parking",
   ("יש שירות בייביסיטר.", "Babysitting is available.", "Service de baby-sitting disponible."),
   ("המלון מחובר לתחנת הרכבת העילית אסוק, וזה נוח לימי חול ולהגעה לפני שבת בלי פקקים.", "The hotel is connected to Asok BTS station, handy on weekdays and for arriving before Shabbat without traffic.", "L'hôtel est relié à la station BTS Asok, pratique en semaine et pour arriver avant Chabbat sans embouteillages.")),
 "shangri-la-chiang-mai": _H("shangri-la-chiang-mai", 277, None, None, "89/8 Chang Klan Road, Chiang Mai", "pool parking",
   ("יש שירות בייביסיטר.", "Babysitting is available.", "Service de baby-sitting disponible."),
   ("המלון באותו רחוב כמו בית חב״ד, ליד הבזאר הלילי.", "The hotel is on the same street as Chabad, near the Night Bazaar.", "L'hôtel est dans la même rue que le Beth Habad, près du Night Bazaar.")),
 "yaang-come-village": _H("yaang-come-village", None, None, None, "90/3 Sridonchai Road, Chiang Mai", "pool",
   ("חדר משפחה בגודל 66 מ״ר, עם מיטה זוגית ושתי מיטות באזור נפרד.", "The Family room is 66 sqm, with a king bed and twin beds in a separate area.", "Chambre familiale de 66 m², avec un lit king et des lits jumeaux dans un espace séparé."),
   ("בכל חדר יש מרפסת, והבריכה עם מי מלח.", "Every room has a balcony, and the pool is saltwater.", "Chaque chambre a un balcon, et la piscine est à l'eau salée.")),
 "centra-by-centara-avenue-pattaya": _H("shilat-avenue-pattaya", 51, None, None, "198/30 Moo 9, Soi Buakhao, Pattaya", "pool",
   ("החדרים מיועדים לשני מבוגרים וילד אחד.", "Rooms are for two adults and one child.", "Les chambres sont prévues pour deux adultes et un enfant."),
   ("לפי אתר המלון יש מזוזה בכל חדר, ובשבת לא עושים צ'ק-אאוט. מי שנשאר עד צאת השבת משלם תוספת מיוחדת על יציאה מאוחרת.", "According to the hotel's website, every room has a mezuzah and there is no check-out on Shabbat. Guests who stay until Shabbat ends pay a special late-departure supplement.", "Selon le site de l'hôtel, chaque chambre a une mezouza et il n'y a pas de départ pendant le Chabbat. Rester jusqu'à la fin du Chabbat entraîne un supplément spécial de départ tardif.")),
}
HP["movenpick-myth-phuket-patong-resort"]["note"] = ("חוף פטונג נמצא במרחק 1.2 ק״מ, כ-18 דקות הליכה. יש הסעה חינם לחוף לאורחי המלון.", "Patong Beach is 1.2 km away, about an 18-minute walk. The hotel runs a free beach shuttle for guests.", "La plage de Patong est à 1,2 km, soit environ 18 minutes à pied. L'hôtel propose une navette gratuite vers la plage.")
AMN = {"beach": ("על החוף", "On the beach", "Sur la plage"), "pool": ("בריכה", "Pool", "Piscine"), "kidspool": ("בריכת ילדים", "Kids' pool", "Bassin enfants"), "kids": ("מועדון ילדים", "Kids' club", "Club enfants"),
       "gym": ("חדר כושר", "Gym", "Salle de sport"), "spa": ("ספא", "Spa", "Spa"), "parking": ("חניה", "Parking", "Parking"), "lift": ("מעלית", "Elevator", "Ascenseur"), "access": ("נגיש לכיסא גלגלים", "Wheelchair accessible", "Accessible en fauteuil roulant"), "adults": ("למבוגרים בלבד", "Adults only", "Réservé aux adultes")}
HFACT = json.load(open(os.path.join(ROOT, "chat/facts/hotels.json"), encoding="utf-8"))
hurl = lambda h: "hotels/%s/" % HP[h["booking_slug"]]["slug"] if h["booking_slug"] in HP else None
_yes = L3("כן, לפי אתר המלון", "Yes, per the hotel's website", "Oui, selon le site de l'hôtel")
_rep = L3("דווח, לא אושר", "Reported, not confirmed", "Signalé, non confirmé")
_unk = L3("לא ידוע, לשאול", "Unknown, ask", "Inconnu, à demander")
def st_cell(v): return '<div class="hs hs-%s">%s</div>' % ({"official": "y", "reported": "r"}.get(v, "u"), e({"official": _yes, "reported": _rep}.get(v, _unk)))
def wmin(m): return max(1, round(m / 80))
def W3(h):
    f = [walk_from_x(h, "he", lambda x: x), walk_from_x(h, "en", lambda x: TRL(x, "en")), walk_from_x(h, "fr", lambda x: TRL(x, "fr"))]
    L3(f[0] + ".", f[1] + ".", f[2] + ".")
    return L3(*f)
MSG = ("Hello,\nWe are Shabbat-observant guests staying from [date] to [date]. From Friday sunset until Saturday night we do not use electronic key cards or elevators. "
       "Could you please confirm:\n1. Can we have a regular (metal) key, or can a staff member open our door on request?\n2. Can we have a room on a low floor, reachable by stairs?\n"
       "3. Will the lights and air conditioning stay on if the key card is not used?\n4. Are there automatic doors or motion-sensor lights on the way to the room?\n5. Can we check out on Saturday night, and is there a fee?\nThank you.")
def msg_box():
    return ('<h3>%s</h3><p>%s</p><textarea class="hmsg" readonly rows="11" lang="en" dir="ltr" aria-label="%s">%s</textarea><button type="button" class="btn sec2" onclick="var t=this.previousElementSibling;t.select();try{navigator.clipboard.writeText(t.value)}catch(e){document.execCommand(\'copy\')}this.nextElementSibling.hidden=false">%s</button><p class="small" role="status" hidden>%s</p>' % (
        e(L3("הודעה מוכנה למלון, באנגלית", "A ready message to the hotel", "Un message prêt pour l'hôtel, en anglais")), e(L3("מעתיקים, משלימים תאריכים ושולחים למלון לפני ההזמנה. מבקשים תשובה בכתב.", "Copy it, fill in your dates and send it to the hotel before booking. Ask for a written reply.", "Copiez-le, complétez vos dates et envoyez-le à l'hôtel avant de réserver. Demandez une réponse écrite.")),
        e(L3("הודעה למלון", "Message to the hotel", "Message à l'hôtel")), e(MSG), e(L3("העתקת ההודעה", "Copy the message", "Copier le message")), e(L3("ההודעה הועתקה", "Copied", "Copié"))))
METHOD = L3("מרחקי ההליכה מחושבים לפי מיקום המלון ובית הכנסת, בתוספת 30% לרחובות. הם הערכה, ולא מסלול מדויק. פרטי המלון נלקחו מהאתר הרשמי שלו. \"דווח, לא אושר\" פירושו שהמידע מופיע במדריכי טיולים כשרים אבל המלון לא אישר לנו אותו. נהלים משתנים, ולכן מאשרים מול המלון לפני שמזמינים.",
            "Walking distances are calculated from the location of the hotel and the synagogue, plus 30% for streets. They are estimates, not an exact route. Hotel details come from its official website. \"Reported, not confirmed\" means the information appears in kosher travel guides but the hotel has not confirmed it to us. Policies change, so confirm with the hotel before booking.",
            "Les distances à pied sont calculées selon l'emplacement de l'hôtel et de la synagogue, plus 30 % pour les rues. Ce sont des estimations, pas un itinéraire exact. Les informations sur l'hôtel viennent de son site officiel. « Signalé, non confirmé » signifie que l'information figure dans des guides de voyage casher, mais que l'hôtel ne nous l'a pas confirmée. Les règles changent : confirmez auprès de l'hôtel avant de réserver.")
def near_food(h, n=6):
    r = []
    for f in by_dest("food", h["dest"]):
        if f.get("lat") and f["level"] != "verify":
            m = dist_m(h["lat"], h["lon"], f["lat"], f["lon"]) * 1.3
            if m <= 1600: r.append((m, f))
    return sorted(r, key=lambda x: x[0])[:n], len(r)
def price_btn(h, cls="btn pri"):
    for a in (("מחירים וזמינות", "Prices and availability", "Prix et disponibilité"), ("מחירים", "Prices", "Prix")): L3("%s: %s" % (a[0], h["name"]), "%s: %s" % (a[1], h["name"]), "%s : %s" % (a[2], h["name"]))
    return '<a class="%s" href="%s" %s aria-label="%s: %s">%s</a>' % (cls, booking_hotel(h["booking_slug"]), SP, e(L3("מחירים וזמינות", "Prices and availability", "Prix et disponibilité")), e(h["name"]), e(L3("מחירים וזמינות", "Prices and availability", "Prix et disponibilité")))

def hotel_page(h):
    x = HP[h["booking_slug"]]; d = dname(h["dest"]); N = h["name"]; X, XE = d["name"], d["en"]; path = "hotels/%s/" % x["slug"]
    key, hlp = SHB.get(h["booking_slug"], (None, None)); m, cn = nearest(h); far = m > 2500; W = W3(h); C = HFACT[h["booking_slug"]]["c"]
    ch = min([c for c in P["chabad"] if c["dest"] == h["dest"]], key=lambda c: dist_m(h["lat"], h["lon"], c["lat"], c["lon"]))
    ttl = L3("%s: שבת, כשרות ומרחק הליכה %d" % (N, YEAR), ("%s: Shabbat, kosher food, walk to shul" if len(N) < 28 else "%s: Shabbat and kosher food") % N, "%s : Chabbat, casher, distance" % N); L3(ttl + " | KohSher", AUTO[ttl][0] + " | KohSher", AUTO[ttl][1] + " | KohSher")
    desc = L3("%s ב%s לשומרי שבת: %s, מה ידוע על מפתח ודלתות, אוכל כשר קרוב ומה לשאול לפני שמזמינים." % (N, X, W), "%s, %s, for Shabbat-observant guests: %s, what is known about keys and doors, and kosher food nearby." % (N, XE, AUTO[W][0][:1].lower() + AUTO[W][0][1:]), "%s, %s, pour Chabbat : %s, ce que l'on sait des clés et des portes, et le casher à proximité." % (N, XE, AUTO[W][1][:1].lower() + AUTO[W][1][1:]))
    h1 = L3("%s לשומרי שבת וכשרות" % N, "%s for Shabbat and kosher keepers" % N, "%s pour Chabbat et la cacherout" % N)
    REG("<0>/</0><2>%s</2>" % N, "<0>/</0><2>%s</2>" % N, "<0>/</0><2>%s</2>" % N)
    rows = [(L3("מרחק הליכה", "Walking distance", "Distance à pied"), e(W)), (L3("מפתח רגיל לשבת", "Regular key for Shabbat", "Clé ordinaire pour Chabbat"), st_cell(key)), (L3("עזרת הצוות בדלתות בשבת", "Staff help with doors on Shabbat", "Aide du personnel pour les portes"), st_cell(hlp))]
    if x["ci"]: rows.append((L3("צ'ק-אין וצ'ק-אאוט", "Check-in and check-out", "Arrivée et départ"), e(L3("כניסה מ-%s, יציאה עד %s" % (x["ci"], x["co"]), "In from %s, out by %s" % (x["ci"], x["co"]), "Arrivée dès %s, départ avant %s" % (x["ci"], x["co"])))))
    if x["rooms"]: rows.append((L3("חדרים", "Rooms", "Chambres"), str(x["rooms"]) if x["rooms"] != 600 else e(L3("כ-600", "About 600", "Environ 600"))))
    rows.append((L3("מה יש במלון", "At the hotel", "À l'hôtel"), "".join('<div class="hamn">%s</div>' % e(L3(*AMN[a])) for a in x["am"])))
    rows.append((L3("דרגה", "Category", "Catégorie"), e(h["tier"]))); rows.append((L3("כתובת", "Address", "Adresse"), '<bdi dir="ltr">%s</bdi>' % e(x["addr"])))
    facts = '<dl class="hfacts">' + "".join("<div><dt>%s</dt><dd>%s</dd></div>" % (e(a), b) for a, b in rows) + "</dl>"
    # שבת בפועל
    sh = [L3("המלון רחוק מדי להליכה לבית הכנסת. מי שרוצה לעשות שבת עם הקהילה יבחר מלון אחר ביעד.", "The hotel is too far to walk to the synagogue. To spend Shabbat with the community, choose another hotel here.", "L'hôtel est trop loin pour aller à pied à la synagogue. Pour passer Chabbat avec la communauté, choisissez un autre hôtel sur place.") if far else
          L3("בית הכנסת נמצא באותו בניין או כמה צעדים משם, בלי צורך ברכב.", "The synagogue is in the same building or a few steps away, with no need for a car.", "La synagogue est dans le même bâtiment ou à quelques pas, sans voiture.") if m < 120 else
          L3("בשבת אפשר ללכת ברגל לבית הכנסת, כ-%d דקות לכל כיוון." % wmin(m), "On Shabbat you can walk to the synagogue, about %d minutes each way." % wmin(m), "Le Chabbat, on peut aller à pied à la synagogue, environ %d minutes par trajet." % wmin(m))]
    if key == "official": sh.append(L3("אתר המלון כותב שאורחים שומרי שבת יכולים לקבל מפתח מתכת בנוסף לכרטיס.", "The hotel's website says Shabbat-observant guests can get a metal key in addition to the key card.", "Le site de l'hôtel indique que les clients qui observent le Chabbat peuvent recevoir une clé en métal en plus de la carte."))
    elif key: sh.append(L3("במדריכי טיולים כשרים מופיע שיש כאן מפתח רגיל. מאשרים את זה מול המלון לפני שמזמינים.", "Kosher travel guides report a regular key here. Confirm it with the hotel before booking.", "Des guides de voyage casher signalent une clé ordinaire. Confirmez-le auprès de l'hôtel avant de réserver."))
    else: sh.append(L3("לא מצאנו מידע רשמי על מפתח רגיל. ברוב המלונות הדלת נפתחת בכרטיס מגנטי, ולכן שואלים מראש.", "We found no official information about a regular key. In most hotels the door opens with a key card, so ask in advance.", "Nous n'avons trouvé aucune information officielle sur une clé ordinaire. Dans la plupart des hôtels, la porte s'ouvre avec une carte : demandez à l'avance."))
    if hlp: sh.append(L3("לפי מדריכי טיולים כשרים, הצוות כאן מכיר אורחים שומרי שבת ועוזר בפתיחת דלתות. גם את זה כדאי לקבל בכתב.", "According to kosher travel guides, staff here know Shabbat-observant guests and help open doors. Get this in writing too.", "Selon des guides de voyage casher, le personnel connaît les clients qui observent le Chabbat et aide à ouvrir les portes. Demandez une confirmation écrite."))
    if x["ci"]: sh.append(L3("הצ'ק-אין מתחיל ב-%s, ובתאילנד מדליקים נרות בערך בין 17:30 ל-18:40. מי שנוחת ביום שישי בודק שיש לו מספיק זמן." % x["ci"], "Check-in starts at %s, and candle lighting in Thailand is roughly between 17:30 and 18:40. If you land on a Friday, make sure you have enough time." % x["ci"], "L'arrivée est possible dès %s, et l'allumage des bougies en Thaïlande a lieu entre 17h30 et 18h40 environ. Si vous atterrissez un vendredi, vérifiez que vous avez assez de temps." % x["ci"]))
    if x["co"] and key != "official": sh.append(L3("הצ'ק-אאוט ב-%s. מי שעוזב אחרי שבת מבקש מראש יציאה במוצאי שבת, או מזמין עד יום ראשון." % x["co"], "Check-out is at %s. If you leave after Shabbat, ask in advance for a Saturday-night departure, or book until Sunday." % x["co"], "Le départ est à %s. Si vous partez après Chabbat, demandez à l'avance un départ samedi soir, ou réservez jusqu'à dimanche." % x["co"]))
    fd, nf = near_food(h)
    food = ""
    if fd:
        food = '<div class="tblw" tabindex="0"><table class="htab"><thead><tr><th scope="col">%s</th><th scope="col">%s</th><th scope="col">%s</th></tr></thead><tbody>%s</tbody></table></div>' % (e(L3("מקום", "Place", "Adresse")), e(L3("הליכה", "Walk", "À pied")), e(L3("כשרות", "Kashrut", "Cacherout")),
            "".join('<tr><th scope="row"><div>%s</div><div class="hsm">%s</div></th><td>%s</td><td>%s</td></tr>' % (e(f["name"]), e(f["kind"]), e("%d דק'" % wmin(mm)), lvl_badge(f["level"])) for mm, f in fd))
    fline = (L3("במרחק הליכה מהמלון יש %d מקומות אוכל כשרים ברשימה שלנו. אלה הקרובים ביותר:" % nf, "Within walking distance of the hotel there are %d kosher food places on our list. These are the closest:" % nf, "À distance de marche de l'hôtel, notre liste compte %d adresses casher. Voici les plus proches :" % nf) if nf > 1 else
             L3("במרחק הליכה מהמלון יש מקום אוכל כשר אחד ברשימה שלנו:", "Within walking distance of the hotel there is one kosher food place on our list:", "À distance de marche de l'hôtel, notre liste compte une adresse casher :") if nf else
             L3("ברשימה שלנו אין מקום אוכל כשר מאומת במרחק הליכה מהמלון.", "Our list has no verified kosher food place within walking distance of the hotel.", "Notre liste ne compte aucune adresse casher vérifiée à distance de marche de l'hôtel."))
    al = sorted([y for y in P["hotels"] if y["dest"] == h["dest"] and y is not h and hurl(y) and nearest(y)[0] < 2500], key=lambda y: nearest(y)[0])[:4]
    alt = ('<section class="sec"><h2>%s</h2><ul class="halt">%s</ul></section>' % (e(L3("מלונות נוספים ב%s במרחק הליכה" % X, "More walkable hotels in %s" % XE, "Autres hôtels accessibles à pied à %s" % XE)), "".join('<li><div><a href="%s/%s">%s</a></div><div class="hsm">%s</div></li>' % (BASE, hurl(y), e(y["name"]), e(W3(y))) for y in al))) if al else ""
    kans = {"official": _yes, "reported": L3("במדריכי טיולים כשרים מופיע שיש מפתח רגיל, אבל המלון לא אישר לנו את זה. מאשרים מולו לפני שמזמינים.", "Kosher travel guides report a regular key, but the hotel has not confirmed it to us. Confirm before booking.", "Des guides de voyage casher signalent une clé ordinaire, mais l'hôtel ne nous l'a pas confirmé. Confirmez avant de réserver.")}.get(key, L3("לא מצאנו מידע רשמי על מפתח רגיל. שואלים את המלון לפני שמזמינים.", "We found no official information about a regular key. Ask the hotel before booking.", "Nous n'avons trouvé aucune information officielle sur une clé ordinaire. Demandez à l'hôtel avant de réserver."))
    qs = [(L3("כמה רחוק %s מבית הכנסת?" % N, "How far is %s from the synagogue?" % N, "À quelle distance de la synagogue se trouve %s ?" % N), L3(AUTO and W + ". זו הערכה לפי מפה.", AUTO[W][0] + ". This is a map-based estimate.", AUTO[W][1] + ". C'est une estimation d'après la carte.")),
          (L3("יש מפתח רגיל לשבת ב-%s?" % N, "Does %s have a regular key for Shabbat?" % N, "%s propose-t-il une clé ordinaire pour Chabbat ?" % N), kans if key != "official" else sh[1]),
          (L3("%s מתאים למשפחות?" % N, "Is %s good for families?" % N, "%s convient-il aux familles ?" % N), L3(*x["fam"]))]
    body = f"""<div class="wrap">
<nav class="crumbs" aria-label="פירורי לחם"><a href="{BASE}/">בית</a><span>/</span><a href="{BASE}/hotels/">{e(L3("מלונות לשומרי שבת", "Shabbat-friendly hotels", "Hôtels pour Chabbat"))}</a><span>/</span><b>{e(N)}</b></nav>
<div class="prose" style="max-width:none"><div class="eyebrow" style="margin-top:10px">{e(X)}</div><h1 style="font-size:36px">{e(h1)}</h1></div>
<div class="hpg"><div class="hpg-m">{qa(e(W + "."))}<p>{e(L3(C["he"], C["en"], C["fr"]))}</p>
<div class="hcta">{price_btn(h)}<div class="hsm">{e(L3("קישור שותפים · Booking · בלי תוספת למחיר", "Affiliate link · Booking · no extra cost", "Lien affilié · Booking · sans surcoût"))}</div></div></div>
<div class="hpg-f">{facts}</div></div>
<div class="prose">
<section class="sec"><h2>{e(L3("שבת במלון: מה חשוב לדעת", "Shabbat at the hotel: what to know", "Chabbat à l'hôtel : l'essentiel"))}</h2><ul>{"".join("<li>%s</li>" % e(s) for s in sh)}<li>{e(L3(*x["note"]))}</li></ul>{msg_box()}</section>
<section class="sec">{shabbat_card(d)}</section>
<section class="sec"><h2>{e(L3("אוכל כשר ליד המלון", "Kosher food near the hotel", "Manger casher près de l'hôtel"))}</h2><p>{e(fline)}</p>{food}<div class="hbtns"><a class="btn sec2" href="{BASE}/d/{d['slug']}/#food">{e(L3("לכל האוכל הכשר ב%s" % X, "All kosher food in %s" % XE, "Toute la nourriture casher à %s" % XE))}</a> <a class="btn sec2" href="{BASE}/chabad/{ch['slug']}/">{e(ch['name'])}</a></div></section>
<section class="sec"><h2>{e(L3("משפחות וחדרים", "Families and rooms", "Familles et chambres"))}</h2><p>{e(L3(*x["fam"]))}</p></section>
{alt}
<section class="sec"><h2>{e(L3("איך בדקנו", "How we checked", "Notre méthode"))}</h2><p>{e(METHOD)}</p><p class="small muted">{e(L3("נבדק לאחרונה", "Last checked", "Dernière vérification"))}: 26.12.2026</p>{support()}</section>
</div></div>"""
    ld = [{"@context": "https://schema.org", "@type": "Hotel", "name": N, "address": {"@type": "PostalAddress", "streetAddress": x["addr"], "addressLocality": XE, "addressCountry": "TH"}, "geo": {"@type": "GeoCoordinates", "latitude": h["lat"], "longitude": h["lon"]},
           **({"checkinTime": x["ci"], "checkoutTime": x["co"]} if x["ci"] else {}), **({"numberOfRooms": x["rooms"]} if x["rooms"] and x["rooms"] != 600 else {}), "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": AMN[a][1], "value": True} for a in x["am"]]},
          faq_ld(qs), breadcrumb([("בית", ""), (L3("מלונות לשומרי שבת", "Shabbat-friendly hotels", "Hôtels pour Chabbat"), "hotels/"), (N, path)])]
    write("hotels/" + x["slug"], page(path, ttl, desc, body, active="", jsonld=ld, og_img=d["img"]["u"]))

def hotels_link(d=None):
    if d and not any(h["dest"] == d["slug"] for h in P["hotels"]): return ""
    return '<p><a class="btn sec2" href="%s/hotels/%s">%s</a></p>' % (BASE, "#" + d["slug"] if d else "", e(L3("השוואת מלונות לשומרי שבת", "Compare Shabbat-friendly hotels", "Comparer les hôtels pour Chabbat")))

def hotels_hub():
    REG("<0>/</0><2>מלונות לשומרי שבת</2>", "<0>/</0><2>Shabbat-friendly hotels</2>", "<0>/</0><2>Hôtels pour Chabbat</2>")
    for h in P["hotels"]:
        if h.get("lat"): price_btn(h)
    hs = [h for h in P["hotels"] if h.get("lat") and not HFACT.get(h["booking_slug"], {}).get("closed")]; walk = [h for h in hs if nearest(h)[0] < 2500]
    n, nw = len(hs), len([h for h in hs if nearest(h)[0] <= 800]); keys = [h for h in hs if SHB.get(h["booking_slug"], (None,))[0]]
    ttl = L3("מלונות לשומרי שבת בתאילנד %d: מרחק הליכה ומפתח" % YEAR, "Shabbat-friendly hotels in Thailand %d: walk and keys" % YEAR, "Hôtels pour Chabbat en Thaïlande %d : distance, clés" % YEAR); L3(ttl + " | KohSher", AUTO[ttl][0] + " | KohSher", AUTO[ttl][1] + " | KohSher")
    desc = L3("השוואה של %d מלונות בתאילנד לשומרי שבת: דקות הליכה מבית חב״ד או מבית הכנסת, מפתח רגיל, עזרה בדלתות ואוכל כשר קרוב." % n, "Comparison of %d hotels in Thailand for Shabbat-observant guests: minutes' walk to Chabad or a synagogue, regular keys, help with doors." % n, "Comparatif de %d hôtels en Thaïlande pour Chabbat : minutes à pied du Beth Habad ou d'une synagogue, clé ordinaire, aide pour les portes." % n)
    T = ""
    for d in DESTS:
        l = sorted([h for h in hs if h["dest"] == d["slug"]], key=lambda h: nearest(h)[0]); X, XE = d["name"], d["en"]; ch = by_dest("chabad", d["slug"])
        T += '<section class="sec" id="%s"><h2>%s</h2>' % (d["slug"], e(L3("מלונות לשומרי שבת ב%s" % X, "Shabbat-friendly hotels in %s" % XE, "Hôtels pour Chabbat à %s" % XE)))
        if not l:
            T += '<p>%s</p><p><a class="btn sec2" href="%s" %s>%s</a></p></section>' % (e(L3("עוד לא בדקנו מלונות מסוימים ביעד הזה. החיפוש למטה מציג את כל המלונות עד קילומטר מבית הכנסת.", "We have not checked specific hotels here yet. The search below shows every hotel within a kilometer of the synagogue.", "Nous n'avons pas encore vérifié d'hôtels précis ici. La recherche ci-dessous affiche tous les hôtels à moins d'un kilomètre de la synagogue.")), booking_near(ch[0]["lat"], ch[0]["lon"]), SP,
                e(L3("מלונות ליד %s" % ch[0]["name"], "Hotels near %s" % TRL(ch[0]["name"], "en"), "Hôtels près de : %s" % TRL(ch[0]["name"], "fr")))); continue
        T += '<div class="tblw" tabindex="0"><table class="htab"><thead><tr>%s</tr></thead><tbody>' % "".join('<th scope="col">%s</th>' % e(L3(*z)) for z in [("מלון", "Hotel", "Hôtel"), ("הליכה לבית הכנסת", "Walk to synagogue", "À pied de la synagogue"), ("מפתח רגיל", "Regular key", "Clé ordinaire"), ("עזרה בדלתות", "Help with doors", "Aide pour les portes"), ("מחירים", "Prices", "Prix")])
        for h in l:
            k, hl = SHB.get(h["booking_slug"], (None, None)); u = hurl(h)
            T += '<tr><th scope="row"><div>%s</div><div class="hsm">%s</div></th><td>%s</td><td data-label="%s">%s</td><td data-label="%s">%s</td><td><a class="btn pri" href="%s" %s aria-label="%s: %s">%s</a></td></tr>' % (
                '<a href="%s/%s">%s</a>' % (BASE, u, e(h["name"])) if u else '<span class="ht-n">%s</span>' % e(h["name"]), e(h["tier"]), e(W3(h)), e(L3("מפתח רגיל", "Regular key", "Clé ordinaire")), st_cell(k), e(L3("עזרה בדלתות", "Help with doors", "Aide pour les portes")), st_cell(hl), booking_hotel(h["booking_slug"]), SP, e(L3("מחירים", "Prices", "Prix")), e(h["name"]), e(L3("מחירים", "Prices", "Prix")))
        T += "</tbody></table></div></section>"
    kn = ", ".join(h["name"] for h in keys)
    qs = [(L3("באילו מלונות בתאילנד יש מפתח רגיל לשבת?", "Which hotels in Thailand have a regular key for Shabbat?", "Quels hôtels en Thaïlande proposent une clé ordinaire pour Chabbat ?"),
           L3("ב-Shilat Avenue Pattaya אתר המלון מציין מפתח מתכת לשומרי שבת. ב-BedTime Samui וב-Banana Fan Sea Resort בקוסמוי מדווח על מפתח רגיל במדריכי טיולים כשרים, וצריך לאשר מול המלון.", "Shilat Avenue Pattaya states on its website that it offers a metal key for Shabbat-observant guests. BedTime Samui and Banana Fan Sea Resort on Koh Samui are reported to have regular keys in kosher travel guides, and this should be confirmed with the hotel.", "Shilat Avenue Pattaya indique sur son site une clé en métal pour les clients qui observent le Chabbat. À Koh Samui, des guides de voyage casher signalent une clé ordinaire à BedTime Samui et Banana Fan Sea Resort, à confirmer auprès de l'hôtel.")),
          (L3("באיזה מלון בתאילנד יש בית כנסת בתוך המלון?", "Which hotels in Thailand have a synagogue inside?", "Quels hôtels en Thaïlande abritent une synagogue ?"),
           L3("ב-Hilton Garden Inn Bangkok Silom פועל בית הכנסת הספרדי אבן חן, וב-Shilat Avenue Pattaya פועל בית הכנסת משה ויוסף.", "The Sephardi synagogue Even Chen is inside Hilton Garden Inn Bangkok Silom, and the Moshe ve-Yosef synagogue is inside Shilat Avenue Pattaya.", "La synagogue séfarade Even Hen se trouve au Hilton Garden Inn Bangkok Silom, et la synagogue Moché et Yossef au Shilat Avenue Pattaya.")),
          (L3("איפה הכי נוח לעשות שבת בתאילנד?", "Where is Shabbat easiest in Thailand?", "Où passer Chabbat le plus facilement en Thaïlande ?"),
           L3("בקוסמוי יש הכי הרבה מקומות אוכל כשרים ברשימה שלנו, ורובם באזור בית חב״ד בצ'אוונג. בפוקט הכול סביב בית חב״ד בפטונג, ובבנגקוק סביב בית חב״ד בקאו סאן.", "Koh Samui has the most kosher food places on our list, most of them around Chabad in Chaweng. In Phuket everything is around Chabad in Patong, and in Bangkok around Chabad in Khao San.", "Koh Samui compte le plus d'adresses casher de notre liste, la plupart autour du Beth Habad à Chaweng. À Phuket, tout se trouve autour du Beth Habad à Patong, et à Bangkok autour du Beth Habad à Khao San.")),
          (L3("מה לבקש מהמלון לפני שבת?", "What should I ask the hotel before Shabbat?", "Que demander à l'hôtel avant Chabbat ?"),
           L3("מפתח רגיל או איש צוות שיפתח את הדלת, חדר בקומה נמוכה עם מדרגות, חשמל ומזגן שלא נכבים בלי כרטיס, מידע על דלתות אוטומטיות וחיישנים, ויציאה במוצאי שבת.", "A regular key or a staff member to open the door, a low-floor room with stairs, power and air conditioning that stay on without the card, information about automatic doors and sensors, and a Saturday-night check-out.", "Une clé ordinaire ou un membre du personnel pour ouvrir la porte, une chambre à un étage bas avec escalier, l'électricité et la climatisation qui restent allumées sans la carte, des informations sur les portes automatiques et les capteurs, et un départ le samedi soir."))]
    body = f"""<div class="wrap"><nav class="crumbs" aria-label="פירורי לחם"><a href="{BASE}/">בית</a><span>/</span><b>{e(L3("מלונות לשומרי שבת", "Shabbat-friendly hotels", "Hôtels pour Chabbat"))}</b></nav>
<div class="prose" style="max-width:none"><h1 style="font-size:38px">{e(L3("מלונות לשומרי שבת בתאילנד", "Shabbat-friendly hotels in Thailand", "Hôtels pour Chabbat en Thaïlande"))}</h1>
{qa(e(L3("%d מלונות, מתוכם %d עד 10 דקות הליכה מבית חב״ד או מבית כנסת. ליד כל מלון כתוב מה ידוע על מפתח רגיל ועל עזרה בדלתות, ומה עוד צריך לאשר מול המלון." % (n, nw), "%d hotels, %d of them within a 10-minute walk of a Chabad House or a synagogue. For each one we note what is known about regular keys and help with doors, and what you still need to confirm with the hotel." % (n, nw), "%d hôtels, dont %d à moins de 10 minutes à pied d'un Beth Habad ou d'une synagogue. Pour chacun, nous indiquons ce que l'on sait sur la clé ordinaire et l'aide pour les portes, et ce qu'il reste à confirmer auprès de l'hôtel." % (n, nw))))}
<div class="chips">{"".join('<a class="chip" href="#%s">%s</a>' % (d["slug"], e(d["name"])) for d in DESTS)}</div></div>
<div class="hhub">{T}</div>
<div class="prose"><section class="sec"><h2>{e(L3("מה לסגור עם המלון לפני שבת", "What to settle with the hotel before Shabbat", "Ce qu'il faut régler avec l'hôtel avant Chabbat"))}</h2>{msg_box()}</section>
<section class="sec"><h2>{e(L3("שאלות נפוצות", "FAQ", "Questions fréquentes"))}</h2>{faq_html(qs)}</section>
<section class="sec"><h2>{e(L3("איך בדקנו", "How we checked", "Notre méthode"))}</h2><p>{e(METHOD)}</p><p>{e(L3("שאלות הלכתיות, כמו שימוש במעלית או בכרטיס, שואלים רב.", "For halachic questions, such as using an elevator or a key card, ask a rabbi.", "Pour les questions de halakha, comme l'usage d'un ascenseur ou d'une carte, demandez à un rabbin."))}</p><p class="small muted">{e(L3("נבדק לאחרונה", "Last checked", "Dernière vérification"))}: 26.12.2026</p>{support()}</section></div></div>"""
    ld = [{"@context": "https://schema.org", "@type": "ItemList", "name": ttl, "numberOfItems": n, "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": h["name"], **({"url": URL + "/" + hurl(h)} if hurl(h) else {})} for i, h in enumerate(sorted(hs, key=lambda h: nearest(h)[0]))]}, faq_ld(qs)]
    write("hotels", page("hotels/", ttl, desc, body, active="", jsonld=ld))
    for h in hs:
        if hurl(h): hotel_page(h)
# תרגומי שורות המידע של המלונות (data/places.json)
L3('למבוגרים בלבד, על החוף. לפי דיווחים הצוות עוזר בשבת בפתיחת דלתות, כדאי לאשר מול המלון.', 'Adults only, on the beach. Staff reportedly help open doors on Shabbat, worth confirming with the hotel.', "Réservé aux adultes, sur la plage. Le personnel aiderait à ouvrir les portes le Chabbat, à confirmer auprès de l'hôtel.")
L3('חוף פרטי, מתאים למשפחות עד 6 בחדר. לפי דיווחים יש מפתח רגיל, כדאי לאשר מול המלון.', 'Private beach, suits families, up to 6 in a room. Reportedly has a regular key, worth confirming with the hotel.', "Plage privée, convient aux familles, jusqu'à 6 par chambre. Une clé ordinaire est signalée, à confirmer auprès de l'hôtel.")
L3('מגיל 12 ומעלה. לפי דיווחים יש מפתח רגיל וצוות שמכיר שבת, כדאי לאשר מול המלון.', 'Ages 12 and up. Reportedly has a regular key and staff who know Shabbat, worth confirming with the hotel.', "À partir de 12 ans. Clé ordinaire et personnel habitué au Chabbat signalés, à confirmer auprès de l'hôtel.")
L3('ספא ובריכה. לפי דיווחים הצוות עוזר בשבת בדלתות ובניטרול חיישנים, כדאי לאשר מול המלון.', 'Spa and pool. Staff reportedly help on Shabbat with doors and disabling sensors, worth confirming with the hotel.', "Spa et piscine. Le personnel aiderait le Chabbat pour les portes et les capteurs, à confirmer auprès de l'hôtel.")
L3('על החוף, 2 בריכות. לפי דיווחים הצוות עוזר בשבת, כדאי לאשר מול המלון.', 'On the beach, 2 pools. Staff reportedly help on Shabbat, worth confirming with the hotel.', "Sur la plage, 2 piscines. Le personnel aiderait le Chabbat, à confirmer auprès de l'hôtel.")
L3('בריכת אינסוף על הגג. לפי דיווחים הצוות עוזר לשומרי שבת, כדאי לאשר מול המלון.', 'Rooftop infinity pool. Staff reportedly help Shabbat-observant guests, worth confirming with the hotel.', "Piscine à débordement sur le toit. Le personnel aiderait les clients qui observent le Chabbat, à confirmer auprès de l'hôtel.")
L3('פשוט ונקי, עם בריכה. לפי דיווחים הצוות עוזר בשבת, כדאי לאשר מול המלון.', 'Simple and clean, with a pool. Staff reportedly help on Shabbat, worth confirming with the hotel.', "Simple et propre, avec piscine. Le personnel aiderait le Chabbat, à confirmer auprès de l'hôtel.")
L3("ספא ובריכה.", "Spa and pool.", "Spa et piscine.")
