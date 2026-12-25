// מצב השיחה נשמר אצל הגולש, חתום. אי אפשר לשנות היסטוריה או מונים בלי שהחתימה תישבר.
const enc = new TextEncoder(), b64 = b => btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const key = s => crypto.subtle.importKey('raw', enc.encode(s), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign', 'verify']);
export async function mac(secret, text) { return b64(await crypto.subtle.sign('HMAC', await key(secret), enc.encode(text))); }
export async function seal(secret, o) { const p = b64(enc.encode(JSON.stringify(o)).buffer); return p + '.' + await mac(secret, p); }
export async function open(secret, s) {
  if (typeof s !== 'string' || s.length > 24000) return null;
  const [p, m] = s.split('.'); if (!p || !m) return null;
  const good = await mac(secret, p); if (good.length !== m.length) return null;
  let d = 0; for (let i = 0; i < good.length; i++) d |= good.charCodeAt(i) ^ m.charCodeAt(i);
  if (d) return null;
  try { return JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(p.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0)))); } catch { return null; }
}
