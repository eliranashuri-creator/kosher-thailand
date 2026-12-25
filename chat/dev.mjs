// שרת מקומי לבדיקות: האתר ב-8788 והצ'אט באותה כתובת. בלי מפתח AI - תשובות מדומות מהמאגר, בלי עלות.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
import { chat, click } from './src/index.js'; import { env } from './test/env.mjs';
const real = globalThis.fetch, KEY = process.env.AI_API_KEY, e = env({ AI_API_KEY: KEY || 'mock', DAY_USD: process.env.DAY_USD || '0.5' }), DOCS = path.resolve(import.meta.dirname, '../docs');
if (!KEY) globalThis.fetch = async (u, o) => {
  await new Promise(r => setTimeout(r, 500)); const b = JSON.parse(o.body), m = b.messages.at(-1).content, q = m.split('USER MESSAGE\n')[1], ids = [...m.matchAll(/^\[([\w-]+)\] ([^|:\n]+)/gm)].map(x => x[1]);
  const he = /[א-ת]/.test(q), long = /ארוך|long/.test(q), offers = m.match(/o-transfer-[\w-]+/)?.[0] || 'o-esim';
  return Response.json({ stop_reason: 'end_turn', usage: { input_tokens: 3500, output_tokens: 250 }, content: [{ type: 'text', text: JSON.stringify({ scope: 'ok', topic: 'hotels', known: true, page: 1, cards: ids.slice(0, 3), offer: offers, ask: he ? ['כמה עולה מונית מהשדה?', 'מה עושים בערב?'] : ['How do we get there?'], trip: { ci: '2027-02-07', co: '2027-02-14', adults: 2 },
    say: he ? 'כמה אפשרויות קרובות, מהקרוב לרחוק. כדאי לאשר מראש מול המקום.\n- הראשון הכי קרוב\n- השני רגוע יותר' + (long ? '\nשורה ארוכה מאוד '.repeat(20) : '') + '\nתרצו מקום במרחק הליכה לשבת?' : 'A few options close by, nearest first. Would you like one within walking distance for Shabbat?' }) }] });
};
const ctx = { waitUntil() {} }, MT = { html: 'text/html; charset=utf-8', css: 'text/css', js: 'text/javascript', json: 'application/json', webp: 'image/webp', png: 'image/png', jpg: 'image/jpeg', svg: 'image/svg+xml', woff2: 'font/woff2' };
http.createServer(async (rq, rs) => {
  const u = new URL(rq.url, 'http://localhost:8788');
  if (rq.method === 'POST') { let b = ''; for await (const c of rq) b += c; const r = new Request(u, { method: 'POST', body: b, headers: { 'cf-connecting-ip': '1.1.1.1' } }), o = u.pathname === '/chat' ? await chat(r, e, ctx) : await click(r, e); rs.writeHead(o.status, { 'content-type': 'application/json' }); return rs.end(JSON.stringify(o.body)); }
  let f = path.join(DOCS, decodeURIComponent(u.pathname)); if (f.endsWith('/')) f += 'index.html'; if (!f.startsWith(DOCS) || !fs.existsSync(f)) { rs.writeHead(404); return rs.end(); }
  let t = fs.readFileSync(f); if (f.endsWith('.html')) t = t.toString().replace('"https://chat.kohsher.com"', '""').replace('"api": ""', '"api": "http://localhost:8788"');
  rs.writeHead(200, { 'content-type': MT[path.extname(f).slice(1)] || 'application/octet-stream' }); rs.end(t);
}).listen(8788, () => console.log('http://localhost:8788', KEY ? 'AI' : 'mock'));
