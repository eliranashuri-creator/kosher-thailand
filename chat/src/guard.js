// בדיקות על השאלה ועל התשובה. רצות בקוד, בלי AI.
export function clean(q) { // מה שנשמר בטבלת השאלות: בלי פרטים מזהים
  return String(q).replace(/[\w.+-]+@[\w-]+\.[\w.-]+/g, '[מייל]').replace(/https?:\/\/\S+/g, '[קישור]').replace(/\+?\d[\d\s().-]{6,}\d/g, m => /^\d{4}-\d\d-\d\d/.test(m) || /^\d{1,2}[./-]\d{1,2}[./-]\d{2,4}/.test(m) ? m : '[מספר]')
    .replace(/(קוראים לי|שמי|my name is|i am called|je m'appelle)\s+\S+(\s+\S+)?/gi, '$1 [שם]').slice(0, 400);
}
const digits = s => s.replace(/\D/g, '');
const MONEY = /(?:[₪฿$€]\s?\d[\d,.]*)|(?:\d[\d,.]*\s?(?:₪|฿|\$|€|THB|ILS|USD|EUR|baht|bahts|dollars?|euros?|shekels?|באט|בהט|שקל|שקלים|ש"ח|ש״ח|דולר|דולרים|יורו|אירו)(?![א-תa-z]))/gi;

export function fixText(s) {
  return String(s || '').replace(/[—–]/g, '-').replace(/\[([^\]]+)\]\((?:[^)]+)\)/g, '$1').replace(/https?:\/\/\S+|www\.\S+/g, '').replace(/[*_#`<>]/g, '').replace(/\[[acfhso]-[\w-]+\]/g, '')
    .replace(/!+/g, '.').replace(/ {2,}/g, ' ').replace(/ +([.,])/g, '$1').trim();
}
// מספרים רגישים חייבים להופיע בנתונים שנשלחו: מחירים, טלפונים ושעות
export function unsupported(say, data) {
  const bad = [], d = digits(data), nums = new Set((data.match(/\d[\d,.]*/g) || []).map(x => digits(x)));
  for (const m of say.match(MONEY) || []) if (!nums.has(digits(m))) bad.push(m);
  for (const m of say.match(/\+?\d[\d -]{7,}\d/g) || []) if (!/^\d{4}-\d\d/.test(m) && !d.includes(digits(m).replace(/^0/, ''))) bad.push(m);
  for (const m of say.match(/\b\d{1,2}:\d{2}\b/g) || []) if (!data.includes(m) && !data.includes(m.replace(/^0/, ''))) bad.push(m);
  return bad;
}
const ISO = /^\d{4}-\d\d-\d\d$/;
export function trip(t, today, old = {}) {
  const ok = x => typeof x === 'string' && ISO.test(x) && !isNaN(Date.parse(x)) && x >= today && Date.parse(x) - Date.parse(today) < 550 * 864e5;
  const out = { ...old };
  if (t && ok(t.ci) && ok(t.co) && t.co > t.ci && Date.parse(t.co) - Date.parse(t.ci) <= 60 * 864e5) { out.ci = t.ci; out.co = t.co; }
  if (t && Number.isInteger(+t.adults) && +t.adults >= 1 && +t.adults <= 6) out.ad = +t.adults;
  return out;
}
export const NO_OFFER = new Set(['kashrut', 'health_safety']);
