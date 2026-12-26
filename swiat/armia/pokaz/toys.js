// Klocki: bryły o miękkich krawędziach, materiały, kot (nasze proporcje i nasz szkielet, nowy wygląd) i odtwarzanie klipów.
import * as THREE from './three.module.min.js';
export { THREE };
export const RAD = Math.PI / 180;
export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const mix = (a, b, t) => a + (b - a) * t;
export const rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
export const pick = a => a[Math.floor(Math.random() * a.length)];

/* ------------------------------------------------------------------ bryły */
const strip = g => { for (const a of Object.keys(g.attributes)) if (a !== 'position' && a !== 'normal') g.deleteAttribute(a); return g; };
export function rbox(w, h, d, r = .1, s = 2) {
  r = Math.min(r, w / 2, h / 2, d / 2);
  const n = s * 2 + 1, g = strip(new THREE.BoxGeometry(1, 1, 1, n, n, n)), e = .5 / n;
  const p = g.attributes.position, q = g.attributes.normal, u = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.sign(x), b = Math.sign(y), c = Math.sign(z);
    u.set(x - a * e, y - b * e, z - c * e).normalize();
    p.setXYZ(i, (w / 2 - r) * a + u.x * r, (h / 2 - r) * b + u.y * r, (d / 2 - r) * c + u.z * r);
    q.setXYZ(i, u.x, u.y, u.z);
  }
  return g;
}
export const box = (w, h, d) => strip(new THREE.BoxGeometry(w, h, d));
export const ball = (w, h = w, d = w, n = 14) => { const g = strip(new THREE.SphereGeometry(.5, n + 4, n)); g.scale(w, h, d); return g; };
export const cyl = (a, b, h, n = 22, open = false) => strip(new THREE.CylinderGeometry(a, b, h, n, 1, open));
export const cap = (r, l, n = 10) => strip(new THREE.CapsuleGeometry(r, l, 5, n));
export const tor = (R, r, n = 26, m = 8, arc = Math.PI * 2) => strip(new THREE.TorusGeometry(R, r, m, n, arc));
export const lathe = (pts, n = 24) => strip(new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p[0], p[1])), n));
export function roundPoly(P, r) {
  const s = new THREE.Shape(), n = P.length;
  P.forEach((p, i) => {
    const near = to => { const x = to[0] - p[0], y = to[1] - p[1], l = Math.hypot(x, y), k = Math.min(r, l / 2) / l; return [p[0] + x * k, p[1] + y * k]; };
    const u = near(P[(i + n - 1) % n]), v = near(P[(i + 1) % n]);
    i ? s.lineTo(u[0], u[1]) : s.moveTo(u[0], u[1]);
    s.quadraticCurveTo(p[0], p[1], v[0], v[1]);
  });
  s.closePath();
  return s;
}
export function slab(shape, d, b = .05, seg = 5) {
  const g = strip(new THREE.ExtrudeGeometry(shape, { depth: Math.max(.001, d - 2 * b), bevelEnabled: b > 0, bevelThickness: b, bevelSize: b, bevelOffset: -b, bevelSegments: b > .1 ? 4 : 2, curveSegments: seg }));
  g.translate(0, 0, -(d - 2 * b) / 2);
  return g;
}
export const tri = (w, h, d, r = .1, b = .05) => slab(roundPoly([[-w / 2, 0], [w / 2, 0], [0, h]], r), d, b);
export function star(n, R, r2, d, r = .05, b = .03) {
  const P = [];
  for (let i = 0; i < n * 2; i++) { const a = Math.PI / 2 + i * Math.PI / n, q = i % 2 ? r2 : R; P.push([Math.cos(a) * q, Math.sin(a) * q]); }
  return slab(roundPoly(P, r), d, b, 3);
}

/* ------------------------------------------------------------------ materiały */
const fuzz = (m, k) => {
  m.onBeforeCompile = s => {
    s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>',
      `float fz = pow(1. - saturate(dot(normal, normalize(vViewPosition))), 2.4);\n outgoingLight += diffuseColor.rgb * fz * ${k.toFixed(2)};\n#include <opaque_fragment>`);
  };
  return m;
};
export const MAT = {
  fur: fuzz(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .78, envMapIntensity: .75 }), .55),
  matt: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .9, envMapIntensity: .6 }),
  gloss: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .16, envMapIntensity: 1.15 }),
  metal: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .2, metalness: 1, envMapIntensity: 1.3 }),
  glow: new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false }),
};

