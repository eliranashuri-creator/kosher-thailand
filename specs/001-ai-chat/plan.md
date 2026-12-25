# Implementation Plan: צ'אט AI ל-KohSher

## Summary
Worker קטן ב-Cloudflare מקבל שאלה, שולף קטעים מהמאגר, קורא ל-Claude Haiku 5.5 ומחזיר JSON.
חלון השיחה הוא קובץ JS אחד שנטען בלחיצה.

## Technical Context
- **Worker**: JavaScript, בלי ספריות בזמן ריצה. D1 למונים ולשאלות. קובצי המאגר כ-static assets.
- **מאגר**: `chat/build-kb.mjs` קורא את `docs/` ואת `chat/kb-src.json` ש-`build.py` כותב.
- **בדיקות**: `node --test`, בלי קריאות AI. סט חי של 24 שאלות ב-`chat/eval.mjs`.
- **פלט המודל**: `output_config.format` עם JSON schema. מזהים בלבד, בלי קישורים.
- **מצב שיחה**: חתום בשרת (HMAC) ונשמר אצל הגולש, כדי שאי אפשר לזייף היסטוריה.

## Constitution Check
עובר: הקישורים בקוד (III), בדיקת פרטים אישיים בבנייה (IV), תקציב לפני קריאה (V), טעינה בלחיצה (VI).

## Project Structure
```text
chat/build-kb.mjs      בניית המאגר ובדיקת פרטיות
chat/src/              text.js, kb.js, prompt.js, guard.js, limits.js, index.js
chat/migrations/       D1
chat/test/             בדיקות
src/chat.js            חלון השיחה
build.py               כפתור, הגדרות, מסמכים משפטיים, kb-src.json
```
