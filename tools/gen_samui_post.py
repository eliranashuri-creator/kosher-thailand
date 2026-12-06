import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_restaurants_tr as g
ROOT = g.ROOT
FN = "2026-12-18-kosher-restaurants-koh-samui.md"
rows = [l for l in g.blocks["קוסמוי"][0] if l.startswith("| ") and "---" not in l and not l.startswith("| מקום")]
n = len(rows)
he_tbl = "| מקום | סוג | השגחה | פרטים |\n|---|---|---|---|\n" + "\n".join(rows)
HE = """---
title: מסעדות כשרות בקוסמוי: %d מקומות, לפי אזור ולפי השגחה
slug: kosher-restaurants-koh-samui
date: 2026-12-06
verified: 2026-12-06
description: כל המסעדות הכשרות בקוסמוי במקום אחד: צ'אוונג, בופוט, פישרמנס וילג', שעות פתיחה, טלפונים וניווט. איזה מקום בהשגחת חב״ד ואיזה בהשגחת איגוד הרבנים.
category: kashrut
dest: koh-samui
listtype: Restaurant
image: https://upload.wikimedia.org/wikipedia/commons/thumb/d/da/Chaweng_Beach%%2C_Koh_Samui_%%2827953535942%%29.jpg/1280px-Chaweng_Beach%%2C_Koh_Samui_%%2827953535942%%29.jpg
image_alt: שקיעה בחוף צ'אוונג, קוסמוי
image_by: Damian Moore
image_lic: CC BY-SA 2.0
image_src: https://commons.wikimedia.org/wiki/File:Chaweng_Beach,_Koh_Samui_(27953535942).jpg
summary: בקוסמוי %d מקומות כשרים: 12 בהשגחת ועד הכשרות של חב״ד (מהדרין) ו-10 בהשגחת איגוד הרבנים. רובם בצ'אוונג ובבופוט, במרחק הליכה מבית חב״ד, ואחד בפישרמנס וילג'. ביום שישי רובם נסגרים בין 14:30 ל-17:00.
status: published
---

קוסמוי היא היעד עם המבחר הכשר הגדול ביותר בתאילנד: אפשר לאכול במקום שונה בכל ערב במשך שבועיים. הנה כל המקומות, לפי הסדר שבו הם מופיעים במאגר, עם שעות, טלפון וניווט.

## בקצרה

- **%d מקומות** בקוסמוי: בשרי, חלבי, סושי, איטלקי, מאפייה ועוד.
- **12 בהשגחת חב״ד** (מהדרין, חלב ישראל) ו-**10 בהשגחת איגוד הרבנים**.
- רובם בצ'אוונג ובבופוט, במרחק הליכה אחד מהשני. כדאי לבחור קודם מלון: [המלונות הקרובים לבית חב״ד](/d/koh-samui/#hotels).
- ביום שישי סוגרים מוקדם (14:30-17:00). על שבת באי: [שבת ראשונה בקוסמוי](/blog/first-shabbat-koh-samui/).

## הרשימה המלאה

לחיצה על שם המקום פותחת אותו במפה, ובכל שורה יש ניווט ל-Waze ול-Google Maps. הפרטים נבדקו ב-6 בדצמבר 2026, ובכל זאת מתקשרים לפני שמגיעים, בעיקר בשבת.

%s

## איך קוראים את ההשגחה

**מהדרין - חב״ד** הוא ועד הכשרות של חב״ד תאילנד, עם חלב ישראל. **איגוד הרבנים** הוא גוף ישראלי פרטי שמקל בחלב נכרי. ההסבר המלא ב[מדריך רמות הכשרות](/blog/kashrut-levels-thailand/). לכל המסעדות בכל היעדים: [מסעדות כשרות בתאילנד](/blog/kosher-restaurants-thailand/).

## שאלות נפוצות

### כמה מסעדות כשרות יש בקוסמוי?

%d מקומות במאגר: 12 בהשגחת ועד הכשרות של חב״ד ו-10 בהשגחת איגוד הרבנים.

### איפה הכי כדאי לישון בקוסמוי למי ששומר שבת?

בצ'אוונג, במרחק הליכה של דקות מבית חב״ד. ברשימה ב[מדריך קוסמוי](/d/koh-samui/#hotels) יש מלונות לפי מרחק.

### האם יש מאפייה כשרה בקוסמוי?

כן, מאפייה של בית חב״ד בצ'אוונג ועוד מאפייה בבופוט. ראו בטבלה.

## מקורות

- [ועד הכשרות של חב״ד תאילנד](https://www.thaikashrut.com) - רשימת מקומות מושגחים
- נתוני המסעדות נבדקו ב-6 בדצמבר 2026 לפי מקורות ציבוריים.
""" % (n, n, n, he_tbl, n)
open(os.path.join(ROOT, "content/blog", FN), "w", encoding="utf-8").write(HE)
def tbl(L):
    h = {"en": "| Place | Type | Supervision | Details |\n|---|---|---|---|", "fr": "| Lieu | Type | Surveillance | Détails |\n|---|---|---|---|"}[L]
    return h + "\n" + "\n".join(g.conv_table_row(L, r) for r in rows)
