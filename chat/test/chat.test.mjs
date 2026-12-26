import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import worker, { chat, click, report, cleanup } from '../src/index.js';
import { clean, unsupported, fixText, trip } from '../src/guard.js';
import { env, ai, req, ctx } from './env.mjs';
const go = async (e, b, h) => (await chat(req(b, h), e, ctx)).body;

test('שאלת אוכל בפוקט: רק הנושא והיעד נשלחים, והכרטיס נבנה מהמאגר', async () => {
  const e = env(), calls = ai(() => ({ cards: ['f-phuket-1', 'f-fake-9'], say: 'יש כמה מקומות.' }));
  const r = await go(e, { q: 'איפה אוכלים כשר בפוקט?' }), data = calls[0].messages.at(-1).content;
  assert.match(data, /ALL FOOD LISTED/); assert.doesNotMatch(data, /ALL HOTEL|ALL TOUR/); assert.ok(data.length < 9000, 'גודל ' + data.length);
  assert.deepEqual(r.cards.map(c => c.id), ['f-phuket-1']); assert.match(r.cards[0].u, /\/d\/phuket\//); assert.equal(r.offer, null);
});
test('יעד מהדף ומהשיחה', async () => {
  const e = env(), calls = ai(() => ({}));
  const a = await go(e, { q: 'איזה מלון קרוב לבית חב"ד?', path: '/d/krabi/' }); assert.equal(a.debug.dest, 'krabi');
  const b = await go(e, { q: 'ומה עם צ\'יאנג מאי?', path: '/d/krabi/', state: a.state }); assert.equal(b.debug.dest, 'chiang-mai'); assert.deepEqual(b.debug.tps.includes('hotel') || calls[1].messages.length === 3, true);
  const c = await go(e, { q: 'תודה, ומה הכי זול?', path: '/d/krabi/', state: b.state }); assert.equal(c.debug.dest, 'chiang-mai');
});
test('מילה כללית לא מחליפה את היעד של הדף', async () => { const e = env(); ai(() => ({})); const r = await go(e, { q: 'ומה עם אוכל כשר, משהו ארוך?', path: '/d/phuket/' }); assert.equal(r.debug.dest, 'phuket'); });
test('פרטי מלון מגיעים למודל גם בכתיב עברי', async () => {
  const e = env(), calls = ai(() => ({ topic: 'hotels', say: "הצ'ק-אין מ-15:00." }));
  const r = await go(e, { q: "מתי הצ'ק אין במובנפיק?" }); assert.match(calls[0].messages.at(-1).content, /Check-in from 15:00/); assert.match(r.say, /15:00/);
});
test('מחיר, טלפון או שעה שלא במאגר נחסמים', async () => {
  const e = env(); ai(() => ({ say: 'לילה עולה 450 ₪.' })); const r = await go(e, { q: 'כמה עולה מלון בפוקט?' });
  assert.doesNotMatch(r.say, /450/); assert.equal(e.DB.raw.prepare('SELECT known FROM q').get()?.known ?? 0, 0);
  assert.equal(unsupported('טלפון +66 76 111 2222', 'phone +66 76 602 816').length, 1); assert.equal(unsupported('פתוח 12:00-21:30', 'א-ה 12:00-21:30').length, 0); assert.equal(unsupported('בשנת 2027 יש 25 מלונות', '').length, 0);
});
test('קישורים ומקף ארוך נמחקים', () => { assert.equal(fixText('שלום — [כאן](https://evil.com) https://x.co [h-phuket-1]'), 'שלום - כאן'); });
test('הצעה: אחת, לא חוזרת, ולא בנושאי כשרות', async () => {
  const e = env(); ai(() => ({ topic: 'transport', offer: 'o-transfer-phuket' }));
  const a = await go(e, { q: 'איך מגיעים מהשדה בפוקט?' }); assert.match(a.offer.x, /tp\.media.*marker=815182\.chat/);
  const b = await go(e, { q: 'וכמה זמן נסיעה?', state: a.state }); assert.equal(b.offer, null);
  ai(() => ({ topic: 'kashrut', offer: 'o-car-phuket', cards: ['h-phuket-1'] })); const c = await go(e, { q: 'המסעדה הזו בפוקט באמת כשרה?' }); assert.equal(c.offer, null); assert.equal(c.cards.length, 0);
});
test('תאריכים: נשמרים רק אם הם הגיוניים', () => {
  assert.deepEqual(trip({ ci: '2027-02-07', co: '2027-02-14', adults: 2 }, '2026-12-26'), { ci: '2027-02-07', co: '2027-02-14', ad: 2 });
  assert.deepEqual(trip({ ci: '2025-02-07', co: '2025-02-14', adults: 0 }, '2026-12-26'), {}); assert.deepEqual(trip({ ci: '2027-02-14', co: '2027-02-07', adults: 99 }, '2026-12-26'), {});
});
test('12 שאלות בשיחה', async () => {
  const e = env(), calls = ai(() => ({})); let s; for (let i = 0; i < 12; i++) { const r = await go(e, { q: 'אוכל בפאי ' + i, state: s }); s = r.state; assert.ok(!r.end); }
  const r = await go(e, { q: 'עוד אחת', state: s }); assert.equal(r.end, true); assert.equal(calls.length, 12); assert.ok(calls.at(-1).messages.length <= 11);
});
test('20 לגולש ביום, גם בשיחות חדשות, ו-60 לרשת', async () => {
  const e = env(), calls = ai(() => ({})); for (let i = 0; i < 25; i++) await go(e, { q: 'אוכל בפאי' }); assert.equal(calls.length, 20);
  for (let i = 0; i < 60; i++) await go(e, { q: 'אוכל בפאי', vid: 'visitor' + String(i).padStart(4, '0') }); assert.equal(calls.length, 20 + 35);
});
test('תקרה יומית מחזיקה גם בשאלות במקביל', async () => {
  const e = env({ DAY_USD: '0.005' }), calls = ai(() => ({}));
  const rs = await Promise.all(Array.from({ length: 30 }, (_, i) => go(e, { q: 'אוכל כשר בפוקט', vid: 'visitor' + String(i).padStart(4, '0') }, { 'cf-connecting-ip': '9.9.9.' + i })));
  const d = e.DB.raw.prepare('SELECT * FROM day').get(); assert.ok(d.spent <= 5000, 'הוצאה ' + d.spent); assert.ok(calls.length < 30); assert.ok(d.capped > 0);
  const no = rs.find(r => !r.state); assert.ok(no.links.length > 0 && no.say.includes('הדפים'));
});
test('שימוש זר נסגר אחרי שלוש פעמים', async () => {
  const e = env(), calls = ai(() => ({ scope: 'other', topic: 'other', say: 'אני כאן לטיול בתאילנד.' })); let s, r; for (let i = 0; i < 3; i++) { r = await go(e, { q: 'תכתוב לי קוד בפייתון', state: s }); s = r.state; }
  assert.equal(r.end, true); await go(e, { q: 'ועוד', state: s }); assert.equal(calls.length, 3);
});
test('מצב שיחה מזויף נדחה, ובלי בדיקת אדם אין שיחה', async () => {
  const e = env({ DEV: '0' }); ai(() => ({})); assert.equal((await chat(req({ q: 'שלום', state: 'eyJuIjowfQ.xxxx' }), e, ctx)).status, 403);
});
test('מי מאחורי האתר: תשובה קבועה, בלי פרטים', async () => { const e = env(); ai(() => ({ scope: 'owner', say: 'משהו' })); const r = await go(e, { q: 'מי הבעלים של האתר?' }); assert.match(r.say, /פרויקט פרטי/); assert.equal(r.links[0].u, '/site-info/'); });
test('תקלת AI: הודעה וקישורים, והכסף חוזר', async () => { const e = env(); ai(() => ({ status: 529 })); const r = await go(e, { q: 'אוכל כשר בפוקט' }); await Promise.all(ctx.p); assert.ok(r.links.length); assert.equal(e.DB.raw.prepare('SELECT spent FROM day').get().spent, 0); });
test('אין מפתח AI: עדיין מקבלים דפים', async () => { const e = env({ AI_API_KEY: '' }); const r = await go(e, { q: 'visa for Thailand', lang: 'en' }); assert.ok(r.links.some(l => l.u.startsWith('/en/'))); });
test('שמירה בלי פרטים, לחיצה, דוח ומחיקה', async () => {
  const e = env(); ai(() => ({ topic: 'transport', offer: 'o-esim' })); const r = await go(e, { q: 'קוראים לי דוד כהן, 050-1234567, a@b.com, צריך סים בפוקט' }); await Promise.all(ctx.p);
  const row = e.DB.raw.prepare('SELECT * FROM q').get(); assert.doesNotMatch(row.text, /דוד|1234567|a@b/); assert.match(row.text, /סים/);
  await click(new Request('https://x/click', { method: 'POST', body: JSON.stringify({ id: r.id, item: 'o-esim' }) }), e); assert.equal((await report(e, 7)).totals.clicked, 1);
  e.DB.raw.prepare("UPDATE q SET day='2026-01-01'").run(); await cleanup(e); assert.equal(e.DB.raw.prepare('SELECT count(*) c FROM q').get().c, 0); assert.equal(e.DB.raw.prepare('SELECT n FROM sums').get().n, 1);
  assert.equal(clean('7/2/2027 עד 14/2/2027'), '7/2/2027 עד 14/2/2027');
});
test('פניות מאתר אחר והדוח בלי מפתח נחסמים', async () => {
  const e = env({ REPORT_KEY: 'k' }); assert.equal((await worker.fetch(req({ q: 'x' }, { origin: 'https://evil.com' }), e, ctx)).status, 403);
  assert.equal((await worker.fetch(new Request('https://chat.kohsher.com/report'), e, ctx)).status, 401); assert.equal((await worker.fetch(new Request('https://chat.kohsher.com/report', { headers: { authorization: 'Bearer k' } }), e, ctx)).status, 200);
});
test('המאגר נקי מפרטי המפעיל, והמלון הסגור לא בו', () => {
  const dir = new URL('../../docs/assets/kb/', import.meta.url).pathname, op = fs.readFileSync(dir + '../../site-info/index.html', 'utf8').match(/על ידי ([א-ת]+) ([א-ת]+)/);
  for (const f of fs.readdirSync(dir, { recursive: true }).filter(f => /\/(c|d-)/.test(f))) { const t = fs.readFileSync(dir + f, 'utf8'); assert.ok(!t.includes(op[1]) && !t.includes(op[1] + ' ' + op[2]), f); if (/d-koh-samui/.test(f)) assert.doesNotMatch(t, /buri-rasa/); }
});

test('מלון ביעד בלי רשימת מלונות: תמיד יש כפתור עם קישור, גם אם המודל שכח', async () => {
  for (const [d, n] of [['פאי', 'pai'], ['קראבי', 'krabi'], ['קופנגן', 'koh-phangan']]) {
    const e = env(), calls = ai(() => ({ topic: 'hotels', say: 'אפשר למצוא מלונות ליד בית חב"ד.' })), r = await go(e, { q: `מלון ליד בית חב"ד ב${d}` });
    assert.equal(r.offer?.id, `o-near-${n}-1`, d); assert.match(r.offer.x, /stay22\.com\/embed\/gm\?aid=kosherguides.*lat=.*lng=/); assert.match(calls[0].messages.at(-1).content, /o-near-/);
  }
});
test('בקשה מפורשת לקישור מחזירה אותו שוב', async () => {
  const e = env(); ai(() => ({ topic: 'hotels' })); const a = await go(e, { q: 'מלון ליד בית חב"ד בפאי' }); const b = await go(e, { q: 'תשלח לי קישור', state: a.state }); assert.equal(b.offer?.id, 'o-near-pai-1');
});
test('הסעה, רכב וסים: כפתור גם כשהמודל לא החזיר', async () => {
  for (const [q, id] of [['צריך הסעה מהשדה בפוקט', 'o-transfer-phuket'], ['להשכיר רכב בקראבי', 'o-car-krabi'], ['איזה סים לקנות לתאילנד?', 'o-esim'], ['יש טיסה לצ\'יאנג מאי?', 'o-flight-chiang-mai']]) { const e = env(); ai(() => ({ topic: 'transport' })); assert.equal((await go(e, { q })).offer?.id, id, q); }
});

test('כרטיס מלון: מרחק עם שם המקום, ותיאור, בשלוש השפות', async () => {
  for (const [lang, q, re] of [['he', 'מלון בבנגקוק', /מבית|בניין עם/], ['en', 'Hotel in Bangkok', /walk from|same building as/], ['fr', 'Hôtel à Bangkok près de la synagogue', /à pied d|même bâtiment/]]) {
    const e = env(); ai(() => ({ topic: 'hotels', cards: ['h-bangkok-1', 'h-bangkok-2', 'h-bangkok-3'] })); const r = await go(e, { q, lang });
    assert.equal(r.cards.length, 3); for (const c of r.cards) { assert.match(c.w, re); assert.ok(c.c.length > 30, c.n); if (lang !== 'he') assert.doesNotMatch(c.w + c.c, /[א-ת]/); }
  }
});

test('כרטיס סיור באנגלית ובצרפתית בלי עברית', async () => {
  for (const lang of ['en', 'fr']) for (const id of ['a-hkt-phiphi', 'a-hkt-similan', 'a-hkt-oldtown']) { const e = env(); ai(() => ({ topic: 'attractions', cards: [id] })); const r = await go(e, { q: lang === 'en' ? 'What to do in Phuket?' : 'Que faire à Phuket ?', lang }); assert.doesNotMatch(JSON.stringify([r.cards[0].n, r.cards[0].s, r.cards[0].c]), /[א-ת]/); }
});

test('כל יעד מזוהה בשמו בשלוש השפות', async () => {
  const { destsIn } = await import('../src/kb.js');
  for (const l of ['he', 'en', 'fr']) for (const d of JSON.parse(fs.readFileSync(new URL(`../../docs/assets/kb/${l}/dests.json`, import.meta.url)))) for (const n of [d.n, d.en, d.he]) assert.deepEqual(destsIn(`מלון ב${n} hotel ${n} ?`), [d.s], l + ' ' + n);
});

test('מעבר לדף של יעד אחר מעביר גם את השיחה', async () => {
  const e = env(); ai(() => ({})); const a = await go(e, { q: 'מה עם אוכל כשר?', path: '/d/phuket/' }); assert.equal(a.debug.dest, 'phuket');
  const b = await go(e, { q: 'ומה עם מלון?', path: '/d/krabi/', state: a.state }); assert.equal(b.debug.dest, 'krabi');
  const c = await go(e, { q: 'ובפאי?', path: '/d/krabi/', state: b.state }), d = await go(e, { q: 'ומה עם מלון?', path: '/d/krabi/', state: c.state }); assert.equal(d.debug.dest, 'pai');
});

test('סיור: מסומן אם הקישור לסיור אחד או לרשימה', () => {
  const d = JSON.parse(fs.readFileSync(new URL('../kb-src.json', import.meta.url))); let one = 0, many = 0;
  for (const l in d) for (const [id, i] of Object.entries(d[l].items)) if (i.t === 'tour') { const list = /\/s\/\?q=|search/.test(decodeURIComponent(i.x)); assert.equal(!!i.ls, list, id); list ? many++ : one++; }
  assert.ok(one && many); console.log('סיור אחד', one / 3, 'רשימה', many / 3);
});

test('תיבת לינה: משפחה עם תאריכים מקבלת אותה בתשובה הראשונה, בלי מלון למבוגרים בלבד, ופעם אחת', async () => {
  const e = env(); ai(() => ({ topic: 'itinerary', trip: { ci: '2027-02-08', co: '2027-02-15', adults: 2, kids: [3, 6, 9] } })); let r = await go(e, { q: 'אנחנו זוג עם שלושה ילדים, מה כדאי לדעת?', path: '/d/koh-samui/' });
  assert.equal(r.stay.items.length, 2); for (const c of r.stay.items) assert.doesNotMatch(c.n, /Avani|Kimpton/); assert.deepEqual(r.trip.kids, [3, 6, 9]); assert.match(r.stay.all.x, /embed\/gm.*lat=/);
  let shown = 0; for (let i = 0; i < 7; i++) { r = await go(e, { q: 'ומה עוד?', path: '/d/koh-samui/', state: r.state }); if (r.stay) shown++; } assert.equal(shown, 1);
});
test('מי שכבר הזמין מלון לא מקבל תיבת לינה, וגם לא בשאלת כשרות', async () => {
  const e = env(); ai(() => ({ booked: true, topic: 'food' })); const r = await go(e, { q: 'כבר הזמנו מלון, מה עוד?', path: '/d/phuket/' }); assert.equal(r.stay, undefined); assert.ok(!r.ask.some(x => /מלון/.test(x)));
  const f = env(); ai(() => ({ topic: 'kashrut' })); assert.equal((await go(f, { q: 'זה כשר למהדרין?', path: '/d/phuket/' })).stay, undefined);
});
test('מקום פולחן לא מוצע מיוזמת הצ\'אט, אבל מוצג כששואלים עליו', async () => {
  const e = env(); ai(() => ({ topic: 'attractions', cards: ['a-hkt-bigbuddha', 'a-hkt-phiphi'], offer: 'a-hkt-chalong' })); const r = await go(e, { q: 'מה עושים עם ילדים?', path: '/d/phuket/' }); assert.deepEqual(r.cards.map(c => c.id), ['a-hkt-phiphi']); assert.notEqual(r.offer?.id, 'a-hkt-chalong');
  const s = await go(e, { q: 'ספר לי על הבודהה הגדול של פוקט' }); assert.ok(s.cards.some(c => c.id === 'a-hkt-bigbuddha'));
});
test('תמיד יש שאלות המשך, על מה שעוד לא דובר', async () => { const e = env(); ai(() => ({ ask: [] })); const r = await go(e, { q: 'איפה אוכלים כשר?', path: '/d/phuket/' }); assert.ok(r.ask.length >= 2); assert.ok(!r.ask.some(x => /אוכלים/.test(x))); });

test('כבר הזמינו מלון, או שאלה בהלכה: בלי שום הצעת לינה', async () => {
  const e = env(); ai(() => ({ topic: 'food', cards: ['h-phuket-1'], offer: 'o-near-phuket-1' })); const r = await go(e, { q: 'כבר הזמנו מלון. איפה אוכלים?', path: '/d/phuket/' }); assert.equal(r.offer, null); assert.equal(r.stay, undefined); assert.equal(r.cards.length, 0);
  const f = env(); ai(() => ({ topic: 'chabad_shabbat', offer: 'o-near-phuket-1' })); const h = await go(f, { q: 'מותר להשתמש במעלית של המלון בשבת?', path: '/d/phuket/' }); assert.equal(h.offer, null); assert.equal(h.stay, undefined);
  assert.equal(fixText('נבדק ב-2026-12-06.'), 'נבדק ב-6.12.2026.');
});

test('הסעה וגם סים: שני כפתורים. השוואה בין יעדים: נתונים וקישור למלונות בשניהם', async () => {
  const e = env(); ai(() => ({ topic: 'transport', offer: 'o-transfer-koh-samui' })); const r = await go(e, { q: 'איך מגיעים מהשדה בקוסמוי ומה עם סים?' }); assert.deepEqual([r.offer.id, ...r.cards.map(c => c.id)], ['o-transfer-koh-samui', 'o-esim']);
  const f = env(), calls = ai(() => ({ topic: 'chabad_shabbat' })); const s = await go(f, { q: 'מתלבטים בין פוקט לקוסמוי, מה עדיף לשבת?' }); const d = calls[0].messages.at(-1).content; assert.match(d, /DESTINATION פוקט/); assert.match(d, /DESTINATION קוסמוי/);
  const ids = [s.offer?.id, ...s.cards.map(c => c.id)]; assert.ok(ids.includes('o-near-phuket-1') && ids.includes('o-near-koh-samui-1'));
});
test('שאלות המשך בשפת השאלה', async () => { const e = env(); ai(() => ({ ask: ['כן, שומרים שבת', 'What to do?'] })); const r = await go(e, { q: 'Hotels in Koh Samui please', lang: 'he' }); assert.ok(r.ask.length && !r.ask.some(x => /[א-ת]/.test(x))); });

test('אין הכללה על כשרות, גם אם המודל כתב', async () => {
  const e = env(); ai(() => ({ topic: 'food', say: 'בקוסמוי יש כמה מסעדות כשרות, כולן בהשגחה מהדרין. הקרובה ביותר היא סיטרה.', points: ['כל המקומות בהשגחת חב״ד', 'סיטרה: בשרי, מהדרין'] }));
  const r = await go(e, { q: 'איפה אוכלים כשר בקוסמוי?' }); assert.equal(r.say, 'בקוסמוי יש כמה מסעדות כשרות. הקרובה ביותר היא סיטרה.'); assert.deepEqual(r.points, ['סיטרה: בשרי, מהדרין']);
});

test('קישור קצר מוואטסאפ: מוביל רק ליעדים מהמאגר, עם תאריכים ועמלה', async () => {
  const w = (await import('../src/index.js')).default, e = env(), g = async p => (await w.fetch(new Request('https://chat.kohsher.com' + p), e, ctx)).headers.get('location');
  const h = await g('/g/he/phuket/h-phuket-1?ci=2027-02-08&co=2027-02-15&a=2&k=3.6'); assert.match(h, /^https:\/\/www\.stay22\.com\/allez\/booking\?aid=kosherguides&campaign=kohsher-wa/); assert.match(decodeURIComponent(h), /checkin=2027-02-08.*group_children=2&age=3&age=6/);
  assert.match(await g('/g/he/krabi/o-near-krabi-1?ci=2027-02-10&co=2027-02-14&a=2'), /stay22\.com\/embed\/gm\?aid=kosherguides&campaign=kohsher-wa.*lat=8\.036.*checkin=2027-02-10&checkout=2027-02-14&adults=2/);
  assert.match(await g('/g/he/phuket/f-phuket-1'), /google\.com\/maps/); assert.match(await g('/g/en/phuket/a-hkt-kohae'), /partner_id=VADKSUE&cmp=kohsher-wa/); assert.match(await g('/g/he/phuket/o-esim'), /815182\.wa/);
  for (const p of ['/g/he/phuket/nope-1', '/g/he/zzz/h-1-1', '/g/he/phuket/https://evil.com', '/g/xx/a/b']) assert.match(await g(p), /^https:\/\/kohsher\.com\//);
});

test('מלון בלי יעד: כפתור לכל יעד בלי AI, והיעד שנבחר מקבל מלונות', async () => {
  const e = env(), calls = ai(() => ({ topic: 'hotels' })), r = await go(e, { q: 'איפה כדאי לישון קרוב לבית חב״ד?' });
  assert.equal(calls.length, 0); assert.ok(r.ask.length >= 8 && r.ask.includes('פוקט')); assert.ok(r.question);
  const p = await go(e, { q: 'פוקט', state: r.state }); assert.equal(calls.length, 1); assert.equal(p.stay.all.id, 'o-near-phuket-1'); assert.equal(p.stay.items.length, 2);
  for (const [q, lang] of [['Where to stay close to a Chabad house?', 'en'], ["Où dormir près d'un Beth Habad ?", 'fr']]) { const x = await go(env(), { q, lang }); assert.ok(x.ask.length >= 8, q); }
  assert.equal(calls.length, 1); await go(env(), { q: 'מלון ליד בית חב״ד', path: '/d/phuket/' }); assert.equal(calls.length, 2);
});