/* ------------------------------------------------------------------ składanie części w jedną siatkę na kość */
const E = new THREE.Euler(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), S = new THREE.Vector3(), M3 = new THREE.Matrix3();
export function merge(list) {
  let nv = 0, ni = 0;
  for (const p of list) { const c = p.geo.attributes.position.count; nv += c; ni += p.geo.index ? p.geo.index.count : c; }
  const P = new Float32Array(nv * 3), N = new Float32Array(nv * 3), K = new Float32Array(nv * 3), I = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni);
  let v = 0, i = 0;
  for (const p of list) {
    const gp = p.geo.attributes.position, gn = p.geo.attributes.normal, c = p.c;
    p.geo.boundingBox || p.geo.computeBoundingBox();
    const y0 = p.geo.boundingBox.min.y, yh = p.geo.boundingBox.max.y - y0 || 1, flip = p.m.determinant() < 0;
    M3.getNormalMatrix(p.m);
    for (let k = 0; k < gp.count; k++) {
      V.fromBufferAttribute(gp, k);
      const f = 1 - p.g * (1 - (V.y - y0) / yh);
      V.applyMatrix4(p.m).toArray(P, (v + k) * 3);
      V.fromBufferAttribute(gn, k).applyMatrix3(M3).normalize().toArray(N, (v + k) * 3);
      K[(v + k) * 3] = c.r * f; K[(v + k) * 3 + 1] = c.g * f; K[(v + k) * 3 + 2] = c.b * f;
    }
    const n = p.geo.index ? p.geo.index.count : gp.count;
    for (let k = 0; k < n; k += 3) for (let j = 0; j < 3; j++) { const q = flip ? k + 2 - j : k + j; I[i++] = v + (p.geo.index ? p.geo.index.getX(q) : q); }
    v += gp.count;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(P, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(N, 3));
  g.setAttribute('color', new THREE.BufferAttribute(K, 3));
  g.setIndex(new THREE.BufferAttribute(I, 1));
  return g;
}
export class Kit {
  constructor() { this.parts = []; }
  // o: obrót rx ry rz w stopniach, s = skala (liczba albo [x,y,z]), mat, g = cień ku dołowi bryły
  add(bone, geo, color, x = 0, y = 0, z = 0, o = {}) {
    const s = o.s ?? 1;
    Q.setFromEuler(E.set((o.rx || 0) * RAD, (o.ry || 0) * RAD, (o.rz || 0) * RAD));
    Array.isArray(s) ? S.set(...s) : S.setScalar(s);
    const m = new THREE.Matrix4().compose(V.set(x, y, z), Q, S);
    this.parts.push({ bone, geo, c: new THREE.Color(color), m: o.in ? o.in.clone().multiply(m) : m, mat: o.mat || 'fur', g: o.g ?? .13 });
    return this;
  }
  drop(...bones) { this.parts = this.parts.filter(p => !bones.includes(p.bone)); return this; }
  mount(bones, mats = MAT, shadow = true) {
    const by = new Map(), out = [];
    for (const p of this.parts) { const k = p.bone + '|' + p.mat; by.has(k) || by.set(k, []); by.get(k).push(p); }
    for (const [k, l] of by) {
      const [b, m] = k.split('|'), mesh = new THREE.Mesh(merge(l), mats[m] || MAT[m]);
      mesh.castShadow = shadow && m !== 'glow'; mesh.receiveShadow = m !== 'glow';
      bones[b].add(mesh); out.push(mesh);
    }
    return out;
  }
  solid(mats) { const g = new THREE.Group(), b = new Proxy({}, { get: () => g }); this.mount(b, mats); return g; }
}

