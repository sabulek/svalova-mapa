// Verze se mění s každým nahráním. Každý soubor je v cache pod svým otiskem, takže se stará verze nemůže namíchat s novou.
const VERZE = '__VERZE__', SOUB = __SOUBORY__, JADRO = __JADRO__, C = 'svalova-mapa', ZAKL = new URL('./', self.location).pathname;
const klic = p => ZAKL + p + '?h=' + SOUB[p];
async function vezmi(p) { const c = await caches.open(C), k = klic(p), m = await c.match(k); if (m) return m; const r = await fetch(k, { cache: 'no-cache' }); if (r.ok && r.status === 200) await c.put(k, r.clone()); return r; }
self.addEventListener('install', e => e.waitUntil((async () => { const a = [...JADRO]; await Promise.all(Array.from({ length: 6 }, async () => { while (a.length) { const r = await vezmi(a.shift()); if (!r.ok) throw Error('stahování ' + r.url); } })); await self.skipWaiting(); })()));
self.addEventListener('activate', e => e.waitUntil((async () => { const c = await caches.open(C), ok = new Set(Object.keys(SOUB).map(klic)); for (const r of await c.keys()) { const u = new URL(r.url); if (!ok.has(u.pathname + u.search)) await c.delete(r); } await self.clients.claim(); })()));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== self.location.origin || !u.pathname.startsWith(ZAKL)) return;
  let p = u.pathname.slice(ZAKL.length); if (e.request.mode === 'navigate' && (p === '' || !SOUB[p])) p = 'index.html'; if (!SOUB[p]) return;
  e.respondWith(vezmi(p).catch(() => new Response('', { status: 504 })));
});
let bezi = false; const posli = async o => { for (const k of await self.clients.matchAll()) k.postMessage(o); };
self.addEventListener('message', e => { if (!e.data || !('dopln' in e.data)) return; e.waitUntil((async () => {
  const c = await caches.open(C), mam = new Set((await c.keys()).map(r => { const u = new URL(r.url); return u.pathname + u.search; })), v = Object.keys(SOUB), ch = v.filter(p => !mam.has(klic(p))); let n = v.length - ch.length; await posli({ off: { n, z: v.length } }); if (!e.data.dopln || bezi) return; bezi = true;
  try { await Promise.all(Array.from({ length: 4 }, async () => { while (ch.length) { try { if ((await vezmi(ch.shift())).ok) n++; } catch { return; } if (n % 25 === 0) await posli({ off: { n, z: v.length } }); } })); } finally { bezi = false; } await posli({ off: { n, z: v.length } }); })()); });
