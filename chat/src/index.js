// השרת של הצ'אט: בודק מגבלות, שולף מהמאגר, שואל את המודל ומחזיר תשובה עם כפתורים שנבנו בקוד.
import { kbReader, search, topics, destsIn, mentioned } from './kb.js';
import { RULES, SCHEMA, MODEL, TOPICS, siteData } from './prompt.js';
import { clean, fixText, unsupported, trip, NO_OFFER, isHalacha, isBooked, cutKashrut, kashrutAll } from './guard.js';
import { seal, open, mac } from './seal.js';

const LIM = { conv: 12, vis: 20, ip: 60, chars: 400, out: 700 };
const PRICE = { in: 0.1, write: 0.125, read: 0.01, out: 0.5 }; // מיליוניות דולר לטוקן, Claude Haiku 5.5
const MSG = {
  he: { conv: 'הגענו לסוף השיחה הזו. אפשר להתחיל שיחה חדשה, או להמשיך בדפים האלה:', day: 'הגעתם למספר השאלות היומי. מחר אפשר להמשיך, ובינתיים הדפים האלה יכולים לעזור:', cap: 'העוזר נח כרגע. הדפים האלה באתר יכולים לענות לכם:', err: 'משהו השתבש אצלי. הדפים האלה באתר יכולים לענות לכם:', bye: 'אני עוזר רק בטיול כשר בתאילנד, ולכן השיחה הזו נסגרת כאן. אשמח לעזור בשיחה חדשה על הטיול.', owner: 'KohSher הוא פרויקט פרטי ועצמאי. פרטי המפעיל ודרכי הקשר נמצאים בדף הזה:', ownerPage: 'פרטי מפעיל', num: 'את הפרט הזה אני לא רוצה לנחש. המידע המלא נמצא בדף הזה:' },
  en: { conv: 'We have reached the end of this chat. You can start a new one, or continue on these pages:', day: 'You have reached the daily number of questions. You can continue tomorrow. Meanwhile, these pages may help:', cap: 'The assistant is resting right now. These pages may answer your question:', err: 'Something went wrong on my side. These pages may answer your question:', bye: 'I only help with kosher travel in Thailand, so this chat ends here. Happy to help in a new chat about your trip.', owner: 'KohSher is a private, independent project. The operator and contact details are on this page:', ownerPage: 'Legal notice', num: 'I would rather not guess this detail. The full information is on this page:' },
  fr: { conv: 'Cette conversation est terminée. Vous pouvez en commencer une nouvelle ou continuer sur ces pages :', day: 'Vous avez atteint le nombre de questions par jour. Vous pourrez continuer demain. En attendant, ces pages peuvent vous aider :', cap: "L'assistant se repose pour le moment. Ces pages peuvent répondre à votre question :", err: "Un problème est survenu de mon côté. Ces pages peuvent répondre à votre question :", bye: "Je n'aide que pour les voyages casher en Thaïlande, cette conversation s'arrête donc ici. Je serai ravi de vous aider dans une nouvelle conversation sur votre voyage.", owner: 'KohSher est un projet privé et indépendant. Les coordonnées figurent sur cette page :', ownerPage: 'Mentions légales', num: 'Je préfère ne pas deviner ce détail. Les informations complètes sont sur cette page :' }
};

const today = () => new Date().toLocaleDateString('en-CA', { timeZone: 'Asia/Jerusalem' });
const id = () => crypto.randomUUID().replace(/-/g, '').slice(0, 16);