/* ------------------------------------------------------------------ szkielet naszego kota (stawy w studach, przód = +Z) */
export const RIG = {
  LowerTorso: ['', 0, .75, 0], UpperTorso: ['LowerTorso', 0, 1, 0], Head: ['UpperTorso', 0, 1.85, 0],
  LeftEar: ['Head', .6, 3.24, -.05], RightEar: ['Head', -.6, 3.24, -.05],
  LeftUpperArm: ['UpperTorso', .86, 1.71, 0], LeftLowerArm: ['LeftUpperArm', .86, 1.43, 0], LeftHand: ['LeftLowerArm', .86, 1.07, 0],
  RightUpperArm: ['UpperTorso', -.86, 1.71, 0], RightLowerArm: ['RightUpperArm', -.86, 1.43, 0], RightHand: ['RightLowerArm', -.86, 1.07, 0],
  LeftUpperLeg: ['LowerTorso', .3, .75, 0], LeftLowerLeg: ['LeftUpperLeg', .3, .45, 0], LeftFoot: ['LeftLowerLeg', .3, .18, 0],
  RightUpperLeg: ['LowerTorso', -.3, .75, 0], RightLowerLeg: ['RightUpperLeg', -.3, .45, 0], RightFoot: ['RightLowerLeg', -.3, .18, 0],
  Tail: ['LowerTorso', .1, .3, -.5], TailTip: ['Tail', .75, .24, -1.05],
};
export const COATS = {
  orange: { fur: '#F28A2E', dark: '#CF571A', light: '#FFDCAE', paw: '#F28A2E', tip: '#FFDCAE', tabby: 1 },
  grey: { fur: '#A9A6B3', dark: '#6E6A7B', light: '#F1ECEA', paw: '#F1ECEA', tip: '#6E6A7B', tabby: 1 },
  tux: { fur: '#3A3745', dark: '#23212B', light: '#FBF6EC', paw: '#FBF6EC', tip: '#FBF6EC' },
  cream: { fur: '#F4CF98', dark: '#D29A57', light: '#FFF4DF', paw: '#FFF4DF', tip: '#D29A57', tabby: 1 },
  calico: { fur: '#FFF6EA', dark: '#E88A3A', light: '#FFFFFF', paw: '#FFF6EA', tip: '#4A414C', patch: 1 },
  white: { fur: '#FFFAF1', dark: '#E3D7C8', light: '#FFFFFF', paw: '#FFFAF1', tip: '#FFFAF1' },
};
const EAR = '#F0908A', NOSE = '#F2728C', INK = '#1E1720';

