# Generates en/fr variants of the restaurants post: tables are translated from the Hebrew source via data/en.json, data/fr.json
import re, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FN = "2026-12-14-kosher-restaurants-thailand.md"
src = open(os.path.join(ROOT, "content/blog", FN), encoding="utf-8").read()
TR = {L: json.load(open(os.path.join(ROOT, "data/%s.json" % L), encoding="utf-8")) for L in ("en", "fr")}
LV = {"en": {"מהדרין - חב״ד": "Mehadrin - Chabad", "איגוד הרבנים": "Igud HaRabanim", "לבדיקה": "To verify"},
      "fr": {"מהדרין - חב״ד": "Mehadrin - Habad", "איגוד הרבנים": "Igoud HaRabanim", "לבדיקה": "À vérifier"}}
DAYS = {"en": ("Sun-Thu", "Fri"), "fr": ("Dim-jeu", "Ven")}
NOTE = {"en": {"המסעדה של בית חב״ד, משלוחים": "the Chabad House restaurant, delivery", "מתחם בית חב״ד, Chaweng": "Chabad House compound, Chaweng", "משלוחים": "delivery", "נוף למפרץ": "bay view",
               "200 Bo Put (כניסת Al's Resort)": "200 Bo Put (Al's Resort entrance)", "39/15 Bo Put (סמטה מאחורי חב״ד)": "39/15 Bo Put (alley behind Chabad)", "משלוחים ואוכל לשבת": "delivery and Shabbat food",
               "Mille Malle, קומה 3, Sukhumvit Soi 20": "Mille Malle, 3rd floor, Sukhumvit Soi 20", "מוצרים מישראל, טייק אוויי לשבת": "products from Israel, Shabbat takeaway", "בשבת המסעדה סגורה, סעודות בהרשמה": "closed on Shabbat, meals by registration",
               "מזומן בלבד": "cash only", "מלון Centara Life Avenue": "Centara Life Avenue hotel", "לפי מקור אחד כיום רק ארוחת בוקר": "according to one source currently breakfast only"},
        "fr": {"המסעדה של בית חב״ד, משלוחים": "le restaurant du Beth Habad, livraison", "מתחם בית חב״ד, Chaweng": "complexe du Beth Habad, Chaweng", "משלוחים": "livraison", "נוף למפרץ": "vue sur la baie",
               "200 Bo Put (כניסת Al's Resort)": "200 Bo Put (entrée d'Al's Resort)", "39/15 Bo Put (סמטה מאחורי חב״ד)": "39/15 Bo Put (ruelle derrière le Beth Habad)", "משלוחים ואוכל לשבת": "livraison et repas de Chabbat",
               "Mille Malle, קומה 3, Sukhumvit Soi 20": "Mille Malle, 3e étage, Sukhumvit Soi 20", "מוצרים מישראל, טייק אוויי לשבת": "produits d'Israël, plats à emporter pour Chabbat", "בשבת המסעדה סגורה, סעודות בהרשמה": "fermé le Chabbat, repas sur inscription",
               "מזומן בלבד": "espèces uniquement", "מלון Centara Life Avenue": "hôtel Centara Life Avenue", "לפי מקור אחד כיום רק ארוחת בוקר": "selon une source, uniquement petit-déjeuner actuellement"}}
KO = {"en": {"מבחר רחב: בשרי, חלבי, סושי, פיצה, חומוס, מאפייה": "Wide choice: meat, dairy, sushi, pizza, hummus, bakery", "גריל, ים-תיכוני, אסייתי, חלבי": "Grill, Mediterranean, Asian, dairy", "בית חב״ד בקאו סאן, ו-J Cafe וה-J Deli בסוקהומוויט": "Chabad House at Khao San, plus J Cafe and J Deli on Sukhumvit", "בית הלל באו-נאנג ועוד מקום אחד לבדיקה": "Beit Hillel in Ao Nang and one more place to verify", "בית חב״ד (בפאטאיה: מקום במלון)": "Chabad House (in Pattaya: a place in a hotel)"},
      "fr": {"מבחר רחב: בשרי, חלבי, סושי, פיצה, חומוס, מאפייה": "Large choix : viande, lacté, sushi, pizza, houmous, boulangerie", "גריל, ים-תיכוני, אסייתי, חלבי": "Grill, méditerranéen, asiatique, lacté", "בית חב״ד בקאו סאן, ו-J Cafe וה-J Deli בסוקהומוויט": "Beth Habad à Khao San, plus J Cafe et J Deli à Sukhumvit", "בית הלל באו-נאנג ועוד מקום אחד לבדיקה": "Beit Hillel à Ao Nang et un autre lieu à vérifier", "בית חב״ד (בפאטאיה: מקום במלון)": "Beth Habad (à Pattaya : un lieu dans un hôtel)"}}