EN = """---
title: "Kosher restaurants in Koh Samui: %d places, by area and supervision"
description: All the kosher restaurants in Koh Samui in one place: Chaweng, Bophut, Fisherman's Village, opening hours, phone numbers and directions. Which are under Chabad and which under Igud HaRabanim.
image_alt: Sunset at Chaweng Beach, Koh Samui
summary: Koh Samui has %d kosher places: 12 under the Chabad Kashrut Committee (mehadrin) and 10 under Igud HaRabanim. Most are in Chaweng and Bophut within walking distance of the Chabad House, and one in Fisherman's Village. On Friday most close between 2:30 and 5:00 pm.
---

Koh Samui is the destination with the largest kosher choice in Thailand: you can eat at a different place every evening for two weeks. Here are all the places, in the order they appear in our database, with hours, phone and directions.

## In short

- **%d places** in Koh Samui: meat, dairy, sushi, Italian, bakery and more.
- **12 under Chabad** (mehadrin, chalav Yisrael) and **10 under Igud HaRabanim**.
- Most are in Chaweng and Bophut, within walking distance of one another. It is worth choosing a hotel first: [hotels near the Chabad House](/d/koh-samui/#hotels).
- On Friday they close early (2:30-5:00 pm). For Shabbat on the island: [your first Shabbat in Koh Samui](/blog/first-shabbat-koh-samui/).

## The full list

Clicking a place name opens it on the map, and each row has directions for Waze and Google Maps. The details were checked on 6 December 2026; still, call before you arrive, especially on Shabbat.

%s

## How to read the supervision

**Mehadrin - Chabad** is the Chabad Thailand Kashrut Committee, with chalav Yisrael. **Igud HaRabanim** is a private Israeli body that is lenient on non-Jewish milk. The full explanation is in the [kashrut levels guide](/blog/kashrut-levels-thailand/). For all restaurants in all destinations: [kosher restaurants in Thailand](/blog/kosher-restaurants-thailand/).

## Frequently asked questions

### How many kosher restaurants are there in Koh Samui?

%d places in our database: 12 under the Chabad Thailand Kashrut Committee and 10 under Igud HaRabanim.

### Where is the best place to stay in Koh Samui if you keep Shabbat?

In Chaweng, a few minutes' walk from the Chabad House. The list in the [Koh Samui guide](/d/koh-samui/#hotels) has hotels by distance.

### Is there a kosher bakery in Koh Samui?

Yes, a Chabad House bakery in Chaweng and another bakery in Bophut. See the table.

## Sources

- [Chabad Thailand Kashrut Committee](https://www.thaikashrut.com) - list of supervised places
- The restaurant data was checked on 6 December 2026 against public sources.
""" % (n, n, n, tbl("en"), n)
FR = """---
title: "Restaurants casher (cacher) à Koh Samui : %d adresses, par quartier et par surveillance"
description: Restaurant cacher à Koh Samui : toutes les adresses casher au même endroit - Chaweng, Bophut, Fisherman's Village, horaires, téléphones et itinéraires. Lesquelles sont sous Habad et lesquelles sous l'Igud HaRabanim.
image_alt: Coucher de soleil sur la plage de Chaweng, Koh Samui
summary: Koh Samui compte %d adresses casher : 12 sous le comité de cacherout de Habad (mehadrin) et 10 sous l'Igud HaRabanim. La plupart sont à Chaweng et Bophut, à distance de marche du Beth Habad, et une à Fisherman's Village. Le vendredi, la plupart ferment entre 14 h 30 et 17 h.
---

Koh Samui est la destination au plus grand choix casher de Thaïlande : on peut manger dans un lieu différent chaque soir pendant deux semaines. Voici toutes les adresses, dans l'ordre de notre base de données, avec horaires, téléphone et itinéraire.

## En bref

- **%d adresses** à Koh Samui : viande, lacté, sushi, italien, boulangerie et plus.
- **12 sous Habad** (mehadrin, 'halav Israël) et **10 sous l'Igud HaRabanim**.
- La plupart sont à Chaweng et Bophut, à distance de marche les unes des autres. Mieux vaut choisir d'abord l'hôtel : [hôtels près du Beth Habad](/d/koh-samui/#hotels).
- Le vendredi, elles ferment tôt (14 h 30-17 h). Pour Chabbat sur l'île : [premier Chabbat à Koh Samui](/blog/first-shabbat-koh-samui/).

## La liste complète

Un clic sur le nom d'un lieu l'ouvre sur la carte, et chaque ligne propose un itinéraire pour Waze et Google Maps. Les informations ont été vérifiées le 6 décembre 2026 ; appelez tout de même avant d'arriver, surtout le Chabbat.

%s

## Comment lire la surveillance

**Mehadrin - Habad** désigne le comité de cacherout de Habad Thaïlande, avec 'halav Israël. **Igoud HaRabanim** est un organisme israélien privé, plus souple sur le lait non juif. L'explication complète se trouve dans le [guide des niveaux de cacherout](/blog/kashrut-levels-thailand/). Pour tous les restaurants de toutes les destinations : [restaurants casher en Thaïlande](/blog/kosher-restaurants-thailand/).

## Questions fréquentes

### Combien y a-t-il de restaurants casher à Koh Samui ?

%d adresses dans notre base : 12 sous le comité de cacherout de Habad Thaïlande et 10 sous l'Igud HaRabanim.

### Où dormir à Koh Samui quand on observe Chabbat ?

À Chaweng, à quelques minutes à pied du Beth Habad. La liste du [guide de Koh Samui](/d/koh-samui/#hotels) classe les hôtels par distance.

### Y a-t-il une boulangerie casher à Koh Samui ?

Oui, une boulangerie du Beth Habad à Chaweng et une autre à Bophut. Voir le tableau.

## Sources

- [Comité de cacherout de Habad Thaïlande](https://www.thaikashrut.com) - liste des lieux surveillés
- Les données sur les restaurants ont été vérifiées le 6 décembre 2026 auprès de sources publiques.
""" % (n, n, n, tbl("fr"), n)
for L, t in (("en", EN), ("fr", FR)):
    open(os.path.join(ROOT, "content/blog", L, FN), "w", encoding="utf-8").write(t)
print("rows", n, "missing", g.missing)