// Części ciała. q = jakość zaokrągleń (0 = kot w tłumie)
export function body(k, c, q = 2, o = {}) {
  const B = (w, h, d, r, big) => q ? rbox(w, h, d, r, big ? q + 1 : q) : big ? rbox(w, h, d, r, 1) : box(w, h, d);
  const O = (w, h, d) => ball(w, h, d, q ? 14 : 6);
  const F = c.fur, D = c.dark, L = c.light;
  k.add('Head', B(1.7, 1.5, 1.5, .27, 1), F, 0, .75, 0);
  k.add('Head', O(1.26, .72, .2), L, 0, .39, .72, { g: .05 });
  if (c.tabby) for (const [x, l] of [[0, .38], [-.28, .27], [.28, .27]]) {
    k.add('Head', B(.15, l, .1, .05), D, x, 1.46 - l / 2, .715);
    if (q) k.add('Head', B(.15, .1, .95, .05), D, x, 1.47, -.02);
    if (q) k.add('Head', B(.15, l + .1, .1, .05), D, x, 1.4 - l / 2, -.715);
  }
  if (c.patch) {
    k.add('Head', O(.86, .8, .2), D, -.44, 1.1, .7, { g: 0 }).add('Head', O(.9, .7, .8), '#4A414C', .5, 1.25, -.3, { g: 0 });
    k.add('UpperTorso', O(.7, .6, .2), D, .38, .6, .44, { g: 0 });
  }
  for (const s of [1, -1]) {
    const e = s > 0 ? 'LeftEar' : 'RightEar';
    k.add(e, q ? tri(.84, .92, .44, .16, .13) : cyl(.02, .4, .84, 4), F, s * .02, q ? -.1 : .3, -.04, { rz: -s * 22, ry: q ? 0 : 45 });
    if (q) k.add(e, tri(.44, .52, .08, .1, .02), EAR, s * .05, .05, .175, { rz: -s * 22, g: 0 });
    if (q && c.tabby) for (const [y, l] of [[.98, .42], [.72, .52], [.46, .36]]) k.add('Head', B(.08, .13, l, .04), D, s * .84, y, -.34);
    k.add('Head', O(.27, .15, .06), '#F59A94', s * .6, .53, .735, { g: 0 });
    if (q) for (const [y, a] of [[.52, 7], [.37, -8]]) k.add('Head', B(.52, .028, .028, .01), INK, s * .98, y, .68, { rz: s * a, g: 0 });
  }
  k.add('Head', q ? tri(.23, .16, .1, .05, .03) : box(.18, .12, .1), NOSE, 0, q ? .7 : .62, .83, { rz: 180, mat: 'gloss' });
  if (q) for (const s of [1, -1]) k.add('Head', tor(.088, .021, 10, 6, Math.PI), INK, s * .088, .47, .815, { rz: 180, g: 0 });
  if (o.head) return;
  k.add('UpperTorso', B(1.3, 1.16, 1, .38, 1), F, 0, .34, 0);
  k.add('UpperTorso', O(.92, 1, .22), L, 0, .2, .44, { g: .05 });
  k.add('LowerTorso', B(1.44, .74, 1.12, .34, 1), F, 0, .15, 0);
  if (q) k.add('LowerTorso', O(.86, .5, .2), L, 0, .2, .495, { g: .05 });
  if (c.tabby && q) for (const y of [.62, .36]) for (const s of [1, -1]) k.add('UpperTorso', B(.1, .12, .56, .05), D, s * .67, y, -.12);
  for (const s of [1, -1]) {
    const n = s > 0 ? 'Left' : 'Right';
    k.add(n + 'UpperArm', q ? cap(.215, .24, 14) : cap(.225, .34, 7), F, 0, -.08, 0, { g: .06 });
    k.add(n + 'LowerArm', q ? cap(.205, .22, 14) : cap(.215, .32, 7), F, 0, -.16, 0, { g: .06 });
    if (c.tabby && q) k.add(n + 'LowerArm', tor(.2, .035, 18, 6), D, 0, -.1, 0, { rx: 90 });
    k.add(n + 'Hand', q ? B(.5, .44, .52, .19) : ball(.56, .52, .58, 7), c.paw, 0, -.16, .01);
    if (q) { k.add(n + 'Hand', O(.2, .16, .08), EAR, 0, -.2, -.25, { g: 0 }); }
    k.add(n + 'UpperLeg', q ? B(.54, .46, .56, .18) : cap(.28, .2, 7), F, 0, -.12, 0);
    k.add(n + 'LowerLeg', q ? B(.46, .4, .46, .13) : cap(.24, .2, 7), F, 0, -.12, 0);
    k.add(n + 'Foot', B(.56, .28, .88, .13), c.paw, 0, -.04, .15);
    if (q) for (const x of [-.1, .1]) k.add(n + 'Foot', B(.03, .12, .04, .01), D, x, -.03, .585, { g: 0 });
  }
  k.add('Tail', q ? cap(.15, .7) : box(.26, .95, .26), F, .32, -.03, -.27, { rx: -90, rz: -50 });
  k.add('TailTip', q ? cap(.15, .8) : box(.26, .9, .26), F, .12, .42, 0, { rz: -16 });
  k.add('TailTip', q ? cap(.165, .16) : box(.28, .34, .28), c.tip, .26, .92, 0, { rz: -16 });
  if (c.tabby && q) for (const y of [.18, .46]) k.add('TailTip', cyl(.17, .17, .1, 12), D, .05 + y * .29, y, 0, { rz: -16 });
}

