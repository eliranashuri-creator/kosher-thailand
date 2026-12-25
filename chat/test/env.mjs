import fs from 'node:fs';
import { DatabaseSync } from 'node:sqlite';
const DOCS = new URL('../../docs/assets/kb', import.meta.url).pathname;
export function d1() {
  const db = new DatabaseSync(':memory:'); db.exec(fs.readFileSync(new URL('../migrations/0001_init.sql', import.meta.url), 'utf8'));
  const conv = (s, a) => { // ?1 ?2 של D1
    if (!/\?\d/.test(s)) return [s, a]; const o = []; return [s.replace(/\?(\d)/g, (_, n) => { o.push(a[n - 1]); return '?'; }), o];
  };
  const st = (s, a = []) => { const [q, p] = conv(s, a); return { bind: (...x) => st(s, x), first: async () => db.prepare(q).get(...p) ?? null, all: async () => ({ results: db.prepare(q).all(...p) }), run: async () => db.prepare(q).run(...p) }; };
  return { raw: db, prepare: s => st(s), batch: async l => { for (const x of l) await x.run(); } };
}
export function env(over = {}) {
  return { DB: d1(), KB_BASE: DOCS, FETCH: async u => { const f = u.split('?')[0]; return { ok: fs.existsSync(f), status: 404, json: async () => JSON.parse(fs.readFileSync(f, 'utf8')) }; },
    STATE_SECRET: 'test-state', AI_API_KEY: 'test', DEV: '1', ORIGINS: 'https://kohsher.com', DAY_USD: '0.5', ...over };
}
export const ctx = { p: [], waitUntil(x) { this.p.push(x); } };
export function ai(fn) { // מודל מדומה
  const calls = [];
  globalThis.fetch = async (u, o) => { const b = JSON.parse(o.body); calls.push(b); const r = fn(b, calls.length);
    if (r instanceof Error) throw r; if (r.status) return new Response(JSON.stringify({ error: { type: 'x' } }), { status: r.status });
    return new Response(JSON.stringify({ stop_reason: 'end_turn', usage: { input_tokens: 3000, output_tokens: 200, cache_read_input_tokens: 1400 }, content: [{ type: 'text', text: JSON.stringify({ scope: 'ok', topic: 'food', known: true, say: 'תשובה', page: 1, cards: [], offer: '', ask: [], trip: { ci: '', co: '', adults: 0 }, ...r }) }] })); };
  return calls;
}
export const req = (b, h = {}) => new Request('https://chat.kohsher.com/chat', { method: 'POST', headers: { origin: 'https://kohsher.com', 'cf-connecting-ip': '1.2.3.4', ...h }, body: JSON.stringify({ lang: 'he', path: '/', vid: 'abcdefgh12', ...b }) });
