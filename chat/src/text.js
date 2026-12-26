// נרמול מילים לחיפוש. אותו קוד רץ בבניית המאגר ובשרת, כדי שהמילים יתאימו.
const STOP = new Set(('אחד אחת שניים שתיים שני שתי שלוש שלושה שלושת ארבע ארבעה ארבעת חמש חמישה שש שישה שבע שבעה שמונה עשר עשרה כמה הרבה קצת מאוד יום ימים שבוע שבועיים one two three four five six seven un deux trois quatre cinq jours semaine של על את זה עם או גם כל לא יש אין הוא היא הם אני אתם אנחנו מה מי איך איפה מתי למה כמה האם אם כי רק עוד יותר ' +
  'the a an of to in on for and or is are was be it this that with at by from i we you my our do does can what where when how which there have has ' +
  'le la les un une des du de et ou est sont a au aux en dans pour par sur avec ce cette ces je nous vous mon ma mes nos que qui quoi quel quelle quels quelles comment quand il elle y se').split(' '));
const PRE = /^[והבלכמש]{1,2}(?=[א-ת]{3,})/;
const SUF = /(יים|ים|ות|ית|יה|ה|ת|י)$/;

export function plain(s) {
  return String(s || '').normalize('NFD').replace(/[\u0300-\u036f\u0591-\u05c7]/g, '').normalize('NFC').toLowerCase()
    .replace(/(?<=[א-ת])['׳"״](?=[א-ת])/g, '').replace(/['’׳]/g, '');
}
function stem(w) {
  if (/^[א-ת]/.test(w)) { const x = w.replace(SUF, ''); return x.length >= 3 ? x : w; }
  if (/^[a-z]/.test(w) && w.length > 3) return w.replace(/(es|s|x)$/, '');
  return w;
}
// כל הצורות של מילה: כמו שהיא, ובלי אותיות שימוש
export function forms(w) {
  const out = [stem(w)];
  if (/^[א-ת]/.test(w)) { const p = w.replace(PRE, ''); if (p !== w) out.push(stem(p)); const p1 = w.slice(1); if (/^[והבלכמש]/.test(w) && p1.length >= 3) out.push(stem(p1)); }
  return [...new Set(out)];
}
export function words(s) {
  return (plain(s).match(/[a-z0-9]+|[א-ת]+/g) || []).filter(w => w.length > 1 && !STOP.has(w));
}

// המאגר מחולק לקבצים קטנים: אינדקס מילים ב-16 חלקים, וקטעי טקסט ב-20 בקובץ
export const SHARDS = 16, PER = 20;
export function shard(w) { let h = 0; for (let i = 0; i < w.length; i++) h = (h * 31 + w.charCodeAt(i)) >>> 0; return h % SHARDS; }

const COMMON = new Set(words('thailand thailande bridge תאילנד התאילנדי שעה זמן הליכה נסיעה סירה רכב לילה הלילה בוקר ערב ילדים hotel resort village samui phuket bangkok patong pattaya krabi chiang mai phangan pai koh tour island islands beach restaurant chabad house kosher temple park market day night big city trip from near old grand the ' +
  'קוסמוי פוקט בנגקוק פטאיה קראבי קופנגן פאי צאנג ציאנג מאי מסעדה מסעדת בית חבד חוף אי איי האי כשר כשרה מקדש פארק שוק סיור טיול יום לילה כנסת הכנסת גדול עיר העיר ישראלי ' +
  'restaurant plage ile iles temple marche parc excursion beth habad casher synagogue grande vieille ville').flatMap(forms));
// המילים שמזהות פריט, בלי מילים כלליות כמו "חוף" או "hotel"
export function nameWords(it) {
  const src = it.n + ' ' + (it.t === 'tour' && it.x2 ? it.x2.split('\n')[0] : '');
  return [words(src).map(w => forms(w)).filter(f => !f.some(x => COMMON.has(x))).map(f => f.join(' ')), (it.a || '') ? words(it.a).map(w => forms(w).join(' ')) : []];
}