/* ------------------------------------------------------------------ klipy (nasze dane ruchu, 30 klatek na sekundę) */
export function readClips(json) {
  const out = {};
  for (const n in json) {
    const j = json[n], nb = j.kosci.length, nf = j.k.length, P = new Float32Array(nf * nb * 3), R = new Float32Array(nf * nb * 4);
    j.k.forEach((f, fi) => {
      let i = 0;
      j.tryb.forEach((t, b) => {
        const a = fi * nb + b;
        if (t === 2) { P[a * 3] = -f[i]; P[a * 3 + 1] = f[i + 1]; P[a * 3 + 2] = -f[i + 2]; i += 3; }   // Roblox patrzy w -Z, my w +Z
        if (t) {
          V.set(-f[i], f[i + 1], -f[i + 2]); i += 3;
          const l = V.length();
          l > 1e-6 ? Q.setFromAxisAngle(V.divideScalar(l), l) : Q.identity();
        } else Q.identity();
        Q.toArray(R, a * 4);
      });
    });
    out[n] = { n, loop: j.petla, bones: j.kosci, nb, nf, len: (nf - 1) / 30, P, R };
  }
  return out;
}
const q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), qa = new THREE.Quaternion(), ea = new THREE.Euler();
export function sample(clip, t, put) {
  let f = clip.loop ? ((t % clip.len) + clip.len) % clip.len * 30 : clamp(t, 0, clip.len) * 30;
  const a = Math.min(Math.floor(f), clip.nf - 1), b = Math.min(a + 1, clip.nf - 1), w = f - a, n = clip.nb;
  for (let i = 0; i < n; i++) {
    const u = (a * n + i), v = (b * n + i);
    q1.fromArray(clip.R, u * 4).slerp(q2.fromArray(clip.R, v * 4), w);
    put(clip.bones[i], mix(clip.P[u * 3], clip.P[v * 3], w), mix(clip.P[u * 3 + 1], clip.P[v * 3 + 1], w), mix(clip.P[u * 3 + 2], clip.P[v * 3 + 2], w), q1);
  }
}

