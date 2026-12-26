// Bryły do modeli gry (Roblox). Te same kształty co w pokazie, ale z ustawianą gęstością: „pokaz” (otwieranie, bohater) i „armia” (tłum).
import * as T from '../pokaz/toys.js';
export const { THREE, RAD, clamp, mix, roundPoly, RIG, COATS, Kit } = T;
export const { sin, cos, PI, abs } = Math;
let J = 1;
export const jakosc = q => { J = q; };
export const malo = () => J < .6;                       // tłum: mniej drobiazgów
const n0 = (n, m) => Math.max(m, Math.round(n * J));
let ziarno = 7;
export const los0 = z => { ziarno = z; };               // te same „losowe” miejsca przy każdym eksporcie
export const rnd = (a = 1, b) => { ziarno = (ziarno * 16807) % 2147483647; const r = ziarno / 2147483647; return b === undefined ? r * a : a + r * (b - a); };
export const pick = a => a[Math.floor(rnd() * a.length)];

const strip = g => { for (const a of Object.keys(g.attributes)) if (a !== 'position' && a !== 'normal') g.deleteAttribute(a); return g; };
export const box = T.box;
export const rbox = (w, h, d, r = .1, s = 2) => J < .6 && r < .15 ? T.box(w, h, d) : T.rbox(w, h, d, r, J < .6 ? 1 : Math.min(s, J > .9 ? 3 : 2));
export const ball = (w, h = w, d = w, n = 14) => T.ball(w, h, d, n0(Math.min(n, 18), 5));
export const cyl = (a, b, h, n = 22, open = false) => T.cyl(a, b, h, n < 8 ? n : n0(n, 7), open);
export const cap = (r, l, n = 10) => strip(new THREE.CapsuleGeometry(r, l, J < .6 ? 2 : 4, n0(n, 6)));
export const tor = (R, r, n = 26, m = 8, arc = PI * 2) => T.tor(R, r, n0(n, 9), n0(m, 4), arc);
export const lathe = (p, n = 24) => T.lathe(p, n < 8 ? n : n0(n, 9));
export function slab(s, d, b = .05, seg = 5) {
  const g = strip(new THREE.ExtrudeGeometry(s, { depth: Math.max(.001, d - 2 * b), bevelEnabled: b > 0, bevelThickness: b, bevelSize: b, bevelOffset: -b, bevelSegments: J < .6 ? 1 : b > .1 ? 3 : 2, curveSegments: J < .6 ? 1 : Math.min(seg, 8) }));
  g.translate(0, 0, -(d - 2 * b) / 2); return g;
}
export const tri = (w, h, d, r = .1, b = .05) => slab(roundPoly([[-w / 2, 0], [w / 2, 0], [0, h]], r), d, b);
export const poly = (P, d, r = .06, b = .04) => slab(roundPoly(P, r), d, b);
export function star(n, R, r2, d, r = .05, b = .03) {
  const P = []; for (let i = 0; i < n * 2; i++) { const a = PI / 2 + i * PI / n, q = i % 2 ? r2 : R; P.push([cos(a) * q, sin(a) * q]); }
  return slab(roundPoly(P, r), d, b, 3);
}
export function arch(w, h, y = 0) { const s = new THREE.Shape(), r = w / 2; s.moveTo(-r, y); s.lineTo(r, y); s.lineTo(r, y + h - r); s.absarc(0, y + h - r, r, 0, PI, false); s.lineTo(-r, y); return s; }

