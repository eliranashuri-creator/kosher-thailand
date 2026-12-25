-- הוצאה יומית, במיליוניות דולר
CREATE TABLE day (day TEXT PRIMARY KEY, spent INTEGER NOT NULL DEFAULT 0, calls INTEGER NOT NULL DEFAULT 0, capped INTEGER NOT NULL DEFAULT 0, errors INTEGER NOT NULL DEFAULT 0);
-- מונים לגולש ולרשת. נמחקים אחרי יומיים
CREATE TABLE hits (day TEXT NOT NULL, k TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (day, k)) WITHOUT ROWID;
-- שאלות, אחרי ניקוי, בלי זהות. הנוסח נמחק אחרי 90 יום
CREATE TABLE q (id TEXT PRIMARY KEY, day TEXT NOT NULL, conv TEXT NOT NULL, lang TEXT NOT NULL, path TEXT NOT NULL, dest TEXT NOT NULL DEFAULT '', topic TEXT NOT NULL DEFAULT '', scope TEXT NOT NULL DEFAULT 'ok',
  text TEXT NOT NULL, known INTEGER NOT NULL DEFAULT 0, offer TEXT NOT NULL DEFAULT '', click TEXT NOT NULL DEFAULT '');
CREATE INDEX q_day ON q (day);
-- סיכום מספרי שנשאר אחרי המחיקה
CREATE TABLE sums (day TEXT NOT NULL, lang TEXT NOT NULL, dest TEXT NOT NULL, topic TEXT NOT NULL, n INTEGER NOT NULL, known INTEGER NOT NULL, offers INTEGER NOT NULL, clicks INTEGER NOT NULL, PRIMARY KEY (day, lang, dest, topic)) WITHOUT ROWID;