async function hit(db, day, k) { // מוסיף אחד ומחזיר את המונה
  return (await db.prepare('INSERT INTO hits (day,k,n) VALUES (?,?,1) ON CONFLICT(day,k) DO UPDATE SET n=n+1 RETURNING n').bind(day, k).first()).n;
}
async function reserve(db, day, amount, cap) { // שומר מקום בתקציב לפני הקריאה, בפעולה אחת, כדי ששאלות במקביל לא יעברו את התקרה
  await db.prepare('INSERT OR IGNORE INTO day (day) VALUES (?)').bind(day).run();
  const r = await db.prepare('UPDATE day SET spent=spent+?1, calls=calls+1 WHERE day=?2 AND spent+?1<=?3 RETURNING spent').bind(amount, day, cap).first();
  if (!r) await db.prepare('UPDATE day SET capped=capped+1 WHERE day=?').bind(day).run();
  return !!r;
}
async function human(env, token, ip) {
  if (!env.TURNSTILE_SECRET) return env.DEV === '1';
  if (!token) return false;
  const f = new FormData(); f.append('secret', env.TURNSTILE_SECRET); f.append('response', token); if (ip) f.append('remoteip', ip);
  try { return !!(await (await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', { method: 'POST', body: f })).json()).success; } catch { return false; }
}

async function ask(env, system, messages) {
  const r = await fetch((env.AI_API_URL || 'https://api.anthropic.com') + '/v1/messages', {
    method: 'POST', signal: AbortSignal.timeout(25000),
    headers: { 'content-type': 'application/json', 'x-api-key': env.AI_API_KEY, 'anthropic-version': '2023-06-01' },
    body: JSON.stringify({ model: env.AI_MODEL || MODEL, max_tokens: LIM.out, thinking: { type: 'disabled' }, system, messages, output_config: { format: { type: 'json_schema', schema: SCHEMA } } })
  });
  const b = await r.json();
  if (!r.ok) throw Object.assign(new Error('ai ' + r.status + ' ' + (b.error?.type || '')), { free: true });
  const u = b.usage || {}, cost = Math.ceil((u.input_tokens || 0) * PRICE.in + (u.cache_creation_input_tokens || 0) * PRICE.write + (u.cache_read_input_tokens || 0) * PRICE.read + (u.output_tokens || 0) * PRICE.out);
  let out = null; if (b.stop_reason === 'end_turn') try { out = JSON.parse(b.content.find(c => c.type === 'text').text); } catch { /* נטפל כתקלה */ }
  return { out, cost, usage: u, stop: b.stop_reason };
}

const short = s => { if (!s || s.length <= 150) return s || ''; const i = s.lastIndexOf('. ', 150); return i > 50 ? s.slice(0, i + 1) : s.slice(0, s.lastIndexOf(' ', 140)) + '...'; };
const noHe = (l, c) => { if (l === 'he') return c; const h = x => /[א-ת]/.test(x || ''); if (h(c.c)) c.c = ''; if (h(c.w)) c.w = ''; if (h(c.h)) c.h = ''; if (h(c.ad)) c.ad = ''; c.s = (c.s || []).filter(x => !h(x)); return c; }; // טקסט שאין לו תרגום לא מוצג בכרטיס באנגלית ובצרפתית
// כרטיס לתצוגה. הקישור תמיד מהמאגר, אף פעם לא מהמודל
const card = (i, it) => ({ id: i, t: it.t, n: it.n || '', nm: it.nm, d: it.d, lv: it.lv, w: it.w, c: it.t === 'hotel' ? it.c : it.t === 'tour' ? short(it.f[0]) : '', s: it.t === 'hotel' ? [it.f[0]] : it.t === 'food' || it.t === 'shops' ? [it.f[0], it.f[1]] : it.t === 'chabad' ? [it.f[1]] : it.t === 'tour' ? [it.f[1]].filter(Boolean) : [], u: it.u, nav: it.nav, bk: it.bk, x: it.x, b: it.b, ls: it.ls, fly: it.fly, tpl: it.tpl,
  ...(it.t === 'food' || it.t === 'shops' ? { ad: it.f[2], p: it.f[3], h: it.f[4] } : it.t === 'chabad' ? { ad: it.f[1], p: it.f[2] } : {}) }); // כתובת, טלפון ושעות: לסיכום בוואטסאפ

// הצעד הבא בתכנון: אם המודל לא הציע, משלימים לפי מה שעוד לא דובר עליו
const NEXT = {
  hotel: ['מלון ליד בית הכנסת', 'A hotel near the synagogue', 'Un hôtel près de la synagogue'], food: ['איפה אוכלים כשר?', 'Where can we eat kosher?', 'Où manger casher ?'], chabad: ['איך נרשמים לסעודות שבת?', 'How do we sign up for Shabbat meals?', "Comment s'inscrire aux repas de Chabbat ?"],
  tour: ['מה כדאי לעשות?', 'What is worth doing?', 'Que faire sur place ?'], transfer: ['איך מגיעים מהשדה?', 'How do we get from the airport?', "Comment venir de l'aéroport ?"], esim: ['איזה סים לקנות?', 'Which SIM to get?', 'Quelle carte SIM prendre ?']
};
function next(ask, st, lang, D) {
  const l = { he: 0, en: 1, fr: 2 }[lang], out = ask.slice(0, 2), left = Object.keys(NEXT).filter(k => !st.tl.includes(k) && !(k === 'hotel' && st.booked) && (D || k === 'esim'));
  const cover = out.flatMap(topics); for (const k of left) { if (out.length >= 3) break; if (!cover.includes(k)) out.push(NEXT[k][l]); }
  return out;
}
// שני מלונות שמתאימים לנוסעים, מהקרוב לרחוק, וקישור לכל המלונות באזור
function stay(D, st, lang) {
  const kids = st.trip.kids?.length, fam = i => /family|famil|kids|connecting/i.test(i.x2 + ' ' + i.c) || /משפח|ילדים/.test(i.c), near = `o-near-${D.dest.s}-1`;
  let l = Object.entries(D.items).filter(([, i]) => i.t === 'hotel' && !(kids && i.f[4])); if (kids) l = [...l.filter(x => fam(x[1])), ...l.filter(x => !fam(x[1]))];
  return D.items[near] ? { items: l.slice(0, 2).map(([i, x]) => noHe(lang, card(i, x))), all: card(near, D.items[near]) } : null;
}

// הקישורים שהגולש ביקש במפורש בשאלה הזו, לפי סדר עדיפות
function wanted(q, tps, dest, items, named) {
  const svc = tps.some(t => /transfer|flight|car|bike|esim/.test(t)) && !tps.some(t => /hotel|tour/.test(t)), own = named.filter(x => x[2] >= 2).map(x => x[0]).filter(i => items[i] && (items[i].bk || items[i].x)), out = svc ? [] : [...own];
  if (dest) {
    const syn = named.find(x => x[0].startsWith('c-'))?.[0].split('-').at(-1) || '1';
    if (tps.includes('hotel')) out.push(...[`o-near-${dest}-${syn}`, `o-near-${dest}-1`]);
    for (const t of ['transfer', 'flight', 'car', 'bike']) if (tps.includes(t)) out.push(`o-${t}-${dest}`);
  }
  if (tps.includes('esim')) out.push('o-esim');
  return [...new Set(out)].filter(i => items[i]);
}

const WHERE = {
  he: ['בכל יעד נראה לכם מלונות ליד בית חב״ד או בית הכנסת המקומי, עם מחיר וזמינות.', 'לאיזה יעד אתם נוסעים?'],
  en: ['For each destination we can show you hotels near the Chabad house or the local synagogue, with prices and availability.', 'Where are you going?'],
  fr: ['Pour chaque destination, nous vous montrons des hôtels près du Beth Habad ou de la synagogue locale, avec prix et disponibilité.', 'Où partez-vous ?']
};

export async function chat(req, env, ctx) {
  let b; try { b = await req.json(); } catch { return { status: 400, body: { error: 'json' } }; }
  const pageLang = ['he', 'en', 'fr'].includes(b.lang) ? b.lang : 'he', q = typeof b.q === 'string' ? b.q.replace(/[\u0000-\u001f\u200b-\u200f\u202a-\u202e]/g, ' ').trim() : '';
  if (!q || q.length > LIM.chars) return { status: 400, body: { error: 'length' } };
  const lang = /[א-ת]/.test(q) ? 'he' : pageLang === 'he' && /[a-z]{3}/i.test(q) ? (/[éèàçùœ]|\b(où|je|les|des|est|quel|casher|pour)\b/i.test(q) ? 'fr' : 'en') : pageLang;
  const M = MSG[lang], day = today(), ip = req.headers.get('cf-connecting-ip') || '';
  const path = typeof b.path === 'string' && /^\/[\w\-/%.]*$/.test(b.path) ? b.path.slice(0, 120) : '/';
  const kb = kbReader(env.KB_BASE, env.FETCH || fetch), db = env.DB;

  let st = b.state ? await open(env.STATE_SECRET, b.state) : null;
  if (st && (Date.now() - st.at > 6 * 36e5)) st = null;
  if (!st) {
    if (!await human(env, b.ts, ip)) return { status: 403, body: { error: 'check' } };
    st = { id: id(), at: Date.now(), n: 0, h: [], off: [], bad: 0, trip: {}, dest: '', tp: [] };
  }
  // יעד: מהשאלה, אחרת מהשיחה, אחרת מהדף
  const names = await kb.get(lang + '/names.json'), dests = await kb.get(lang + '/dests.json');
  const inQ = destsIn(q); let named = mentioned(names, q, inQ.length === 1 ? inQ[0] : '');
  const pageDest = dests.find(d => path.includes('/' + d.s + '/') || path.includes('chabad/' + d.s))?.s || '';
  // בלי יעד בשאלה: פריט מיעד אחר מחליף את היעד של השיחה רק כשהשם שלו זוהה במלואו
  const moved = st.h.length > 0 && !!pageDest && pageDest !== st.page; // הגולש עבר לדף של יעד אחר, והשיחה עוברת איתו
  const here = (!moved && st.h.length && st.dest) || pageDest; if (!inQ.length && here) named = named.filter(x => x[1] === here || x[2] >= 2);
  const nd = [...new Set(named.map(x => x[1]))];
  const dest = inQ[0] || (nd.length === 1 ? nd[0] : '') || (moved ? pageDest : '') || (st.h.length ? st.dest : '') || pageDest || '';
  if (!inQ.length && dest && nd.length > 1 && nd.includes(dest)) named = named.filter(x => x[1] === dest);
  const qt = topics(q), link = /קישור|לינק|\blink|\blien/i.test(q); let tps = qt; if (!named.length && q.length < 60 && (!tps.length || link)) tps = [...new Set([...tps, ...st.tp])];
  const sq = q.length < 40 && st.h.length ? q + ' ' + (st.h.at(-1)[0] || '') : q;
  const links = l => { const seen = new Set(); return l.filter(c => { const p = c.u.split('#')[0]; return !seen.has(p) && seen.add(p); }).slice(0, 3).map(c => ({ u: c.u, t: c.t })); };
  let chunks = await search(kb, lang, sq, { dest, n: named.length ? 2 : tps.some(t => /food|hotel|shops|chabad/.test(t)) && dest ? 3 : 4 });
  const stop = async (say, extra = {}) => ({ status: 200, body: { say, links: links(chunks), end: true, ...extra } });

  // מגבלות, מהזול ליקר
  if (st.bad >= 3) return stop(M.bye, { links: [] });
  if (st.n >= LIM.conv) return stop(M.conv);
  const vis = /^[a-z0-9]{8,32}$/.test(b.vid || '') ? b.vid : 'none', iph = (await mac(env.STATE_SECRET, day + ip)).slice(0, 22);
  const vh = (await mac(env.STATE_SECRET, day + 'v' + vis)).slice(0, 22);
  if (await hit(db, day, 'i' + iph) > LIM.ip || await hit(db, day, 'v' + vh) > LIM.vis) return stop(M.day);
  if (!env.AI_API_KEY) return stop(M.cap, { end: false });

  // שאלה קצרה על מלון בלי יעד: שואלים לאן, עם כפתור לכל יעד. בלי קריאה ל-AI, ולכן מיידי וחינם
  const pick = dests.map(d => d.n);
  if (!dest && !named.length && !st.h.length && qt.includes('hotel') && qt.every(t => /^(hotel|chabad|tour)$/.test(t)) && !/ילדים|ילד|משפח|סיור|אטרקצי|זוג|kid|famil|tour|enfant/i.test(q) && q.length < 60) {
    const [say, question] = WHERE[lang], mid = id();
    st.n++; st.at = Date.now(); st.page = pageDest; st.tp = ['hotel']; st.tl = ['hotel']; st.h = [[q, say + '\n' + question]];
    ctx.waitUntil(db.prepare('INSERT INTO q (id,day,conv,lang,path,dest,topic,scope,text,known,offer) VALUES (?,?,?,?,?,?,?,?,?,?,?)').bind(mid, day, st.id, lang, path, '', 'hotels', 'ok', clean(q), 1, '').run());
    return { status: 200, body: { id: mid, say, points: [], question, cards: [], offer: null, links: [], trip: st.trip, ask: pick, left: LIM.conv - st.n, state: await seal(env.STATE_SECRET, st) } };
  }

  // נתוני האתר לשאלה הזו
  const need = [...new Set([dest, ...inQ, ...named.map(x => x[1])].filter(Boolean))].slice(0, 3), files = await Promise.all(need.map(d => kb.get(`${lang}/d-${d}.json`)));
  const items = Object.assign({}, ...files.map(f => f.items)), D = dest ? files[need.indexOf(dest)] : null;
  if (!need.length) { const f = await kb.get(`${lang}/d-${dests[0].s}.json`); items['o-esim'] = f.items['o-esim']; }
  const { text: data, valid } = siteData({ D, others: files.filter(f => f !== D && inQ.includes(f.dest.s)), items, tps, named: named.map(x => x[0]), chunks, dests });
  st.trip = trip(b.trip && { ci: b.trip.ci, co: b.trip.co, adults: +b.trip.ad || 0, kids: b.trip.kids }, day, st.trip);
  const system = [{ type: 'text', text: RULES, cache_control: { type: 'ephemeral' } }];
  const messages = st.h.slice(-5).flatMap(([u, a]) => [{ role: 'user', content: u }, { role: 'assistant', content: a }]);
  messages.push({ role: 'user', content: `SITE DATA\n${data}\n\nToday: ${day}. Page: ${path}. Known trip: ${JSON.stringify(st.trip)}. ALREADY OFFERED: ${st.off.join(', ') || 'nothing'}.\n\nUSER MESSAGE\n${q}` });

  const est = Math.ceil((RULES.length / 3.5 + JSON.stringify(messages).length * 0.75) * PRICE.write + LIM.out * PRICE.out);
  if (!await reserve(db, day, est, Math.round((+env.DAY_USD || 0.5) * 1e6))) return stop(M.cap, { end: false });
  let r; try { r = await ask(env, system, messages); } catch (e) {
    console.error('chat', e.message);
    ctx.waitUntil(db.prepare('UPDATE day SET spent=max(0,spent-?), errors=errors+1 WHERE day=?').bind(e.free ? est : 0, day).run());
    return stop(M.err, { end: false });
  }
  await db.prepare('UPDATE day SET spent=max(0,spent+?) WHERE day=?').bind(r.cost - est, day).run();
  const o = r.out; if (!o) { ctx.waitUntil(db.prepare('UPDATE day SET errors=errors+1 WHERE day=?').bind(day).run()); return stop(M.err, { end: false }); }

  // בדיקת התשובה
  const fx = x => cutKashrut(fixText(x)); let say = fx(o.say), points = (o.points || []).map(fx).filter(Boolean).slice(0, 4), question = fixText(o.question), scope = o.scope, topic = TOPICS.includes(o.topic) ? o.topic : 'other', known = !!o.known;
  const offered = [], src = chunks[(o.page | 0) - 1], body = { links: src && scope === 'ok' ? [{ u: src.u, t: src.t }] : [], cards: [], offer: null };
  if (scope === 'owner') { say = M.owner; points = []; question = ''; body.links = [{ u: (lang === 'he' ? '' : '/' + lang) + '/site-info/', t: M.ownerPage }]; }
  else { // משפט או נקודה עם מספר שלא מופיע בנתונים יורדים, והשאר נשאר
    const base = data + ' ' + st.h.map(x => x[1]).join(' ') + ' ' + q, bad = x => unsupported(x, base).length > 0 || kashrutAll(x);
    points = points.filter(x => !bad(x)); if (bad(question)) question = '';
    if (bad(say)) { say = say.split(/(?<=[.?])\s+/).filter(x => !bad(x)).join(' '); if (!say) { say = M.num; known = false; body.links = links(src ? [src, ...chunks] : chunks).slice(0, 1); } }
  }
  if (scope === 'other') { st.bad++; if (st.bad >= 3) { say = M.bye; body.end = true; } }
  if (scope === 'ok') {
    if (isHalacha(q)) topic = 'halacha'; if (o.booked || isBooked(q)) st.booked = 1;
    const quiet = NO_OFFER.has(topic), noStay = st.booked && !(link && qt.includes('hotel')), ids = [...new Set((o.cards || []).map(x => String(x).replace(/[[\]\s]/g, '')))].filter(x => valid.has(x) && !x.startsWith('o-')).slice(0, 3);
    body.cards = ids.filter(i => !(quiet && /hotel|tour/.test(items[i].t)) && !(items[i].wp && !named.some(x => x[0] === i))
      && !(/hotel|tour/.test(items[i].t) && st.off.includes(i) && !qt.includes(items[i].t) && !named.some(x => x[0] === i) && !link)).map(i => noHe(lang, card(i, items[i])));
    const of = String(o.offer || '').replace(/[[\]\s]/g, '');
    const asked = wanted(q, link ? tps : qt, dest, items, named).filter(i => !(noStay && /^(h-|o-near)/.test(i)));
    if (of && valid.has(of) && !quiet && !(items[of].wp && !named.some(x => x[0] === of)) && (!st.off.includes(of) || asked.includes(of)) && !ids.includes(of)) body.offer = noHe(lang, card(of, items[of]));
    // מי שביקש מלון, סיור, הסעה וכדומה תמיד מקבל כפתור, גם אם המודל שכח
    if (!quiet && asked.length && !body.offer && !body.cards.some(c => c.bk || c.x)) body.offer = noHe(lang, card(asked[0], items[asked[0]]));
    st.trip = trip(o.trip, day, st.trip);
    // תיבת לינה: מופיעה פעם אחת ברגע שיש הקשר של תכנון, ועוד תזכורת אחת אחרי ארבע תשובות. לא אחרי "כבר הזמנתי"
    // כמה שירותים בשאלה אחת (הסעה וגם סים): כפתור לכל אחד
    if (!quiet) for (const i of asked.filter(i => /^o-(transfer|flight|car|bike|esim)/.test(i) && i !== body.offer?.id).slice(0, 2)) if (body.offer) body.cards.push({ ...noHe(lang, card(i, items[i])), o: 1 });
    // השוואה בין יעדים: קישור למלונות בכל אחד מהם
    if (!quiet && !noStay && inQ.length > 1) for (const d of inQ.slice(0, 3)) { const i = `o-near-${d}-1`; if (items[i] && body.offer?.id !== i && !body.cards.some(c => c.id === i)) body.cards.push({ ...noHe(lang, card(i, items[i])), o: 1 }); }
    if (noStay) { body.cards = body.cards.filter(c => c.t !== 'hotel'); if (body.offer && /hotel|near/.test(body.offer.t)) body.offer = null; }
    // אחרי מלונות מסוימים - גם קישור לכל המלונות סביב אותו בית כנסת, פעם אחת
    const nr = dest && `o-near-${dest}-1`; if (!body.offer && body.cards.some(c => c.t === 'hotel' && c.d === dest) && items[nr] && !st.off.includes(nr)) body.offer = noHe(lang, card(nr, items[nr]));
    const hasStay = [...body.cards, body.offer].some(c => c && /hotel|near/.test(c.t)), due = st.lt == null ? st.n >= 1 || st.trip.ci || st.trip.kids?.length || !qt.length : (st.ln || 0) < 2 && st.n - st.lt >= 4;
    if (hasStay) { st.lt = st.n; st.ln = (st.ln || 0) + 1; }
    else if (D && due && !quiet && !st.booked) { body.stay = stay(D, st, lang); if (body.stay) { st.lt = st.n; st.ln = (st.ln || 0) + 1; offered.push(...body.stay.items.map(c => c.id), body.stay.all.id); } }
    for (const c of [...body.cards.filter(c => /hotel|tour/.test(c.t)), body.offer].filter(Boolean)) offered.push(c.id);
  }
  // אותו דף לא מוצע לקריאה פעמיים באותה שיחה
  if (scope === 'ok' && known) body.links = body.links.filter(l => !(st.pg || []).includes(l.u.split('#')[0])); st.pg = [...new Set([...(st.pg || []), ...body.links.map(l => l.u.split('#')[0])])].slice(-12);
  body.say = say; body.points = points; body.question = scope === 'ok' && !body.end ? question : ''; body.trip = st.trip; body.ask = scope === 'ok' ? (o.ask || []).map(fixText).filter(x => x && x.length < 60 && /[א-ת]/.test(x) === (lang === 'he')).slice(0, 2) : [];
  if (scope === 'ok' && !body.end) { st.tl = [...new Set([...(st.tl || []), ...qt, ...(body.stay || offered.some(i => /^h-|^o-near/.test(i)) ? ['hotel'] : [])])]; body.ask = !dest && qt.some(t => /hotel|food|chabad|tour|transfer/.test(t)) ? pick : next(body.ask, st, lang, D); }
  body.id = id(); st.n++; st.at = Date.now(); st.dest = dest; st.page = pageDest; st.tp = tps; st.off = [...new Set([...st.off, ...offered])].slice(-20); st.h = [...st.h, [q, [say, ...points.map(x => '- ' + x), question].filter(Boolean).join('\n')]].slice(-6);
  body.left = LIM.conv - st.n; body.state = await seal(env.STATE_SECRET, st);
  if (env.DEV === '1') body.debug = { cost: r.cost, usage: r.usage, data: data.length, dest, tps, named };
  ctx.waitUntil(db.prepare('INSERT INTO q (id,day,conv,lang,path,dest,topic,scope,text,known,offer) VALUES (?,?,?,?,?,?,?,?,?,?,?)')
    .bind(body.id, day, st.id, lang, path, dest, topic, scope, clean(q), known ? 1 : 0, offered.join(',')).run());
  return { status: 200, body };
}

export async function click(req, env) {
  let b; try { b = JSON.parse(await req.text()); } catch { return { status: 400, body: {} }; }
  if (/^[a-f0-9]{16}$/.test(b.id || '') && /^[a-z0-9-]{3,60}$/.test(b.item || '')) await env.DB.prepare("UPDATE q SET click=substr(CASE WHEN click='' THEN ?1 ELSE click||','||?1 END,1,300) WHERE id=?2 AND day>=?3 AND instr(','||click||',',','||?1||',')=0").bind(b.item, b.id, new Date(Date.now() - 2 * 864e5).toISOString().slice(0, 10)).run();
  return { status: 200, body: { ok: 1 } };
}

export async function report(env, days) {
  const from = new Date(Date.now() - days * 864e5).toISOString().slice(0, 10), all = async (s, ...a) => (await env.DB.prepare(s).bind(...a).all()).results;
  return {
    from, days: await all('SELECT day, spent/1000000.0 usd, calls, capped, errors FROM day WHERE day>=? ORDER BY day', from),
    totals: (await all("SELECT count(*) questions, count(DISTINCT conv) chats, sum(known) answered, sum(offer<>'') offers, sum(click<>'') clicked FROM q WHERE day>=?", from))[0],
    topics: await all('SELECT topic, dest, count(*) n, sum(known) known FROM q WHERE day>=? AND scope=\'ok\' GROUP BY topic, dest ORDER BY n DESC LIMIT 30', from),
    unanswered: await all("SELECT text, dest, lang, day FROM q WHERE day>=? AND known=0 AND scope='ok' ORDER BY day DESC LIMIT 60", from),
    questions: await all("SELECT text, dest, topic, lang, day FROM q WHERE day>=? AND known=1 AND scope='ok' ORDER BY day DESC LIMIT 120", from),
    clicks: await all("SELECT click, count(*) n FROM q WHERE day>=? AND click<>'' GROUP BY click ORDER BY n DESC LIMIT 30", from)
  };
}

export async function cleanup(env) {
  const old = new Date(Date.now() - 90 * 864e5).toISOString().slice(0, 10), two = new Date(Date.now() - 2 * 864e5).toISOString().slice(0, 10);
  await env.DB.batch([
    env.DB.prepare("INSERT OR IGNORE INTO sums SELECT day, lang, dest, topic, count(*), sum(known), sum(offer<>''), sum(click<>'') FROM q WHERE day<? GROUP BY day, lang, dest, topic").bind(old),
    env.DB.prepare('DELETE FROM q WHERE day<?').bind(old), env.DB.prepare('DELETE FROM hits WHERE day<?').bind(two)
  ]);
}

// קישור קצר מהסיכום בוואטסאפ: chat.kohsher.com/g/he/phuket/h-phuket-1. היעד נלקח רק מהמאגר, אף פעם לא מהכתובת
export async function goto(u, env) {
  const m = u.pathname.match(/^\/g\/(he|en|fr)\/([a-z-]{2,30})\/([a-z0-9-]{3,60})$/), home = 'https://kohsher.com/'; if (!m) return home;
  const page = home + (m[1] === 'he' ? '' : m[1] + '/') + 'd/' + m[2] + '/?utm_source=chat_wa';
  let it; try { it = (await kbReader(env.KB_BASE, env.FETCH || fetch).get(`${m[1]}/d-${m[2]}.json`)).items[m[3]]; } catch { return home; }
  if (!it) return page;
  if (it.t === 'near' && it.x) { const q = u.searchParams, t = trip({ ci: q.get('ci'), co: q.get('co'), adults: +q.get('a') || 0, kids: (q.get('k') || '').split('.').filter(Boolean) }, today()); return it.x.replace('campaign=kohsher-chat', 'campaign=kohsher-wa') + (t.ci ? `&checkin=${t.ci}&checkout=${t.co}&adults=${t.ad || 2}${t.kids?.length ? '&children=' + t.kids.length : ''}` : ''); }
  if (it.x && !it.fly) return it.x.replace('cmp=kohsher-chat', 'cmp=kohsher-wa').replace('marker=815182.chat', 'marker=815182.wa');
  if (!it.bk) return it.nav || page;
  const b = new URL(it.bk), q = u.searchParams, t = trip({ ci: q.get('ci'), co: q.get('co'), adults: +q.get('a') || 0, kids: (q.get('k') || '').split('.').filter(Boolean) }, today()); let x = '';
  if (t.ci) { for (const [k, v] of [['checkin', t.ci], ['checkout', t.co], ['group_adults', t.ad || 2], ['no_rooms', 1], ['group_children', t.kids?.length || 0]]) b.searchParams.set(k, v); (t.kids || []).forEach(n => b.searchParams.append('age', n)); x = `&checkin=${t.ci}&checkout=${t.co}&adults=${t.ad || 2}`; }
  return `https://www.stay22.com/allez/booking?aid=kosherguides&campaign=kohsher-wa&lang=${m[1]}&link=${encodeURIComponent(b)}${x}`;
}

export default {
  async fetch(req, env, ctx) {
    if (!env.STATE_SECRET) env = { ...env, STATE_SECRET: 'kohsher-state:' + (env.AI_API_KEY || crypto.randomUUID()) }; // סוד אחד פחות להזין: החתימה נגזרת ממפתח ה-AI
    const u = new URL(req.url), origin = req.headers.get('origin') || '', ok = (env.ORIGINS || '').split(',').includes(origin);
    const H = { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'x-content-type-options': 'nosniff', vary: 'origin', ...(ok ? { 'access-control-allow-origin': origin } : {}) };
    if (u.pathname === '/report' && req.method === 'GET') {
      const a = (req.headers.get('authorization') || '').replace(/^Bearer /, '');
      if (!env.REPORT_KEY || await mac(env.STATE_SECRET, a) !== await mac(env.STATE_SECRET, env.REPORT_KEY)) return new Response('{}', { status: 401, headers: H });
      return new Response(JSON.stringify(await report(env, Math.min(90, Math.max(1, +u.searchParams.get('days') || 7)))), { headers: H });
    }
    if (u.pathname.startsWith('/g/') && (req.method === 'GET' || req.method === 'HEAD')) return new Response(null, { status: 302, headers: { location: await goto(u, env), 'cache-control': 'no-store', 'x-robots-tag': 'noindex, nofollow', 'referrer-policy': 'no-referrer' } });
    if (!ok) return new Response('{}', { status: 403, headers: H });
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: { ...H, 'access-control-allow-methods': 'POST', 'access-control-allow-headers': 'content-type', 'access-control-max-age': '86400' } });
    if (req.method !== 'POST' || +(req.headers.get('content-length') || 0) > 30000) return new Response('{}', { status: 405, headers: H });
    try {
      const r = u.pathname === '/chat' ? await chat(req, env, ctx) : u.pathname === '/click' ? await click(req, env) : { status: 404, body: {} };
      return new Response(JSON.stringify(r.body), { status: r.status, headers: H });
    } catch (e) { console.error('chat fatal', e.message); return new Response('{"error":"server"}', { status: 500, headers: H }); }
  },
  async scheduled(_, env, ctx) { ctx.waitUntil(cleanup(env)); }
};
