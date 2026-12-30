// Výpočet pózy kostry: přímé úhly (FK) i cíle rukou a nohou (IK).
import { Vector3 as V3, Quaternion as Q, Matrix4 } from 'three';
const R = Math.PI / 180, ID = new Q();
const v = a => new V3(a[0], a[1], a[2]);
const aa = (ax, d) => new Q().setFromAxisAngle(ax, d * R);
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
function basis(u, h) { const h1 = h.clone().addScaledVector(u, -h.dot(u)).normalize(); return new Q().setFromRotationMatrix(new Matrix4().makeBasis(u, h1, new V3().crossVectors(u, h1))); }

export class Solver {
  constructor(meta) {
    // ženské tělo se zvětší na stejnou výšku kyčlí, aby seděly pohyby i nářadí
    const hip = meta.joints.find(j => j.name === 'thigh_l').position[1], sc = this.scale = .811493 / hip, v = a => new V3(a[0] * sc, a[1] * sc, a[2] * sc), dv = a => new V3(a[0], a[1], a[2]);
    this.ix = new Map(meta.joints.map((j, i) => [j.name, i]));
    this.J = meta.joints.map(j => { const p = j.parent == null ? -1 : this.ix.get(j.parent); const pos = v(j.position); return { name: j.name, p, pos, off: p < 0 ? pos.clone() : pos.clone().sub(v(meta.joints[p].position)), dof: Object.fromEntries(Object.entries(j.dof).map(([k, a]) => [k, dv(a).normalize()])), ease: j.ease && { of: this.ix.get(j.ease.of), s: j.ease.share }, keeps: j.keeps === undefined ? -1 : this.ix.get(j.keeps) }; });
    this.dr = meta.drivers; this.palm = meta.palm;
    this.q = this.J.map(() => new Q()); this.W = this.J.map(() => new Q()); this.P = this.J.map(() => new V3());
    this.side = {};
    for (const [s, k] of [['_l', 1], ['_r', -1]]) {
      const g = n => this.ix.get(n + s), pos = n => this.J[g(n)].pos, m = a => new V3(a[0] * -k, a[1], a[2]);
      const S = this.side[s] = { k, ua: g('upper_arm'), fa: g('forearm'), ra: g('radius'), ha: g('hand'), th: g('thigh'), sh: g('shin'), fo: g('foot'), sc: g('scapula') };
      S.d1 = pos('forearm').clone().sub(pos('upper_arm')); S.d2 = pos('hand').clone().sub(pos('forearm')); S.hE = this.J[S.fa].dof.flexion;
      S.l1 = S.d1.length(); S.l2 = S.d2.length(); S.ub = basis(S.d1.clone().normalize(), S.hE).invert(); S.fb = basis(S.d2.clone().normalize(), S.hE).invert();
      S.t1 = pos('shin').clone().sub(pos('thigh')); S.t2 = pos('foot').clone().sub(pos('shin')); S.hK = this.J[S.sh].dof.flexion;
      S.m1 = S.t1.length(); S.m2 = S.t2.length(); S.tb = basis(S.t1.clone().normalize(), S.hK).invert(); S.sb = basis(S.t2.clone().normalize(), S.hK).invert();
      S.po = m(this.palm.offset).multiplyScalar(sc); S.thumb = m(this.palm.along).negate().normalize(); S.pn = m(this.palm.back).negate().normalize(); S.hb = basis(S.thumb, S.pn).invert();
      S.arm = S.d1.clone().normalize();
    }
  }
  set(name, ang) { const j = this.J[this.ix.get(name)], q = this.q[this.ix.get(name)].identity(); for (const k in j.dof) if (ang[k]) q.multiply(aa(j.dof[k], ang[k])); return q; }
  fk(from = 0) { for (let i = from; i < this.J.length; i++) { const j = this.J[i]; if (j.p < 0) { this.W[i].copy(this.q[i]); this.P[i].copy(this.rootPos); } else { this.W[i].copy(this.W[j.p]).multiply(this.q[i]); this.P[i].copy(j.off).applyQuaternion(this.W[j.p]).add(this.P[j.p]); } } }
  frameOf(on) { if (!on) return null; const i = this.ix.get({ chest: 'spine_05', pelvis: 'pelvis', head: 'head' }[on] || on); return { p: x => x.sub(this.J[i].pos).applyQuaternion(this.W[i]).add(this.P[i]), d: x => x.applyQuaternion(this.W[i]) }; }
  twoBone(a, target, pole, l1, l2, b1, b2) {
    const s = target.clone().sub(a); let d = s.length(); const mx = (l1 + l2) * .9985; s.divideScalar(d); d = clamp(d, Math.abs(l1 - l2) + .01, mx);
    const e = pole.clone().addScaledVector(s, -pole.dot(s)); if (e.lengthSq() < 1e-6) e.set(0, 0, 1).addScaledVector(s, -s.z); e.normalize();
    const c = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), sn = Math.sqrt(Math.max(0, 1 - c * c));
    const mid = a.clone().addScaledVector(s, l1 * c).addScaledVector(e, l1 * sn), end = a.clone().addScaledVector(s, d);
    const h = new V3().crossVectors(e, s).normalize();
    return { W1: basis(mid.clone().sub(a).normalize(), h).multiply(b1), W2: basis(end.clone().sub(mid).normalize(), h).multiply(b2) };
  }
  solve(z) {
    const q = this.q, ix = this.ix; for (const x of q) x.identity();
    const three = a => Array.isArray(a) ? a : [a || 0, 0, 0];
    const pr = three(z.pr), sp = three(z.sp), nk = three(z.nk);
    this.set('root', { flexion: pr[0], side_bend: pr[1], rotation: pr[2] });
    this.rootPos = v(z.p || [0, .9285, .037]).sub(this.J[ix.get('pelvis')].pos.clone().applyQuaternion(q[0]));
    for (const n of ['spine_01', 'spine_02', 'spine_03', 'spine_04', 'spine_05']) this.set(n, { flexion: sp[0] / 5, side_bend: sp[1] / 5, rotation: sp[2] / 5 });
    for (const n of ['neck_01', 'neck_02', 'head']) this.set(n, { flexion: nk[0] / 3, side_bend: nk[1] / 3, rotation: nk[2] / 3 });
    this.fk();
    for (const s of ['_l', '_r']) {
      const S = this.side[s], A = z['arm' + s] || z.arm || { a: [4, 8, 0, 0], f: 10, s: -60 }, L = z['leg' + s] || z.leg || {}, mir = a => new V3(a[0] * S.k, a[1], a[2]);
      // nohy
      const par = this.J[S.th].p;
      if (L.a) {
        const F = this.frameOf(L.on), t = mir(L.a), k = mir(L.k || [.12, 0, 1]); if (F) { F.p(t); F.d(k); }
        const r = this.twoBone(this.P[S.th], t, k, S.m1, S.m2, S.tb, S.sb);
        q[S.th].copy(this.W[par]).invert().multiply(r.W1); q[S.sh].copy(r.W1).invert().multiply(r.W2);
        const fw = aa(new V3(0, 1, 0), (L.fy ?? 8) * S.k).multiply(aa(new V3(1, 0, 0), L.fp || 0)); if (L.fr) fw.premultiply(aa(new V3(1, 0, 0), L.fr));
        if (L.fn) q[S.fo].identity(); else q[S.fo].copy(r.W2).invert().multiply(fw);
      } else {
        const t = L.t || [0, 3, 0]; this.set('thigh' + s, { flexion: t[0], abduction: t[1], rotation: t[2] }); this.set('shin' + s, { flexion: L.s || 0 }); this.set('foot' + s, { dorsiflexion: L.d || 0 });
      }
      if (L.toe) this.set('toes' + s, { extension: L.toe });
      // ramena a ruce
      const el = z.el || 0; this.set('shoulder' + s, { elevation: el }); this.set('scapula' + s, { protraction: z.pro || 0 });
      const g = A.g ?? 1, sg = this.ix.get('spine_05'); let wa = null, wh = null, wf = null;
      if (A.h) {
        const F = this.frameOf(A.on), t = mir(A.h), e = mir(A.e || [.5, -.5, -.6]), th = mir(A.th || [-1, 0, 0]), n = mir(A.n || [0, 0, 1]); if (F) { F.p(t); F.d(e); F.d(th); F.d(n); }
        th.normalize(); wh = basis(th, n).multiply(S.hb); t.sub(S.po.clone().applyQuaternion(wh));
        let sh = this.P[S.ua].clone();
        for (let i = 0; i < 5; i++) { const r = this.twoBone(sh, t, e, S.l1, S.l2, S.ub, S.fb); wa = r.W1; wf = r.W2; this.girdle(s, this.W[sg].clone().invert().multiply(wa)); sh = this.shoulderPos(s); }
      } else {
        const a = A.a, uj = this.J[S.ua].dof, loc = aa(uj.horizontal, a[3] || 0).multiply(aa(uj.flexion, a[0])).multiply(aa(uj.abduction, a[1])).multiply(aa(uj.rotation, a[2] || 0));
        wa = this.W[sg].clone().multiply(loc); this.girdle(s, loc); wf = wa.clone().multiply(aa(this.J[S.fa].dof.flexion, A.f || 0));
      }
      const Wsc = this.worldOf(S.sc); q[S.ua].copy(Wsc).invert().multiply(wa); q[S.fa].copy(wa).invert().multiply(wf);
      if (wh) {
        const rel = wf.clone().invert().multiply(wh), ax = this.J[S.ra].dof.supination, p = rel.x * ax.x + rel.y * ax.y + rel.z * ax.z; let ang = 2 * Math.atan2(p, rel.w) / R; ang = ((ang + 180) % 360 + 360) % 360 - 180; if (ang > 60) ang -= 360; ang = clamp(ang, -178, 14);
        const tw = aa(ax, ang); q[S.ra].copy(tw); const sw = tw.clone().invert().multiply(rel); if (sw.w < 0) sw.set(-sw.x, -sw.y, -sw.z, -sw.w); const a2 = 2 * Math.acos(clamp(sw.w, -1, 1)) / R, lim = A.wl || 60; q[S.ha].copy(a2 > lim ? ID.clone().slerp(sw, lim / a2) : sw);
      } else { this.set('radius' + s, { supination: A.s || 0 }); this.set('hand' + s, { flexion: (A.w || [0])[0], deviation: (A.w || [0, 0])[1] }); }
      for (const f of ['index', 'middle', 'ring', 'little']) { this.set(f + '_01' + s, { flexion: 8 + 60 * g }); this.set(f + '_02' + s, { flexion: 10 + 66 * g }); this.set(f + '_03' + s, { flexion: 5 + 38 * g }); }
      this.set('thumb_01' + s, { flexion: 18 * g, abduction: 30 * g, rotation: 20 * g }); this.set('thumb_02' + s, { flexion: 30 * g }); this.set('thumb_03' + s, { flexion: 35 * g });
    }
    for (const f of this.dr.follow) for (const [s, k] of [['_r', 1], ['_l', -1]]) {
      const j = ix.get(f.joint + s), l = ix.get(f.of + s), pt = new V3(f.point[0] * k, f.point[1], f.point[2]).multiplyScalar(this.scale), m = pt.clone();
      for (let i = l; i !== this.J[j].p; i = this.J[i].p) m.sub(this.J[i].pos).applyQuaternion(q[i]).add(this.J[i].pos);
      const o = this.J[j].pos; q[j].setFromUnitVectors(pt.sub(o).normalize(), m.sub(o).normalize());
    }
    this.J.forEach((j, i) => { if (j.ease) q[i].slerpQuaternions(ID, q[j.ease.of], j.ease.s); });
    this.fk();
    this.J.forEach((j, i) => { if (j.keeps >= 0) { q[i].copy(this.W[j.p]).invert().multiply(this.W[j.keeps]); } });
    this.fk(); return this;
  }
  girdle(s, loc) {
    const S = this.side[s], r = this.dr.shoulder_rhythm, f = d => clamp((d - r.from) * r.share, 0, r.limit), dir = S.arm.clone().applyQuaternion(loc);
    const t = f(Math.acos(clamp(S.arm.dot(dir), -1, 1)) / R) - 2 * f(Math.asin(clamp(-dir.z, 0, 1)) / R), el = (this._el = this.q[this.ix.get('shoulder' + s)]);
    this.set('girdle' + s, { lift: t * r.split['girdle.lift'] });
    const e = 2 * Math.atan2(new V3(el.x, el.y, el.z).length(), el.w) / R; this.set('acromion' + s, { level: -.85 * e, turn: t * r.split['acromion.turn'] });
  }
  chain(i) { const c = []; for (; i >= 0; i = this.J[i].p) c.unshift(i); return c; }
  worldOf(i) { const w = new Q(); for (const k of this.chain(i)) w.multiply(this.q[k]); return w; }
  shoulderPos(s) { const i = this.side[s].ua; const w = new Q(), p = this.rootPos.clone(); let first = true; for (const k of this.chain(i)) { if (!first) p.add(this.J[k].off.clone().applyQuaternion(w)); w.multiply(this.q[k]); first = false; } return p; }
  // střed sevřené dlaně a osa úchopu
  hand(s) { const S = this.side[s], w = this.W[S.ha]; return { p: S.po.clone().addScaledVector(S.pn, .012).applyQuaternion(w).add(this.P[S.ha]), ax: S.thumb.clone().applyQuaternion(w), n: S.pn.clone().applyQuaternion(w) }; }
  at(name) { return this.P[this.ix.get(name)]; }
}
export function mix(a, b, t) {
  if (typeof a === 'number' && typeof b === 'number') return a + (b - a) * t;
  if (Array.isArray(a) && Array.isArray(b)) return a.map((x, i) => mix(x, b[i] ?? x, t));
  if (a && b && typeof a === 'object' && typeof b === 'object') { const o = {}; for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) o[k] = k in a && k in b ? mix(a[k], b[k], t) : (k in a ? a[k] : b[k]); return o; }
  return t < .5 ? a : b;
}
