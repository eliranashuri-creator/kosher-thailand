// שליפה מהמאגר. הבחירה של יעד, נושא וקטעים נעשית כאן, בלי AI, כדי לשלוח למודל רק מה שצריך.
import { words, forms, plain, shard, PER } from './text.js';

const mem = new Map();
export function kbReader(base, fetcher = fetch) {
  async function raw(p, ttl) {
    const r = await fetcher(base + '/' + p, { cf: { cacheTtl: ttl, cacheEverything: true } });
    if (!r.ok) throw new Error('kb ' + r.status + ' ' + p);
    return r.json();
  }
  let ver;
  return {
    async version() { return ver ||= raw('v.json', 120); },
    async get(p) {
      const { v } = await this.version(), k = v + p;
      if (!mem.has(k)) { if (mem.size > 120) mem.clear(); mem.set(k, raw(p + '?v=' + v, 86400).catch(e => { mem.delete(k); throw e; })); }
      return mem.get(k);
    }
  };
}

const T = { // מילות מפתח לנושא, בשלוש השפות
  food: /כשר|אוכל|אוכלים|לאכול|מסעד|פיצ|בשרי|חלבי|מאפי|סושי|קפה|ארוחת (ערב|צהריים)|\b(kosher|food|eat|restaurant|meat|dairy|pizza|sushi|bakery|cafe|dinner|lunch)|\b(casher|cacher|manger|resto|viande|lacte|boulangerie)/,
  shops: /סופר|מינימרקט|חנות|מוצרים|קניות|מצרכים|\b(supermarket|minimarket|shop|grocery|products)|\b(supermarche|epicerie|magasin|produits)/,
  chabad: /חבד|בית כנסת|מניין|תפיל|מקווה|מקוה|שבת|קידוש|עירוב|נרות|\b(chabad|synagogue|minyan|prayer|mikve|mikvah|shabbat|shabbos|eruv)|\b(habad|priere|chabbat)/,
  hotel: /מלון|מלונות|לישון|לינה|ריזורט|חדר|וילה|בריכה|צק אין|\b(hotel|sleep|stay|resort|room|villa|pool|check in|accommodation)|\b(dormir|loger|hebergement|chambre|piscine)/,
  tour: /אטרקצי|לעשות|טיול|סיור|שייט|אי |איים|חוף|מפל|מקדש|שוק|פארק|פילים|שנורק|ילדים|מסלול|לראות|\b(attraction|to do|what to see|activit|sightsee|tour|trip|island|beach|waterfall|temple|market|park|elephant|snorkel|kids|itinerary|visit)|\b(faire|visiter|voir|activite|excursion|ile|plage|cascade|marche|enfants|itineraire)/,
  flight: /טיס|לטוס|\b(flight|fly|airline)|\b(vol|vols|avion)\b/,
  transfer: /שדה התעופה|מהשדה|לשדה|הסעה|מונית|להגיע|מגיעים|נתב|מעבורת|אוטובוס|רכבת|\b(airport|transfer|taxi|get to|get there|ferry|bus|train|grab)|\b(aeroport|transfert|navette|arriver|bac)/,
  car: /רכב|לשכור|השכרה|רישיון|לנהוג|נהיגה|\b(car|rent|license|licence|drive|driving)|\b(voiture|louer|location|permis|conduire)/,
  bike: /קטנוע|אופנוע|\b(scooter|motorbike|motorcycle)|\b(moto)/,
  esim: /סים|אינטרנט|גלישה|\b(e ?sim|sim card|internet|data|wifi)|\b(carte sim)/
};
export function topics(q) { const p = ' ' + plain(q) + ' '; return Object.keys(T).filter(k => T[k].test(p)); }

const ALIAS = { phuket: ['phuket', 'puket', 'פוקט', 'פוקאט', 'patong', 'פטונג', 'פאטונג'], 'koh-samui': ['סמוי', 'קוסמוי', 'samui', 'chaweng', 'צאוונג'], 'koh-phangan': ['פנגן', 'קופנגן', 'phangan', 'האד רין', 'haad rin'],
  'chiang-mai': ['ציאנג מאי', 'צאנג מאי', 'chiang mai', 'chiangmai'], bangkok: ['בנגקוק', 'בנקוק', 'bangkok', 'קאו סאן', 'khao san', 'khaosan', 'סוקומוויט', 'sukhumvit', 'סילום', 'silom'],
  krabi: ['קראבי', 'קרבי', 'krabi', 'אאו נאנג', 'ao nang', 'ריילי', 'railay'], pattaya: ['פטאיה', 'פאטיה', 'pattaya', 'גומטיין', 'jomtien'], pai: ['פאי', 'pai'] };
export function destsIn(q) {
  const p = ' ' + plain(q).replace(/[^א-תa-z0-9]+/g, ' ') + ' ';
  return Object.keys(ALIAS).filter(d => ALIAS[d].some(a => new RegExp('(^| )[והבלכמש]?[והבלכמש]?' + a + '( |$)').test(p)));
}

export async function search(kb, lang, q, { dest, n = 4, max = 3600, path } = {}) {
  const { n: order } = await kb.version(), ws = [...new Set(words(q))].slice(0, 24);
  if (!ws.length) return [];
  const [meta, ...hits] = await Promise.all([kb.get(lang + '/m.json'), ...ws.map(async w => {
    const fs = forms(w), sh = await Promise.all(fs.map(f => kb.get(`${lang}/i${shard(f)}.json`))), best = new Map();
    fs.forEach((f, k) => { const l = Object.hasOwn(sh[k], f) ? sh[k][f] : []; for (let i = 0; i < l.length; i += 2) best.set(l[i], Math.max(best.get(l[i]) || 0, l[i + 1])); });
    return best;
  })]);
  const N = meta.length, di = order.indexOf(dest), score = new Map();
  for (const m of hits) { const idf = Math.log(1 + N / (m.size + 1)); for (const [c, w] of m) score.set(c, (score.get(c) || 0) + idf * (w / (w + 1.5))); }
  for (const [c, s] of score) { const d = meta[c][0]; score.set(c, s * (dest ? (d === di ? 1.35 : d === -1 ? 1 : 0.35) : 1)); }
  const top = [...score].sort((a, b) => b[1] - a[1]).slice(0, 14), files = new Map();
  if (!top.length) return [];
  const floor = top[0][1] * 0.42, out = [], per = {}; let len = 0;
  for (const [c, s] of top) {
    if (s < floor || out.length >= n) break;
    const f = Math.floor(c / PER); if (!files.has(f)) files.set(f, await kb.get(`${lang}/c${f}.json`));
    const x = files.get(f)[c % PER], pg = x.u.split('#')[0];
    if ((per[pg] = (per[pg] || 0) + 1) > 2 || len + x.x.length > max) continue;
    len += x.x.length; out.push({ ...x, s });
  }
  return out;
}

// פריטים שהשם שלהם הוזכר בשאלה (מלון, אטרקציה, מסעדה). names = names.json
export function mentioned(names, q, dest) {
  const w = new Set(words(q).flatMap(forms)), res = [];
  for (const [id, d, , [nw, al]] of names) {
    if (dest && d !== dest) continue;
    const hit = nw.filter(f => f.split(' ').some(x => w.has(x))).length, ah = al.some(f => f.split(' ').some(x => w.has(x)));
    if (ah || (hit && hit / Math.min(nw.length, 3) > 0.33)) res.push([id, d, (ah ? 2 : 0) + hit + hit / (nw.length || 1)]);
  }
  return res.sort((a, b) => b[2] - a[2]).slice(0, 3);
}
