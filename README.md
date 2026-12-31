# KohSher - כל מה שכשר בתאילנד

אתר סטטי. הנתונים ב-`data/`, העיצוב והסקריפטים ב-`src/`, והבנייה:

```
python3 build.py   # בונה את docs/ (GitHub Pages מגיש מ-/docs)
```

- קודי שותפים: `data/config.json` → `affiliate`
- קישורי טפסים (הוספה/דיווח): `data/config.json` → `forms`
- דומיין: לעדכן `base_url` ו-`base_path` (ל-"" בדומיין משלו) ולהוסיף `docs/CNAME`

- כתובת: https://kohsher.com (Cloudflare DNS, GitHub Pages, קובץ docs/CNAME)

## מלון ענה לנו על שבת
מזינים את התשובות במקום אחד, `src/hotel_pages.py`: מצב המפתח והדלתות ב-`SHB`, והפירוט ב-`HCONF` (`rows`, `sh`, `key`, `card` לכרטיסים, `short` לכתבות). משם זה מופיע לבד בדף המלון, בדף היעד, בדף בית חב״ד, בדפי החגים, בהשוואת המלונות, בכתבות, ב-llms ובסינון "מפתח רגיל". לצ'אט: שדה `f` ב-`chat/facts/hotels.json`. לא לכתוב מידע על מפתח ב-`info` של המלון. אותו מלון ב-ShabbatMap: `cities/<עיר>.py`.
