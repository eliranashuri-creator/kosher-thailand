// בונה את מאגר הידע של הצ'אט מתוך docs/ ומתוך chat/kb-src.json. build.py מריץ אותו בסוף כל בנייה, כך שהמאגר תמיד תואם לאתר.
// הקבצים מתפרסמים עם האתר ב-assets/kb, והשרת של הצ'אט קורא אותם משם
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { words, forms, plain, shard, SHARDS, PER, nameWords } from './src/text.js';

const ROOT = path.resolve(import.meta.dirname, '..'), DOCS = path.join(ROOT, 'docs'), OUT = path.join(DOCS, 'assets/kb');
const SRC = JSON.parse(fs.readFileSync(path.join(ROOT, 'chat/kb-src.json'), 'utf8'));
const SKIP = /^(blog\/index\.html$|site-info|about|join|privacy|terms|accessibility|my-guide|assets|404\.html|_tr)(\/|$)/; // דפי מפעיל, יצירת קשר ומסמכים
const LANGS = ['he', 'en', 'fr'];

const dec = s => s.replace(/&#x([0-9a-f]+);/gi, (_, h) => String.fromCodePoint(parseInt(h, 16))).replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(+n))
  .replace(/&nbsp;/g, ' ').replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
const strip = h => dec(h.replace(/<(script|style|svg|form|select|button|figure|iframe)\b[\s\S]*?<\/\1>/g, ' ').replace(/<(br|\/p|\/li|\/dd|\/tr|\/div|\/h\d|\/td|\/article)[^>]*>/g, ' \n').replace(/<[^>]+>/g, ' '))
  .replace(/[ \t]+/g, ' ').replace(/\s*\n\s*/g, '\n').trim();

function pages(lang) {
  const base = lang === 'he' ? DOCS : path.join(DOCS, lang), out = [];
  (function walk(dir) {
    for (const f of fs.readdirSync(dir, { withFileTypes: true })) {
      const p = path.join(dir, f.name), rel = path.relative(base, p);
      if (SKIP.test(rel) || (lang === 'he' && /^(en|fr)(\/|$)/.test(rel))) continue;
      if (f.isDirectory()) walk(p); else if (f.name === 'index.html') out.push([path.dirname(rel) === '.' ? '' : path.dirname(rel) + '/', p]);
    }
  })(base);
  return out.sort((a, b) => a[0] < b[0] ? -1 : 1);
}

const dests = SRC.he.dests.map(d => d.s);
function destOf(rel, title) {
  const hit = dests.find(s => rel.includes('d/' + s + '/') || rel.includes(s));
  if (hit) return hit;
  const c = rel.match(/^chabad\/([a-z-]+)\//); if (c) return dests.find(s => c[1].startsWith(s)) || '';
  const d = SRC.en.dests.filter(x => plain(title).includes(plain(x.he)) || plain(title).includes(plain(x.en)));
  return d.length === 1 ? d[0].s : '';
}

fs.rmSync(OUT, { recursive: true, force: true });
const report = {};
// שמות ופרטים של מפעיל האתר נלקחים מדף פרטי המפעיל עצמו, ולכן לא צריך לכתוב אותם כאן
const op = strip(fs.readFileSync(path.join(DOCS, 'site-info/index.html'), 'utf8').match(/<main[\s\S]*<\/main>/)[0]);
const opEn = strip(fs.readFileSync(path.join(DOCS, 'en/site-info/index.html'), 'utf8').match(/<main[\s\S]*<\/main>/)[0]);
const NAMES = [op.match(/על ידי ([א-ת]+ [א-ת]+)/)?.[1], opEn.match(/by ([A-Z][a-z]+ [A-Z][a-z]+)/)?.[1]].filter(Boolean);
if (NAMES.length < 2) throw new Error("לא נמצא שם המפעיל בדף פרטי האתר - אי אפשר לוודא שהמאגר נקי");
const PRIVATE = [...new Set(NAMES.flatMap(n => [n, ...n.split(' ')]))];
const allowedPhones = new Set(JSON.stringify(SRC).match(/\+?\d[\d -]{7,}\d/g)?.map(x => x.replace(/\D/g, '')) || []);
function audit(text, where) {
  for (const n of PRIVATE) if (new RegExp('(^|[^א-תa-z])[והבלכמש]?' + n + '([^א-תa-z]|$)', 'i').test(text)) throw new Error('פרט אישי במאגר: ' + where);
  for (const m of text.match(/[\w.+-]+@[\w-]+\.[\w.]+/g) || []) if (m !== 'contact@kohsher.com') throw new Error('כתובת מייל במאגר: ' + where + ' ' + m);
  for (const m of text.match(/(\+972|\b05\d)[\d -]{7,}\d/g) || []) if (!allowedPhones.has(m.replace(/\D/g, ''))) throw new Error('טלפון ישראלי שלא מופיע ברשימת המקומות: ' + where);
}

// כל קישור הזמנה חייב לשאת את מזהה השותף שלנו. קישור בלי עמלה עוצר את הבנייה
for (const L of LANGS) for (const [id, i] of Object.entries(SRC[L].items)) {
  if (i.bk && !/^https:\/\/www\.booking\.com\//.test(i.bk)) throw new Error('קישור מלון שלא עובר דרך Stay22: ' + id); // chat.js עוטף כל קישור Booking ב-Stay22
  if (i.x && !/^https:\/\/www\.stay22\.com\/embed\/gm\?aid=kosherguides&campaign=kohsher-chat&/.test(i.x) && !/^https:\/\/tp\.media\/r\?.*marker=\d+\.chat&/.test(i.x) && !/^https:\/\/www\.getyourguide\.com\/.*partner_id=[A-Z0-9]+&cmp=kohsher-chat$/.test(i.x)) throw new Error('קישור הזמנה בלי מזהה שותף: ' + id);
  if (i.t === 'hotel' && (!i.bk || i.u || i.nav)) throw new Error('מלון בלי קישור הזמנה עם עמלה, או עם קישור אחר: ' + id);
}
const hash = crypto.createHash('md5');
const put = (f, o) => { const t = JSON.stringify(o); hash.update(t); fs.writeFileSync(f, t); return t.length; };
for (const L of LANGS) {
  const chunks = [], idx = Array.from({ length: SHARDS }, () => ({})), dir = path.join(OUT, L);
  fs.mkdirSync(dir, { recursive: true });
  for (const [rel, file] of pages(L)) {
    const h = fs.readFileSync(file, 'utf8');
    if (/name="robots" content="noindex/.test(h)) continue;
    const title = dec(h.match(/<title>(.*?)<\/title>/)[1]).replace(/ \| KohSher$/, '').replace(/^KohSher \| /, '');
    let m = h.slice(h.indexOf('<main'), h.indexOf('</main>'));
    m = m.replace(/<(section|div|nav|aside)[^>]*(class="(hstrip|affnote|crumb|crumbs)[^"]*"|id="(reads|next)")[\s\S]*?<\/\1>/g, ' ').replace(/<p class="affnote"[\s\S]*?<\/p>/g, ' ');
    m = m.replace(/<(a|p|span|small|div|details)[^>]*class="[^"]*(credit|pcred)[^"]*"[\s\S]*?<\/\1>/g, ' ').replace(/<figcaption[\s\S]*?<\/figcaption>/g, ' '); // קרדיטים לתמונות
    const d = destOf(rel, title), url = '/' + (L === 'he' ? '' : L + '/') + rel;
    for (const part of m.split(/(?=<h2\b)/)) {
      const id = part.match(/^<h2[^>]*\bid="([^"]+)"/)?.[1];
      const head = part.startsWith('<h2') ? strip(part.match(/<h2[^>]*>([\s\S]*?)<\/h2>/)?.[1] || '') : '';
      const body = strip(part.replace(/<h2[\s\S]*?<\/h2>/, ''));
      if (body.length < 60 || /^(עוד |More |Autres |D'autres |Plus d)/.test(head)) continue;
      for (let i = 0; i < body.length;) { // קטעים של עד 1,000 תווים, נחתכים בסוף שורה או משפט
        let j = Math.min(body.length, i + 1000);
        if (j < body.length) { const k = Math.max(body.lastIndexOf('\n', j), body.lastIndexOf('. ', j) + 1); if (k > i + 450) j = k; }
        chunks.push({ u: url + (id ? '#' + id : ''), t: title, h: head, d, x: body.slice(i, j).trim() }); i = j;
      }
    }
  }
  chunks.forEach((c, n) => {
    audit([c.t, c.h, c.x].join('\n'), c.u);
    const w = {};
    for (const [s, k] of [[c.t, 3], [c.h, 3], [c.x, 1]]) for (const t of words(s)) for (const f of forms(t)) w[f] = Math.min(9, (w[f] || 0) + k);
    for (const f in w) (idx[shard(f)][f] ||= []).push(n, w[f]);
  });
  idx.forEach((o, i) => put(path.join(dir, `i${i}.json`), o));
  put(path.join(dir, 'm.json'), chunks.map(c => [c.d ? dests.indexOf(c.d) : -1, c.x.length, c.u.split('#')[0].length]));
  for (let i = 0; i < chunks.length; i += PER) put(path.join(dir, `c${i / PER}.json`), chunks.slice(i, i + PER));
  const S = SRC[L];
  for (const d of S.dests) {
    const out = { dest: d, items: Object.fromEntries(Object.entries(S.items).filter(([, v]) => v.d === d.s || !v.d)) };
    audit(JSON.stringify(out).replace(/\\n/g, ' '), 'd/' + d.s);
    put(path.join(dir, `d-${d.s}.json`), out);
  }
  // שמות כל הפריטים, כדי לזהות מקום גם כשהגולש לא אמר באיזה יעד הוא
  put(path.join(dir, 'names.json'), Object.entries(S.items).filter(([, v]) => v.n).map(([id, v]) => [id, v.d, v.t, nameWords(v)]));
  put(path.join(dir, 'dests.json'), S.dests.map(({ s, n, en, he, f }) => ({ s, n, en, he, tag: f.tagline })));
  report[L] = { pages: new Set(chunks.map(c => c.u.split('#')[0])).size, chunks: chunks.length };
}
fs.writeFileSync(path.join(OUT, 'v.json'), JSON.stringify({ v: hash.digest('hex').slice(0, 10), n: SRC.he.dests.map(d => d.s) }));
console.log("מאגר הצ'אט:", JSON.stringify(report));
