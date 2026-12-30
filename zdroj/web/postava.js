// 2D anatomická postava: stínování + mapa svalů se vybarví až v telefonu
import { SVALY } from '../data/svaly.mjs';
export const IDS = ['', 'bone', 'fascia', 'other', ...SVALY.map(s => s[0])];
const BYID = new Map(IDS.map((x, i) => [x, i])), cache = new Map();
const img = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(Error('obrázek ' + src)); i.src = src; });
const px = i => { const c = document.createElement('canvas'); c.width = i.naturalWidth; c.height = i.naturalHeight; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(i, 0, 0); const d = x.getImageData(0, 0, c.width, c.height).data; const o = new Uint8Array(d.length / 4); for (let k = 0; k < o.length; k++) o[k] = d[k * 4]; const w = c.width, h = c.height; c.width = c.height = 0; return { o, w, h }; };
export function nacti(sex, view, layer) {
  const k = `${sex}-${view}-${layer}`; if (cache.has(k)) return cache.get(k);
  const p = Promise.all([img(`img/telo/${k}.webp`), img(`img/telo/${k}-id.png`)]).then(([a, b]) => { const A = px(a), I = px(b); for (let i = 0; i < I.o.length; i++) I.o[i] = Math.round(I.o[i] / 4); return { w: I.w, h: I.h, a: A.o, id: I.o }; });
  p.catch(() => cache.delete(k)); cache.set(k, p); if (cache.size > 5) cache.delete(cache.keys().next().value); return p;
}
const NAT = [153, 43, 33], NEU = [118, 96, 90], BONE = [230, 217, 189], FAS = [219, 204, 184], IV = [237, 222, 194];
export const CERVENA = [226, 40, 30], ORANZOVA = [246, 146, 28];
// hl: Map id -> barva; klid: neutrální svaly; deep: hluboká vrstva pro prosvítání
export async function kresli(canvas, { sex, view, layer = 'sup', hl = new Map(), klid = false, krok = 1 }) {
  const tok = canvas._tok = (canvas._tok || 0) + 1, f = await nacti(sex, view, layer), H = new Map([...hl].map(([k, c]) => [BYID.get(k), c]));
  let deep = null; if (layer === 'sup' && hl.size) deep = await nacti(sex, view, 'deep').catch(() => null);
  if (canvas._tok !== tok) return null;
  const { w, h, a, id } = f, W = Math.floor(w / krok), Y = Math.floor(h / krok); canvas.width = W; canvas.height = Y; const x = canvas.getContext('2d'), im = x.createImageData(W, Y), d = im.data, w2 = w >> 1;
  const lut = IDS.map((n, i) => H.get(i) || (n === 'bone' ? BONE : n === 'fascia' || n === '' ? FAS : klid || n === 'other' && false ? NEU : NAT));
  // sval, který je v povrchové vrstvě skoro zakrytý, prosvítá šrafovaně
  const cnt = new Float64Array(IDS.length), cd = new Float64Array(IDS.length); if (deep) for (let i = 0; i < id.length; i += 7) { cnt[id[i]]++; cd[deep.id[i]]++; }
  const see = new Set(); for (const k of H.keys()) if (deep && cd[k] > 30 && cnt[k] < cd[k] * .35) see.add(k);
  for (let j = 0, q = 0; j < Y; j++) for (let i = 0; i < W; i++, q += 4) {
    const sx = i * krok, sy = j * krok, p = sy * w + sx, r = (h + (sy >> 1)) * w + (sx >> 1), al = a[r + w2]; if (al < 6) continue;
    const g = a[p] / 255 * 1.2, t = a[r] / 255, n = id[p]; let c = lut[n], hh = H.has(n), k = hh ? .35 * t : t; if (n < 3) k = 0;
    let R = c[0] + (IV[0] - c[0]) * k, G = c[1] + (IV[1] - c[1]) * k, B = c[2] + (IV[2] - c[2]) * k;
    if (!hh && see.size) { const m = deep.id[p]; if (see.has(m)) { const z = H.get(m), s = ((sx + sy) % 14) < 7 ? .82 : .5; R += (z[0] - R) * s; G += (z[1] - G) * s; B += (z[2] - B) * s; } }
    if (g < .8) { const v = g / .8; R *= v; G *= v; B *= v; } else { const v = (g - .8) * .9; R += (255 - R) * v; G += (255 - G) * v; B += (255 - B) * v; }
    d[q] = R; d[q + 1] = G; d[q + 2] = B; d[q + 3] = al;
  }
  x.putImageData(im, 0, 0); return f;
}
export function svalNa(f, u, v) { // nejbližší sval k místu dotyku
  const x0 = Math.round(u * f.w), y0 = Math.round(v * f.h);
  for (let r = 0; r < 26; r += 2) for (let k = 0; k < (r ? 16 : 1); k++) { const x = Math.round(x0 + r * Math.cos(k * .3927)), y = Math.round(y0 + r * Math.sin(k * .3927)); if (x < 0 || y < 0 || x >= f.w || y >= f.h) continue; const n = f.id[y * f.w + x]; if (n > 3) return IDS[n]; }
  return null;
}
