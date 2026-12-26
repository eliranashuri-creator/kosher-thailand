// בדיקות על השאלה ועל התשובה. רצות בקוד, בלי AI.
export function clean(q) { // מה שנשמר בטבלת השאלות: בלי פרטים מזהים
  return String(q).replace(/[\w.+-]+@[\w-]+\.[\w.-]+/g, '[מייל]').replace(/https?:\/\/\S+/g, '[קישור]').replace(/\+?\d[\d\s().-]{6,}\d/g, m => /^\d{4}-\d\d-\d\d/.test(m) || /^\d{1,2}[./-]\d{1,2}[./-]\d{2,4}/.test(m) ? m : '[מספר]')
    .replace(/(קוראים לי|שמי|my name is|i am called|je m'appelle)\s+\S+(\s+\S+)?/gi, '$1 [שם]').slice(0, 400);
}
// הכללה על כשרות ("כולן מהדרין") אסורה: הרמה וההשגחה שונות ממקום למקום ומופיעות בכל כרטיס
const ALL = '(?:כולן|כולם|כל ה(?:מסעדות|מקומות)|הכול|all(?: of them)?|every(?: one| place| restaurant)?|tous|toutes)', LEV = '(?:מהדרין|השגח|הכשר|כשר|mehadrin|supervis|certif|kosher|casher|surveill)';
const GEN = new RegExp(`(?<![א-תa-z])${ALL}(?![א-תa-z])[^.?]{0,60}?${LEV}`, 'i'), TAIL = new RegExp(`,\\s*(?:ו|and |et )?${ALL}(?![א-תa-z])[^,.?]{0,60}?${LEV}[^,.?]*`, 'gi');
export const cutKashrut = s => s.replace(TAIL, '');
export const kashrutAll = s => GEN.test(s);
const digits = s => s.replace(/\D/g, '');
const MONEY = /(?:[₪฿$€]\s?\d[\d,.]*)|(?:\d[\d,.]*\s?(?:₪|฿|\$|€|THB|ILS|USD|EUR|baht|bahts|dollars?|euros?|shekels?|באט|בהט|שקל|שקלים|ש"ח|ש״ח|דולר|דולרים|יורו|אירו)(?![א-תa-z]))/gi;

export function fixText(s) {
  return String(s || '').replace(/[—–]/g, '-').replace(/\[([^\]]+)\]\((?:[^)]+)\)/g, '$1').replace(/https?:\/\/\S+|www\.\S+/g, '').replace(/[*_#`<>]/g, '').replace(/\[[acfhso]-[\w-]+\]/g, '')
    .replace(/\b(20\d\d)-(\d\d)-(\d\d)\b/g, (_, y, m, d) => `${+d}.${+m}.${y}`).replace(/מקדש(י?) (ה?פילים)/g, (_, y, f) => 'מקלט' + y + ' ' + f).replace(/!+/g, '.').replace(/ {2,}/g, ' ').replace(/ +([.,])/g, '$1').trim();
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
  if (t && Array.isArray(t.kids) && t.kids.length) out.kids = t.kids.map(Number).filter(n => Number.isInteger(n) && n >= 0 && n <= 17).slice(0, 8);
  return out;
}
export const NO_OFFER = new Set(['kashrut', 'halacha', 'health_safety']);

// שאלה בהלכה: "מותר/אסור" יחד עם שבת, כשרות או תפילה
const PERM = /מותר|אסור|הלכ|allowed|permitted|halach|forbidden|permis|interdit|halakh/i, HOLY = /שבת|חשמל|מעלית|עירוב|טבילה|ברכ|בישול|תפיל|כשר|shabb|elevator|eruv|electric|kosher|chabbat|ascenseur|casher/i;
export const isHalacha = q => PERM.test(q) && HOLY.test(q);
export const isBooked = q => /(כבר|יש לנו)\s*(הזמנ|סגר|מלון)|הזמנו (כבר )?מלון|סגרנו מלון|already (booked|have a hotel)|we booked|d[ée]j[àa] r[ée]serv/i.test(q);