/* ------------------------------------------------------------------ kot */
export class Cat {
  constructor(clips, o = {}) {
    this.clips = clips; this.o = o;
    this.root = new THREE.Group(); this.mid = new THREE.Group(); this.root.add(this.mid);
    this.bones = {}; this.rest = {}; this.add = {}; this.pos = {}; this.quat = {}; this.from = {};
    for (const n in RIG) {
      const [p, x, y, z] = RIG[n], b = this.bones[n] = new THREE.Group(), r = p ? RIG[p] : [0, 0, 0, 0];
      this.rest[n] = new THREE.Vector3(x - r[1], y - r[2], z - r[3]);
      b.position.copy(this.rest[n]);
      (p ? this.bones[p] : this.mid).add(b);
      this.pos[n] = new THREE.Vector3(); this.quat[n] = new THREE.Quaternion(); this.add[n] = [0, 0, 0];
      this.from[n] = [new THREE.Vector3(), new THREE.Quaternion()];
    }
    const c = COATS[o.coat] || o.coat || COATS.orange, k = new Kit();
    body(k, c, o.q ?? 2, { head: o.onlyHead });
    o.dress?.(k, this, c);
    this.meshes = k.mount(this.bones, o.mats);
    this.face(c, o);
    this.t = rnd(9); this.clip = null; this.ct = 0; this.speed = 1; this.w = 1; this.fd = .15;
    this.blinkAt = this.t + rnd(1, 3); this.sq = 0; this.sqv = 0; this.lag = 0; this.lagv = 0; this.py = 0; this.vy = 0;
    this.mood = { lid: 0, wide: 1, open: 0, happy: 0, angry: 0 };
    this.lookX = 0; this.lookY = 0;
  }
  face(c, o) {
    const h = this.bones.Head, eye = o.eye || INK;
    this.eyes = [];
    if (o.noEyes) return;
    for (const s of [1, -1]) {
      const g = new THREE.Group(); g.position.set(s * .42, .9, .755); h.add(g);
      const k = new Kit().add('e', ball(.38, .5, .14), eye, 0, 0, 0, { mat: o.eyeMat || 'gloss', g: 0 });
      const open = new THREE.Group(); k.mount({ e: open }); g.add(open);
      const gl = new Kit().add('e', ball(.13, .16, .05), '#ffffff', -.055, .1, .065, { mat: 'glow', g: 0 }).add('e', ball(.065, .08, .04), '#ffffff', .07, -.09, .065, { mat: 'glow', g: 0 }).solid();
      o.eye ? 0 : open.add(gl);
      const hap = new Kit().add('e', tor(.17, .045, 12, 6, Math.PI), INK, 0, -.05, .03, { g: 0 }).solid(); hap.visible = false; g.add(hap);
      const lid = new Kit().add('e', rbox(.56, .2, .16, .07), c.fur, 0, .3, .035).solid(); lid.visible = false; g.add(lid);
      this.eyes.push({ g, open, gl, hap, lid, s });
    }
    this.mouth = new Kit().add('m', ball(.36, .34, .1), '#7A1F33', 0, 0, 0, { g: 0 }).add('m', ball(.22, .14, .08), '#FF8D9B', 0, -.08, .03, { g: 0 }).solid();
    this.mouth.position.set(0, .36, .8); this.mouth.scale.setScalar(.001); h.add(this.mouth);
  }
  play(n, o = {}) {
    const c = this.clips[n]; if (!c) return this;
    this.speed = o.speed ?? 1;
    if (this.clip === c && c.loop && !o.restart) return this;
    for (const b in this.bones) { this.from[b][0].copy(this.pos[b]); this.from[b][1].copy(this.quat[b]); }
    this.clip = c; this.ct = o.at ?? 0; this.w = o.fade === 0 ? 1 : 0; this.fd = o.fade ?? .15;
    return this;
  }
  bump(v) { this.sqv += v; }             // sprężyna całego ciała: + rozciąga, - zgniata
  update(dt) {
    this.t += dt; this.ct += dt * this.speed; this.w = Math.min(1, this.w + dt / Math.max(.001, this.fd));
    for (const b in this.bones) { this.pos[b].set(0, 0, 0); this.quat[b].identity(); }
    if (this.clip) sample(this.clip, this.ct, (b, x, y, z, q) => { if (this.pos[b]) { this.pos[b].set(x, y, z); this.quat[b].copy(q); } });
    const w = this.w * this.w * (3 - 2 * this.w);
    // ogon i uszy gonią ruch ciała
    const y = this.root.position.y, vy = (y - this.py) / Math.max(dt, .001); this.py = y;
    const acc = clamp((vy - this.vy) * .02, -1, 1); this.vy = vy;
    this.lagv += (-this.lag * 120 - this.lagv * 9) * dt - acc * 2.2; this.lag = clamp(this.lag + this.lagv * dt, -.8, .8);
    for (const b in this.bones) {
      const p = this.pos[b], q = this.quat[b], a = this.add[b];
      if (this.w < 1) { p.lerpVectors(this.from[b][0], p, w); q.copy(q1.copy(this.from[b][1]).slerp(q2.copy(q), w)); }
      let [x, yy, z] = a;
      if (b === 'Tail') { z += Math.sin(this.t * 2.1) * .12; x += this.lag * .7; }
      if (b === 'TailTip') { z += Math.sin(this.t * 2.1 - .8) * .22; x += this.lag; }
      if (b === 'LeftEar' || b === 'RightEar') { x += -this.lag * .9; const s = b === 'LeftEar' ? 1 : -1; z += -s * this.mood.angry * .5 + s * Math.max(0, Math.sin(this.t * .7 + s * 2) - .985) * 22 * .3; }
      const e = this.bones[b];
      e.position.copy(this.rest[b]).add(p);
      e.quaternion.copy(q);
      if (x || yy || z) e.quaternion.multiply(qa.setFromEuler(ea.set(x, yy, z)));
    }
    // zgniatanie i rozciąganie
    this.sqv += (-this.sq * 260 - this.sqv * 14) * dt; this.sq = clamp(this.sq + this.sqv * dt, -.45, .6);
    this.mid.scale.set(1 - this.sq * .5, 1 + this.sq, 1 - this.sq * .5);
    // oczy
    if (this.t > this.blinkAt) { this.blinkAt = this.t + rnd(1.6, 4.2); this.bl = .16; }
    this.bl = Math.max(0, (this.bl || 0) - dt);
    const m = this.mood, close = Math.max(m.lid, this.bl > 0 ? Math.sin(this.bl / .16 * Math.PI) : 0);
    for (const e of this.eyes) {
      const hap = m.happy > .5;
      e.hap.visible = hap; e.open.visible = !hap;
      e.open.scale.set(m.wide, Math.max(.08, m.wide * (1 - close)), 1);
      e.open.position.set(this.lookX * .06, this.lookY * .06, 0);
      e.lid.visible = m.angry > .05 && !hap; e.lid.rotation.z = -e.s * -.42 * m.angry; e.lid.position.y = .1 - .13 * m.angry;
    }
    if (this.mouth) this.mouth.scale.set(Math.max(.001, m.open * .9), Math.max(.001, m.open), Math.max(.001, m.open));
  }
}