export const G = { mat: 'gloss', g: .12 }, M = { mat: 'metal', g: .08 }, L = { mat: 'glow', g: 0 }, K0 = { mat: 'matt', g: .15 };
const V1 = new THREE.Vector3(), V2 = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0), Q1 = new THREE.Quaternion(), E1 = new THREE.Euler();
// obrót, który ustawia oś Y bryły wzdłuż odcinka a → b
export function wzdluz(a, b) {
  V1.fromArray(a); V2.fromArray(b); const d = V2.clone().sub(V1), l = d.length(); E1.setFromQuaternion(Q1.setFromUnitVectors(UP, d.normalize()));
  return { x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2, z: (a[2] + b[2]) / 2, l, rx: E1.x / RAD, ry: E1.y / RAD, rz: E1.z / RAD };
}
// walec (albo kapsułka) od punktu a do b
export function belka(k, bone, a, b, r1, r2, c, o = {}, n = 14) { const w = wzdluz(a, b); k.add(bone, o.kapsula ? cap(r1, w.l, n) : cyl(r2, r1, w.l, n), c, w.x, w.y, w.z, { ...o, rx: w.rx, ry: w.ry, rz: w.rz }); return k; }
// rura z odcinków, kolory na zmianę
export function rura(k, bone, P, R, C, o = {}, n = 16) { for (let i = 0; i < P.length - 1; i++) { belka(k, bone, P[i], P[i + 1], R[i] * 1.02, R[i + 1] * 1.02, C[i % C.length], o, n); if (!malo() || i % 2) k.add(bone, ball(R[i + 1] * (C.length > 1 ? 1.9 : 2.03)), C[i % C.length], ...P[i + 1], o); } return k; }

