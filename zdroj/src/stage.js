import * as T from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { Solver, mix } from './solver.js';
import { ANIMS } from './anims.js';
import { RIGMAP } from './rigmap.js';
const cache = {}; // model se načítá jednou
function load(base, sex) { const f = sex === 'z' ? '-zena' : ''; return cache[sex] ||= (async () => { const [meta, g] = await Promise.all([fetch(base + `model/rig${f}.json`).then(r => { if (!r.ok) throw Error('rig'); return r.json(); }), new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(base + `model/telo${f}.glb`)]); return { meta, scene: g.scene }; })().catch(e => { delete cache[sex]; throw e; }); }
const MAT = {
  steel: { color: 0x9aa3ad, metalness: .65, roughness: .38 }, dark: { color: 0x2c323a, metalness: .3, roughness: .6 }, pad: { color: 0x39424e, metalness: 0, roughness: .85 },
  plate: { color: 0x1d2127, metalness: .15, roughness: .55 }, rope: { color: 0xc9cdd3, metalness: 0, roughness: .6 }, frame: { color: 0x59636f, metalness: .4, roughness: .5 }, band: { color: 0x27b0a0, metalness: 0, roughness: .7 }, wood: { color: 0x8d6b48, metalness: 0, roughness: .8 }, stack: { color: 0x434c57, metalness: .3, roughness: .5 } };