DEST = {"קוסמוי": ("Koh Samui", "Koh Samui"), "פוקט": ("Phuket", "Phuket"), "בנגקוק": ("Bangkok", "Bangkok"), "צ'יאנג מאי": ("Chiang Mai", "Chiang Mai"), "פאי": ("Pai", "Pai"), "קופנגן": ("Koh Phangan", "Koh Phangan"), "קראבי": ("Krabi", "Krabi"), "פטאיה": ("Pattaya", "Pattaya")}
missing = set()
for _L in TR: TR[_L]["בייקרי 26"] = "Bakery 26" if _L == "en" else "Bakery 26"
def tr(L, s):
    if s in TR[L]: return TR[L][s]
    if re.match(r"^[\x00-\x7f]*$", s) or not re.search(r"[֐-׿]", s): return s
    missing.add(s); return s
def cell_details(L, c):
    out = []
    for p in c.split(" · "):
        if p.startswith("ניווט:"): out.append(("Directions:" if L == "en" else "Itinéraire :") + p[len("ניווט:"):])
        elif p.startswith("א-ה "): out.append(DAYS[L][0] + p[3:])
        elif p.startswith("ו ") and re.match(r"^ו \d", p): out.append(DAYS[L][1] + p[1:])
        elif re.search(r"[֐-׿]", p):
            out.append(NOTE[L].get(p) or tr(L, p))
        else: out.append(p)
    return " · ".join(out)
def conv_table_row(L, line):
    c = [x.strip() for x in line.strip().strip("|").split(" | ")]
    m = re.match(r"\[(.*?)\](\(.*\))", c[0])
    name = tr(L, m.group(1) if m else c[0])
    nm = "[%s]%s" % (name, m.group(2)) if m else name
    return "| %s | %s | %s | %s |" % (nm, tr(L, c[1]), LV[L][c[2]], cell_details(L, c[3]))
# --- extract per-destination table blocks
blocks = {}
sec = src.split("## הרשימה המלאה לפי יעד")[1].split("## ומה עם כל השאר?")[0]
parts = re.split(r"^### ", sec, flags=re.M)[1:]
for part in parts:
    nm, rest = part.split("\n", 1)
    blocks[nm.strip()] = (rest.strip().splitlines(), )
def full_list(L):
    hdr = {"en": "| Place | Type | Supervision | Details |\n|---|---|---|---|", "fr": "| Lieu | Type | Surveillance | Détails |\n|---|---|---|---|"}[L]
    out = []
    for nm, (lines,) in blocks.items():
        rows = [l for l in lines if l.startswith("| ") and "---" not in l and not l.startswith("| מקום")]
        extra = [l for l in lines if l and not l.startswith("|")]
        out.append("### %s\n\n%s\n%s" % (DEST[nm][0 if L == "en" else 1], hdr, "\n".join(conv_table_row(L, r) for r in rows)))
        for x in extra:
            m = re.match(r"עוד על היעד: \[מדריך (.*?)\]\((.*?)\)", x)
            out[-1] += "\n\n" + (("More about the destination: [%s guide](%s)" % (DEST[nm][0], m.group(2))) if L == "en" else ("Plus sur la destination : [guide %s](%s)" % (DEST[nm][1], m.group(2))))
    return "\n\n".join(out)
def glance(L):
    rows = [l for l in src.split("## במבט אחד")[1].split("המספרים משתנים")[0].splitlines() if l.startswith("| ") and "---" not in l][1:]
    first = {"en": "| Destination | How many places | What you eat |\n|---|---|---|", "fr": "| Destination | Nombre de lieux | Ce qu'on mange |\n|---|---|---|"}[L]
    out = []
    for r in rows:
        c = [x.strip() for x in r.strip("|").split(" | ")]
        d = c[0]
        dd = {"קוסמוי": "Koh Samui", "פוקט (פטונג)": "Phuket (Patong)", "בנגקוק": "Bangkok", "קראבי": "Krabi", "צ'יאנג מאי, פאי, קופנגן, פאטאיה": "Chiang Mai, Pai, Koh Phangan, Pattaya"}[d]
        n = c[1].replace("1 בכל יעד", "1 each" if L == "en" else "1 chacun")
        out.append("| %s | %s | %s |" % (dd, n, KO[L][c[2]]))
    return first + "\n" + "\n".join(out)