/* ------------------------------------------------------------------ ciało kota */
const EAR = '#F0908A', NOSE = '#F2728C', INK = '#1E1720';
export function cialo(k, c, o = {}) {
  const m = malo(), F = c.fur, D = c.dark, W = c.light;
  k.add('Head', rbox(1.7, 1.5, 1.5, .27, 3), F, 0, .75, 0);
  if (!c.gladki) k.add('Head', ball(1.26, .72, .2), W, 0, .39, .72, { g: .05 });
  if (c.tabby) for (const [x, l] of [[0, .38], [-.28, .27], [.28, .27]]) { k.add('Head', rbox(.15, l, .1, .05), D, x, 1.46 - l / 2, .715).add('Head', rbox(.15, .1, .95, .05), D, x, 1.47, -.02); if (!m) k.add('Head', rbox(.15, l + .1, .1, .05), D, x, 1.4 - l / 2, -.715); }
  if (c.patch) { k.add('Head', ball(.86, .8, .2), D, -.44, 1.1, .7, { g: 0 }).add('Head', ball(.9, .7, .8), '#4A414C', .5, 1.25, -.3, { g: 0 }); if (!m) k.add('UpperTorso', ball(.7, .6, .2), D, .38, .6, .44, { g: 0 }); }
  for (const s of [1, -1]) {
    const e = s > 0 ? 'LeftEar' : 'RightEar';
    k.add(e, tri(.84, .92, .44, .16, .13), F, s * .02, -.1, -.04, { rz: -s * 22 }).add(e, tri(.44, .52, .08, .1, .02), c.ucho || EAR, s * .05, .05, .175, { rz: -s * 22, g: 0 });
    if (!m && c.tabby) for (const [y, l] of [[.98, .42], [.72, .52], [.46, .36]]) k.add('Head', rbox(.08, .13, l, .04), D, s * .84, y, -.34);
    if (!c.gladki) k.add('Head', ball(.27, .15, .06, 8), '#F59A94', s * .6, .53, .735, { g: 0 });
    if (!m && !c.gladki) for (const [y, a] of [[.52, 7], [.37, -8]]) k.add('Head', box(.52, .03, .03), INK, s * .98, y, .68, { rz: s * a, g: 0 });
  }
  k.add('Head', m ? box(.2, .12, .1) : tri(.23, .16, .1, .05, .03), c.nos || NOSE, 0, m ? .63 : .7, .83, { rz: 180, mat: 'gloss' });
  if (!m) for (const s of [1, -1]) k.add('Head', tor(.088, .021, 10, 6, PI), c.gladki ? c.dark : INK, s * .088, .47, .815, { rz: 180, g: 0 });
  k.add('UpperTorso', rbox(1.3, 1.16, 1, .38, 3), F, 0, .34, 0).add('LowerTorso', rbox(1.44, .74, 1.12, .34, 3), F, 0, .15, 0);
  if (!c.gladki) { k.add('UpperTorso', ball(.92, 1, .22), W, 0, .2, .44, { g: .05 }); if (!m) k.add('LowerTorso', ball(.86, .5, .2), W, 0, .2, .495, { g: .05 }); }
  if (c.tabby) for (const y of m ? [.5] : [.62, .36]) for (const s of [1, -1]) k.add('UpperTorso', rbox(.1, .12, .56, .05), D, s * .67, y, -.12);
  for (const s of [1, -1]) {
    const n = s > 0 ? 'Left' : 'Right';
    k.add(n + 'UpperArm', cap(.215, .24, 12), F, 0, -.08, 0, { g: .06 }).add(n + 'LowerArm', cap(.205, .22, 12), F, 0, -.16, 0, { g: .06 });
    if (c.tabby) k.add(n + 'LowerArm', cyl(.225, .225, .09, 14), D, 0, -.1, 0);
    k.add(n + 'Hand', rbox(.5, .44, .52, .19), c.paw, 0, -.16, .01);
    k.add(n + 'UpperLeg', rbox(.54, .46, .56, .18), F, 0, -.12, 0).add(n + 'LowerLeg', m ? box(.46, .4, .46) : rbox(.46, .4, .46, .13), F, 0, -.12, 0);
    k.add(n + 'Foot', rbox(.56, .28, .88, .15), c.paw, 0, -.04, .15);
    if (!m) for (const x of [-.1, .1]) k.add(n + 'Foot', box(.03, .12, .04), D, x, -.03, .59, { g: 0 });
  }
  k.add('Tail', cap(.15, .7, 9), F, .32, -.03, -.27, { rx: -90, rz: -50 }).add('TailTip', cap(.15, .8, 9), F, .12, .42, 0, { rz: -16 }).add('TailTip', cap(.165, .16, 9), c.tip, .26, .92, 0, { rz: -16 });
  if (c.tabby) for (const y of [.18, .46]) k.add('TailTip', cyl(.17, .17, .1, 10), D, .05 + y * .29, y, 0, { rz: -16 });
}
// oczy: w pokazie osobne części (mrugają), w tłumie część głowy
export function oczy(k, o = {}) {
  const { kolor = INK, z = .755, mat = 'gloss', r = 1, blik = true } = o;
  for (const s of [1, -1]) { const b = malo() ? 'Head' : s > 0 ? 'OkoL' : 'OkoP', x = malo() ? s * .42 : 0, y = malo() ? .9 : 0, q = malo() ? z : 0;
    k.add(b, ball(.38 * r, .5 * r, .14), kolor, x, y, q, { mat, g: 0 }); if (blik) { k.add(b, malo() ? box(.12, .14, .05) : ball(.13, .16, .05, 8), '#ffffff', x - .055, y + .1, q + .065, L); if (!malo()) k.add(b, ball(.065, .08, .04, 6), '#ffffff', x + .07, y - .09, q + .065, L); } }
}
export const FUTRA = { ...COATS,
  lava: { fur: '#54434B', dark: '#33262D', light: '#7A5F66', paw: '#33262D', tip: '#FF7A1E' },
  ghost: { fur: '#DDF6FF', dark: '#A9DCF2', light: '#FFFFFF', paw: '#DDF6FF', tip: '#A9DCF2', ucho: '#9FD8F0', nos: '#7CC4E4' },
  dragon: { fur: '#E5493A', dark: '#A92A2C', light: '#FFE1A0', paw: '#E5493A', tip: '#A92A2C', ucho: '#FFB24A' },
  galaxy: { fur: '#33207A', dark: '#1C1148', light: '#5A35B0', paw: '#3E2A92', tip: '#7CE0FF', ucho: '#FF7AC8', nos: '#7CE0FF', gladki: 1 },
  void: { fur: '#08060C', dark: '#000000', light: '#08060C', paw: '#08060C', tip: '#08060C', ucho: '#160E1E', nos: '#08060C', gladki: 1 },
  ninja: { fur: '#2C2E44', dark: '#1D1E2E', light: '#3A3D5A', paw: '#F28A2E', tip: '#F28A2E', gladki: 1, ucho: '#F0908A' },
  kaktus: { fur: '#4FB35A', dark: '#2F8743', light: '#7BD07C', paw: '#4FB35A', tip: '#FF7AB0', gladki: 1 },
  dysko: { fur: '#FFFAF1', dark: '#E8DCC8', light: '#FFFFFF', paw: '#FFFAF1', tip: '#FF4F93' },
};