const UP = new T.Vector3(0, 1, 0), D = Math.PI / 180;
export async function createStage(canvas, base, sex = 'm') {
  const { meta, scene: body } = await load(base, sex);
  const r = new T.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: !!globalThis.__shot, powerPreference: 'high-performance' }); r.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); r.toneMapping = T.ACESFilmicToneMapping; r.toneMappingExposure = 1.25;
  const sc = new T.Scene(), cam = new T.PerspectiveCamera(26, 1, .1, 40), S = new Solver(meta), props = new T.Group(); sc.add(body, props);
  sc.add(new T.HemisphereLight(0xdfe8ff, 0x2a2420, 1.5)); const l1 = new T.DirectionalLight(0xfff3e6, 2.6); l1.position.set(2, 4, 3); const l2 = new T.DirectionalLight(0x9fc4ff, 1.6); l2.position.set(-3, 2, -3); const l3 = new T.DirectionalLight(0xffffff, .7); l3.position.set(-2.5, 1.2, 3); sc.add(l1, l2, l3);
  const grid = new T.Mesh(new T.CircleGeometry(1.9, 64), new T.ShaderMaterial({ transparent: true, depthWrite: false, vertexShader: 'varying vec2 u;void main(){u=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u;void main(){float d=length(u);gl_FragColor=vec4(.34,.40,.48,(1.-smoothstep(.15,1.,d))*.45);}' })); grid.rotation.x = -Math.PI / 2; grid.position.y = .001; sc.add(grid);
  const { width: w, height: h, cells, cellPixels: cp, rows, shadeMin } = meta.palette, data = new Uint8Array(w * h * 4), tex = new T.DataTexture(data, w, h, T.RGBAFormat); tex.colorSpace = T.SRGBColorSpace; tex.minFilter = tex.magFilter = T.LinearFilter; tex.flipY = false;
  const paint = (c, col) => { for (let y = 0; y < rows; y++) { const f = shadeMin * .8 + (1 - shadeMin * .8) * y / (rows - 1); for (let x = 0; x < cp; x++) { const i = (y * w + c * cp + x) * 4; data[i] = col[0] * f; data[i + 1] = col[1] * f; data[i + 2] = col[2] * f; data[i + 3] = 255; } } };
  const mat = new T.MeshStandardMaterial({ map: tex, roughness: .62, metalness: 0, side: T.DoubleSide }); const bones = {};
  body.traverse(o => { if (o.isBone) bones[o.name] = o; if (o.isMesh) { o.material = mat; o.frustumCulled = false; } });
  body.scale.setScalar(S.scale); const list = S.J.map(j => bones[j.name]); const root = list[0];
  const BASE = { muscles: [146, 116, 108], bones: [226, 214, 188], connective: [196, 184, 166], shell: [176, 158, 146] };
  function colour(pri, sec) {
    const P = new Set(pri), Z = new Set(sec), by = {}, red = [226, 32, 22], org = [246, 136, 20];
    for (const [id, cell, layer] of meta.structures) { const m = RIGMAP[id.replace(/_[rl]$/, '')]; const c = by[id] = P.has(m) ? red : Z.has(m) ? org : BASE[layer] || BASE.muscles; paint(cell, c); }
    for (const [cell, cov, deep] of meta.patches) { const c = deep.map(d => by[d]).find(c => c === red || c === org); paint(cell, by[cov] === red || by[cov] === org ? by[cov] : c || by[cov]); } tex.needsUpdate = true;
  }
  const mats = {}; const M = n => mats[n] ||= new T.MeshStandardMaterial(MAT[n] || MAT.steel);
  let dyn = [], anim = null, t = 0, playing = true, speed = 1, last = 0, raf = 0, dead = false, yaw = .6, pitch = .12, zoom = 1, box = null, dirty = true;
  const between = (m, a, b) => { const d = b.clone().sub(a), L = d.length() || 1e-4; m.position.copy(a).addScaledVector(d, .5); m.scale.set(1, L, 1); m.quaternion.setFromUnitVectors(UP, d.divideScalar(L)); };
  const cyl = (rad, mt, seg = 14) => { const m = new T.Mesh(new T.CylinderGeometry(rad, rad, 1, seg), M(mt)); props.add(m); return m; };
  const boxm = (size, mt) => { const m = new T.Mesh(new T.BoxGeometry(...size), M(mt)); props.add(m); return m; };
  const point = (e, k) => { if (Array.isArray(e)) return new T.Vector3(e[0] * k, e[1], e[2]); if (e === 'hand') return S.hand(k > 0 ? '_l' : '_r').p; if (e === 'mid') return S.hand('_l').p.add(S.hand('_r').p).multiplyScalar(.5); if (e === 'handL') return S.hand('_l').p; if (e === 'handR') return S.hand('_r').p; if (e === 'ankle') return S.at('foot' + (k > 0 ? '_l' : '_r')).clone(); return S.at(e).clone(); };
  function build(list) {
    for (const c of [...props.children]) { props.remove(c); c.traverse(o => o.geometry && o.geometry.dispose()); } dyn = [];
    for (const p of list || []) {
      const sides = p.one ? [p.one === 'r' ? -1 : 1] : [1, -1];
      if (p.t === 'box') { for (const k of (p.sym ? sides : [1])) { const m = boxm(p.size, p.m || 'pad'); m.position.set(p.at[0] * k, p.at[1], p.at[2]); const ro = p.rot || [0, 0, 0]; m.rotation.set(ro[0] * D, ro[1] * D * k, ro[2] * D * k); } }
      else if (p.t === 'cyl') { for (const k of (p.sym ? sides : [1])) { const m = cyl(p.r || .02, p.m || 'frame'); if (Array.isArray(p.a) && Array.isArray(p.b)) between(m, point(p.a, k), point(p.b, k)); else dyn.push(() => between(m, point(p.a, k), point(p.b, k))); } }
      else if (p.t === 'bar') {
        const m = cyl(.014, 'steel'), pl = []; for (const k of [1, -1]) for (const [rad, th] of (p.plates || [])) { const c = cyl(rad, 'plate', 32); c.userData = { k, th }; pl.push(c); }
        const ext = p.ext ?? .3; dyn.push(() => { let a = S.hand('_l').p, b = S.hand('_r').p; if (p.on) { const f = S.frameOf('chest'); a = f.p(new T.Vector3(.4, ...p.on)); b = f.p(new T.Vector3(-.4, ...p.on)); } const d = a.clone().sub(b).normalize(); const half = Math.max(a.distanceTo(b) / 2 + ext, p.min || 0), c = a.clone().add(b).multiplyScalar(.5); a = c.clone().addScaledVector(d, half); b = c.clone().addScaledVector(d, -half); between(m, a, b); let o = { 1: 0, '-1': 0 }; for (const x of pl) { const { k, th } = x.userData; const e = k > 0 ? a : b; const q = e.clone().addScaledVector(d, -k * (o[k] + th / 2 + .03)); between(x, q.clone().addScaledVector(d, -th / 2), q.clone().addScaledVector(d, th / 2)); o[k] += th + .004; } }); }
      else if (p.t === 'db') { for (const k of sides) { const m = cyl(.014, 'steel'), e1 = cyl(p.r || .055, 'plate', 6), e2 = cyl(p.r || .055, 'plate', 6); dyn.push(() => { const H = S.hand(k > 0 ? '_l' : '_r'); let c = H.p, ax = H.ax; if (p.mid) { c = point('mid', 1); ax = p.ax ? v3(p.ax) : ax; } const e = (a, b, m2) => between(m2, c.clone().addScaledVector(ax, a), c.clone().addScaledVector(ax, b)); e(-.08, .08, m); e(.06, .14, e1); e(-.06, -.14, e2); }); } }
      else if (p.t === 'kb') { for (const k of sides) { const b = new T.Mesh(new T.SphereGeometry(.088, 24, 16), M('plate')), hd = new T.Mesh(new T.TorusGeometry(.05, .014, 10, 24), M('steel')); props.add(b, hd); dyn.push(() => { const H = S.hand(k > 0 ? '_l' : '_r'), c = p.mid ? point('mid', 1) : H.p, dn = p.dir ? v3(p.dir) : new T.Vector3(0, -1, 0); if (p.along) { dn.copy(c).sub(p.mid ? S.at('forearm_l').clone().add(S.at('forearm_r')).multiplyScalar(.5) : S.at(k > 0 ? 'forearm_l' : 'forearm_r')).normalize(); } hd.position.copy(c).addScaledVector(dn, .03); b.position.copy(c).addScaledVector(dn, .15); hd.quaternion.setFromUnitVectors(UP, dn); }); } }
      else if (p.t === 'cable') { for (const k of (p.mid ? [1] : sides)) { const m = cyl(p.r || .005, p.m || 'rope', 6); dyn.push(() => between(m, point(p.from, k), point(p.to || (p.mid ? 'mid' : 'hand'), k))); } }
      else if (p.t === 'handle') { for (const k of sides) { const m = cyl(.015, 'steel'); dyn.push(() => { const H = S.hand(k > 0 ? '_l' : '_r'); between(m, H.p.clone().addScaledVector(H.ax, -.065), H.p.clone().addScaledVector(H.ax, .065)); }); } }
      else if (p.t === 'roll') { for (const k of sides) { const m = cyl(p.r || .05, 'pad', 20); dyn.push(() => { const j = p.j + (k > 0 ? '_l' : '_r'), i = S.ix.get(j), c = new T.Vector3(p.off[0] * k, p.off[1], p.off[2]).applyQuaternion(S.W[i]).add(S.P[i]); between(m, c.clone().add(new T.Vector3(-(p.len || .16) / 2, 0, 0)), c.clone().add(new T.Vector3((p.len || .16) / 2, 0, 0))); }); } }
      else if (p.t === 'plate') { const m = cyl(p.r || .16, 'plate', 32); dyn.push(() => { const c = point(p.at || 'mid', 1), a = v3(p.ax || [0, 0, 1]); if (p.off) c.add(v3(p.off)); between(m, c.clone().addScaledVector(a, -.02), c.clone().addScaledVector(a, .02)); }); }
      else if (p.t === 'sled') { const m = boxm(p.size, p.m || 'frame'); const ro = p.rot || [0, 0, 0]; m.rotation.set(ro[0] * D, 0, 0); dyn.push(() => { const c = S.at('foot_l').clone().add(S.at('foot_r')).multiplyScalar(.5); m.position.copy(c).add(v3(p.off || [0, 0, 0])); }); }
      else if (p.t === 'follow') { const m = boxm(p.size, p.m || 'pad'); dyn.push(() => { const i = S.ix.get(p.j); m.position.copy(v3(p.off)).applyQuaternion(S.W[i]).add(S.P[i]); m.quaternion.copy(S.W[i]); if (p.rot) m.quaternion.multiply(new T.Quaternion().setFromAxisAngle(new T.Vector3(1, 0, 0), p.rot * D)); }); }
    }
  }
  const v3 = a => new T.Vector3(...a);
  const norm = z => { const o = { ...z }; for (const l of ['arm', 'leg']) { const d = o[l] || (l === 'arm' ? { a: [4, 8, 0, 0], f: 10, s: -60 } : { t: [0, 3, 0], s: 0 }); o[l + '_l'] ||= d; o[l + '_r'] ||= d; delete o[l]; } return o; };
  const sort = z => ['arm_l', 'arm_r', 'leg_l', 'leg_r'].map(l => (l[0] === 'a' ? !!z[l].h : !!z[l].a) + (z[l].on || '')).join();
  function key(a, b, t) { // mezi různými typy zadání se prolínají hotové pózy
    if (t < .001 || t > .999 || sort(a) === sort(b)) return S.solve(t < .001 ? a : t > .999 ? b : mix(a, b, t));
    S.solve(a); const q = S.q.map(x => x.clone()), p = S.rootPos.clone(); S.solve(b); S.q.forEach((x, i) => x.slerp(q[i], 1 - t)); S.rootPos.lerp(p, 1 - t); S.fk();
  }
  function pose(u) {
    const K = anim.k, n = K.length;
    if (n === 1) S.solve(K[0]); else if (anim.cycle) { const x = u * n, i = Math.floor(x) % n; const e = x - Math.floor(x); key(K[i], K[(i + 1) % n], (1 - Math.cos(e * Math.PI)) / 2); } else { const e = .5 - .5 * Math.cos(u * 2 * Math.PI), x = e * (n - 1), i = Math.min(n - 2, Math.floor(x)); key(K[i], K[i + 1], x - i); }
    S.J.forEach((j, i) => list[i] && list[i].quaternion.copy(S.q[i])); root.position.copy(S.rootPos).divideScalar(S.scale); for (const f of dyn) f();
  }
  function bounds() { const b = new T.Box3(); for (const u of [0, .25, .5]) { pose(u); for (const n of ['head', 'hand_l', 'hand_r', 'foot_l', 'foot_r', 'toes_l', 'toes_r', 'pelvis', 'shin_l', 'shin_r', 'forearm_l', 'forearm_r']) b.expandByPoint(S.at(n)); } b.expandByScalar(.13); if (anim.see) for (const p of anim.see) b.expandByPoint(v3(p)); return b; }
  function view() { const W = canvas.clientWidth || 300, H = canvas.clientHeight || 300; if (canvas.width !== Math.round(W * r.getPixelRatio()) || canvas.height !== Math.round(H * r.getPixelRatio())) r.setSize(W, H, false); cam.aspect = W / H; const c = box.getCenter(new T.Vector3()), s = box.getSize(new T.Vector3()); const hw = Math.abs(Math.cos(yaw)) * s.x / 2 + Math.abs(Math.sin(yaw)) * s.z / 2, hh = s.y / 2 + Math.sin(Math.abs(pitch)) * .25, f = Math.tan(cam.fov * D / 2), dist = Math.max(hh / f, hw / (f * cam.aspect)) * 1.02 / zoom + .25; cam.position.set(c.x + Math.sin(yaw) * Math.cos(pitch) * dist, Math.max(.05, c.y + Math.sin(pitch) * dist), c.z + Math.cos(yaw) * Math.cos(pitch) * dist); cam.lookAt(c); cam.updateProjectionMatrix(); }
  function frame(now) { if (dead) return; raf = requestAnimationFrame(frame); const dt = Math.min(.1, (now - last) / 1000); last = now; if (!anim || document.hidden || !canvas.clientWidth) return; if (playing) { t = (t + dt * speed / (anim.d || 3.4)) % 1; dirty = true; } if (dirty) { pose(t); view(); r.render(sc, cam); dirty = false; } }
  // otáčení a přiblížení prstem
  const pts = new Map(); let pd = 0;
  canvas.addEventListener('pointerdown', e => { pts.set(e.pointerId, [e.clientX, e.clientY]); canvas.setPointerCapture?.(e.pointerId); pd = 0; });
  canvas.addEventListener('pointermove', e => { const p = pts.get(e.pointerId); if (!p) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; pts.set(e.pointerId, [e.clientX, e.clientY]); if (pts.size === 1) { yaw -= dx * .01; pitch = Math.min(1.2, Math.max(-.1, pitch + dy * .006)); } else { const [a, b] = [...pts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pd) zoom = Math.min(4, Math.max(.7, zoom * d / pd)); pd = d; } dirty = true; });
  for (const n of ['pointerup', 'pointercancel']) canvas.addEventListener(n, e => { pts.delete(e.pointerId); pd = 0; });
  const ro = new ResizeObserver(() => { dirty = true; }); ro.observe(canvas);
  raf = requestAnimationFrame(frame);
  return {
    show(key, pri, sec) { const [n, ...a] = key; const f = ANIMS[n]; if (!f) throw Error('animace ' + n); anim = f(...a); anim.k = anim.k.map(norm); build(anim.props); colour(pri, sec); [yaw, pitch] = [(anim.cam?.[0] ?? 40) * D, (anim.cam?.[1] ?? 8) * D]; zoom = 1; t = 0; box = bounds(); grid.position.x = box.getCenter(new T.Vector3()).x; grid.position.z = box.getCenter(new T.Vector3()).z; dirty = true; },
    play(x) { playing = x; }, get playing() { return playing; }, speed(x) { speed = x; }, seek(u) { t = u; dirty = true; }, turn(d) { yaw = d * D; dirty = true; }, now(u) { t = u; pose(t); view(); r.render(sc, cam); }, solver: S,
    destroy() { dead = true; cancelAnimationFrame(raf); ro.disconnect(); for (const c of props.children) c.geometry?.dispose(); sc.remove(body); tex.dispose(); mat.dispose(); r.dispose(); r.forceContextLoss?.(); }
  };
}