FM = {"en": """---
title: Kosher restaurants in Thailand: where to eat in each destination
description: 38 restaurants and eateries with verified supervision in 8 destinations in Thailand, plus 3 to verify, by destination and by supervising body. Where there is a choice, where there is only a Chabad House, and what to check before you go.
image_alt: Khao San Road in Bangkok at night, with stalls and lights
summary: The site lists 38 eateries with verified supervision in Thailand, plus 3 to verify (41 in the database), in 8 destinations. Koh Samui has 23 places, Phuket 8, Bangkok 4, and one Chabad House each in Chiang Mai, Pai and Koh Phangan. Mehadrin is the Chabad kashrut committee, and Igud HaRabanim is lenient on non-Jewish milk.
---
""", "fr": """---
title: Restaurants casher en Thaïlande : où manger dans chaque destination
description: 38 restaurants et lieux de restauration sous surveillance vérifiée dans 8 destinations de Thaïlande, plus 3 à vérifier, par destination et par organisme de surveillance. Où il y a du choix, où il n'y a qu'un Beth Habad, et que vérifier avant d'y aller.
image_alt: La rue Khao San à Bangkok la nuit, avec étals et lumières
summary: Le site recense 38 lieux de restauration sous surveillance vérifiée en Thaïlande, plus 3 à vérifier (41 dans la base), dans 8 destinations. Koh Samui compte 23 lieux, Phuket 8, Bangkok 4, et un Beth Habad à Chiang Mai, Pai et Koh Phangan. Mehadrin désigne le comité de cacherout de Habad ; l'Igud HaRabanim est plus souple sur le lait non juif.
---
"""}
BODY = {"en": """Thailand is not Cyprus, and it is not Israel either. Here is the picture: there are destinations where you can eat at a different kosher place every evening, and destinations where the only kosher place is the Chabad House. Anyone planning a route around food saves a lot of frustration.

The site currently lists **41 eateries in 8 destinations**: 38 with verified supervision and 3 more marked "to verify", meaning their supervision has not been verified recently. Here is the overview, by destination.

## At a glance

@GLANCE@

The numbers change, and a restaurant that opens or closes is not always updated immediately. That is why the full, up-to-date list is on the site, and this overview should be read as a general map.

## Koh Samui: the widest choice

On the island there are 12 places supervised by the **Chabad Kashrut Committee** (mehadrin) and 11 more supervised by **Igud HaRabanim**. In Chaweng there is a Chabad House with a meat restaurant (Sitra), a dairy pizzeria and a bakery. In Bophut there is meat, dairy and Italian, and around the Shalom Center there are clusters of restaurants close to one another. In Fisherman's Village there is Barcha and a few other places.

The simplest way to get oriented is to choose first where you sleep, because everything is within walking distance. Full details are in the [Koh Samui guide](/d/koh-samui/), and for Shabbat on the island read [Your first Shabbat in Koh Samui](/blog/first-shabbat-koh-samui/).

## Phuket: Patong

Almost all the kosher places are on one street, Rat-U-Thit 200 Pee, in Patong. Here you will find The Kosher Place (meat, including delivery and Shabbat food), J Cafe, Setai Grill Bar, Za'atar and more. Only one place, Babi Skewers Phuket, is marked "to verify", meaning we could not confirm current supervision, so ask before you order. Read more in the [Phuket guide](/d/phuket/) and in [Shabbat in Patong](/blog/shabbat-phuket-patong/).

## Bangkok: few places, focused

In the capital there are two spots: the Chabad House in the Khao San area (a meat restaurant and a dairy cafe, including delivery) and the Mille Malle compound on Sukhumvit Soi 20, where J Cafe has a kosher shop and J Deli is the meat place. Anyone spending a few days in Bangkok can arrange their food around these two spots.

## North and small islands

- **Chiang Mai and Pai:** a Chabad House with a restaurant in each. In Pai it is the only kosher place.
- **Koh Phangan:** Chabad's Israeli House at Haad Rin, meat and a grocery.
- **Krabi (Ao Nang):** Beit Hillel, supervised by Igud HaRabanim, closed on Shabbat (meals by registration). One more place is marked to verify.
- **Pattaya:** one place in a hotel, and according to one source currently only breakfast. Check first.

## How to read the markings

On the site the green marking is **Mehadrin - Chabad**, and the blue is **Igud HaRabanim**, which is lenient on non-Jewish milk. The full detail on the difference is in the [kashrut levels guide](/blog/kashrut-levels-thailand/). A place marked "to verify" appears in the sources but its supervision has not been verified recently. Those who are strict call before going.

> **Tip:** before any Friday night meal, call or write on WhatsApp. Some kosher places are closed on Shabbat or work by registration only, and the phone numbers also appear on every restaurant card on the site.

## Full list by destination

Every place has navigation links to Waze and Google Maps, and clicking the name opens it on the map. The details were checked on 6 December 2026; still, call before you arrive, especially on Shabbat.

@LIST@

## And what about everything else?

{ILL:suitcase:An open suitcase with kosher products from Israel, and a traveler walking lightly down a Thai street}

In destinations with no restaurant there are still solutions: shops with kosher products, whole fruit in its peel (which needs no supervision) and food from Israel. There is an organized list in the [downloadable packing list](/packing-list/), and on restaurants without a certificate on the [places without a certificate page](/no-cert/).

## Frequently asked questions

### Where are there the most kosher restaurants in Thailand?

In Koh Samui, with 23 places: 12 supervised by the Chabad Kashrut Committee and 11 by Igud HaRabanim. Next comes Phuket (Patong) with 8 places.

### Is there kosher food in Bangkok?

Yes, 4 places: a meat restaurant and a dairy cafe at the Chabad House in the Khao San area, and J Cafe and J Deli at the Mille Malle compound on Sukhumvit Soi 20.

### What is the difference between Chabad mehadrin and Igud HaRabanim?

Chabad mehadrin is the Chabad Thailand Kashrut Committee, with chalav Yisrael and an on-site mashgiach. Igud HaRabanim is a private Israeli kashrut body that is lenient on non-Jewish milk. For a halachic question, ask a rabbi.

### Can you find kosher food in Chiang Mai, Pai and Koh Phangan?

In each of these destinations there is one Chabad House with a restaurant or grocery. If you arrive on Shabbat, call in advance.

## Sources

- [Chabad Thailand Kashrut Committee (Thai Kashrut Services)](https://www.thaikashrut.com) - list of supervised places
- The restaurant data on the site was checked on 6 December 2026 against public sources. A place marked "to verify" has not been verified recently.
""",
"fr": """La Thaïlande n'est ni Chypre, ni Israël. Voici le tableau : il y a des destinations où l'on peut manger chaque soir dans un lieu casher différent, et des destinations où le seul lieu casher est le Beth Habad. Qui planifie son itinéraire en fonction de la nourriture s'évite beaucoup de frustration.

Le site recense actuellement **41 lieux de restauration dans 8 destinations** : 38 sous surveillance vérifiée et 3 autres marqués « à vérifier », c'est-à-dire dont la surveillance n'a pas été vérifiée récemment. Voici l'aperçu, par destination.

## En un coup d'œil

@GLANCE@

Les chiffres évoluent, et un restaurant qui ouvre ou ferme n'est pas toujours mis à jour immédiatement. C'est pourquoi la liste complète et à jour se trouve sur le site, et cet aperçu se lit comme une carte générale.

## Koh Samui : le plus grand choix

Sur l'île, 12 lieux sont sous la surveillance du **comité de cacherout de Habad** (mehadrin) et 11 autres sous celle de l'**Igud HaRabanim**. À Chaweng, il y a un Beth Habad avec un restaurant de viande (Sitra), une pizzeria laitière et une boulangerie. À Bophut, il y a de la viande, du lacté et de l'italien, et autour du Shalom Center, des groupes de restaurants proches les uns des autres. À Fisherman's Village, il y a Barcha et quelques autres lieux.

Le plus simple pour s'orienter est de choisir d'abord où l'on dort, car tout est à distance de marche. Les détails complets sont dans le [guide de Koh Samui](/d/koh-samui/), et pour Chabbat sur l'île, lisez [Premier Chabbat à Koh Samui](/blog/first-shabbat-koh-samui/).

## Phuket : Patong

Presque tous les lieux casher sont dans une seule rue, Rat-U-Thit 200 Pee, à Patong. On y trouve The Kosher Place (viande, avec livraison et repas de Chabbat), J Cafe, Setai Grill Bar, Za'atar et d'autres. Un seul lieu, Babi Skewers Phuket, est marqué « à vérifier », c'est-à-dire que nous n'avons pas pu confirmer une surveillance actuelle ; demandez donc avant de commander. Plus de détails dans le [guide de Phuket](/d/phuket/) et dans [Chabbat à Patong](/blog/shabbat-phuket-patong/).

## Bangkok : peu de lieux, bien ciblés

Dans la capitale, il y a deux pôles : le Beth Habad dans le quartier de Khao San (un restaurant de viande et un café laitier, avec livraison) et le complexe Mille Malle à Sukhumvit Soi 20, où J Cafe tient une boutique casher et J Deli est le lieu de viande. Qui passe quelques jours à Bangkok peut organiser ses repas autour de ces deux pôles.

## Nord et petites îles

- **Chiang Mai et Pai :** un Beth Habad avec restaurant dans chacune. À Pai, c'est le seul lieu casher.
- **Koh Phangan :** la Maison israélienne de Habad à Haad Rin, viande et épicerie.
- **Krabi (Ao Nang) :** Beit Hillel, sous la surveillance de l'Igud HaRabanim, fermé le Chabbat (repas sur inscription). Un autre lieu est marqué à vérifier.
- **Pattaya :** un lieu dans un hôtel, et selon une source, actuellement uniquement le petit-déjeuner. Vérifiez avant.

## Comment lire les indications

Sur le site, l'indication verte est **Mehadrin - Habad**, et la bleue **Igoud HaRabanim**, plus souple sur le lait non juif. Le détail complet de la différence se trouve dans le [guide des niveaux de cacherout](/blog/kashrut-levels-thailand/). Un lieu marqué « à vérifier » apparaît dans les sources mais sa surveillance n'a pas été vérifiée récemment. Les plus rigoureux appellent avant d'y aller.

> **Conseil :** avant tout repas du vendredi soir, appelez ou écrivez sur WhatsApp. Certains lieux casher sont fermés le Chabbat ou fonctionnent uniquement sur inscription, et les numéros de téléphone figurent aussi sur chaque fiche de restaurant du site.

## Liste complète par destination

Chaque lieu comporte des liens de navigation vers Waze et Google Maps, et un clic sur le nom l'ouvre sur la carte. Les informations ont été vérifiées le 6 décembre 2026 ; appelez tout de même avant d'arriver, surtout le Chabbat.

@LIST@

## Et pour tout le reste ?

{ILL:suitcase:Une valise ouverte avec des produits casher d'Israël, et une voyageuse qui marche d'un pas léger dans une rue thaïlandaise}

Dans les destinations sans restaurant, il existe quand même des solutions : des boutiques de produits casher, des fruits entiers avec leur peau (qui ne nécessitent pas de surveillance) et de la nourriture venue d'Israël. Une liste organisée se trouve dans la [liste d'équipement à télécharger](/packing-list/), et sur les restaurants sans certificat, sur la [page des lieux sans certificat](/no-cert/).

## Questions fréquentes

### Où y a-t-il le plus de restaurants casher en Thaïlande ?

À Koh Samui, avec 23 lieux : 12 sous la surveillance du comité de cacherout de Habad et 11 sous celle de l'Igud HaRabanim. Suit Phuket (Patong) avec 8 lieux.

### Y a-t-il de la nourriture casher à Bangkok ?

Oui, 4 lieux : un restaurant de viande et un café laitier au Beth Habad du quartier de Khao San, ainsi que J Cafe et J Deli au complexe Mille Malle à Sukhumvit Soi 20.

### Quelle est la différence entre le mehadrin Habad et l'Igud HaRabanim ?

Le mehadrin Habad est le comité de cacherout de Habad Thaïlande, avec 'halav Israël et un machguiah'h sur place. L'Igud HaRabanim est un organisme de cacherout israélien privé, plus souple sur le lait non juif. Pour une question halachique, consultez un rabbin.

### Peut-on trouver de la nourriture casher à Chiang Mai, Pai et Koh Phangan ?

Dans chacune de ces destinations, il y a un Beth Habad avec un restaurant ou une épicerie. Si vous arrivez le Chabbat, appelez à l'avance.

## Sources

- [Comité de cacherout de Habad Thaïlande (Thai Kashrut Services)](https://www.thaikashrut.com) - liste des lieux surveillés
- Les données sur les restaurants du site ont été vérifiées le 6 décembre 2026 auprès de sources publiques. Un lieu marqué « à vérifier » n'a pas été vérifié récemment.
"""}
for L in ("en", "fr"):
    body = BODY[L].replace("@GLANCE@", glance(L)).replace("@LIST@", full_list(L))
    os.makedirs(os.path.join(ROOT, "content/blog", L), exist_ok=True)
    open(os.path.join(ROOT, "content/blog", L, FN), "w", encoding="utf-8").write(FM[L] + "\n" + body)
print("missing:", sorted(missing))
