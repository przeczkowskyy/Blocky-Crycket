// Drugi świat: ŁAZIENKA. Meble, ozdoby toru i graty. Każda rzecz to jedna bryła „Rzecz”. Przód = +Z.
import { THREE, RAD, clamp, mix, los0, sin, cos, PI, abs, Kit, rnd, pick, box, rbox, ball, cyl, cap, tor, lathe, slab, tri, poly, star, arch, roundPoly, belka, rura, G, M, L, K0 } from './bryly.js';
const W = '#FFFDF6', I = '#2B1A24', R = '#F2384C', Y = '#FFC636';
const B = '#FFFFFF', T = '#46C8D8', T2 = '#5CE0E6', TC = '#2A8FA6', N = '#EAF7FF', N2 = '#8FE3FF', P = '#FF6FAE', P2 = '#FF7AC8', P3 = '#FF9CC6', P4 = '#FFD3E1', Z2 = '#FFD23A', O = '#FF8A3D', F = '#C06BFF';
const j = (fn, dx = 0, dz = 0) => { const k = new Kit(), a = (...q) => k.add('Rzecz', ...q); fn(dx || dz ? grupa(a, dx, 0, dz) : a, k); return { k, kosci: { Rzecz: ['', 0, 0, 0] } }; };   // dx, dz: wyśrodkowanie, żeby rzecz nie sięgała toru
const obrot = (n, fn) => { for (let i = 0; i < n; i++) fn(i * PI * 2 / n, i); };
const X3 = new THREE.Vector3(), Q4 = new THREE.Quaternion(), E3 = new THREE.Euler(), S3 = new THREE.Vector3();

/* ------------------------------------------------------------------ pomocnicze */
// część modelu we własnym układzie: miejsce, obrót w stopniach, skala
const grupa = (a, x, y, z, o = {}) => { const m = new THREE.Matrix4().compose(X3.set(x, y, z), Q4.setFromEuler(E3.set((o.rx || 0) * RAD, (o.ry || 0) * RAD, (o.rz || 0) * RAD)), S3.setScalar(o.s || 1)); return (g, c, u = 0, v = 0, w = 0, q = {}) => a(g, c, u, v, w, { ...q, in: q.in ? m.clone().multiply(q.in) : m }); };
// odcisk łapki; o.z(u, v) = o ile cofnąć poduszkę na wypukłej powierzchni
const lapa = (a, c, x, y, z, s, o = {}) => { const b = grupa(a, x, y, z, o), q = { mat: o.mat || 'gloss', g: 0 }, n = o.n || 13, h = o.z || (() => 0); b(ball(1.5 * s, 1.24 * s, o.gr || .2, n), c, 0, -.34 * s, h(0, -.34 * s), q); for (const [u, v, r] of [[-.92, .5, 14], [-.34, 1.02, 4], [.34, 1.02, -4], [.92, .5, -14]]) b(ball(.52 * s, .68 * s, o.gr || .2, n - 3), c, u * s, v * s, h(u * s, v * s), { ...q, rz: r }); };
const bel = (a, p, q, r1, r2, c, o, n) => belka({ add: (b, ...r) => a(...r) }, '', p, q, r1, r2, c, o, n);
const goly = g => { g.deleteAttribute('uv'); return g; };
// rurka po łuku przez podane punkty; toczona bryła o dokładnej liczbie boków; lekki trójkąt (ucho)
const waz = (p, r, seg = 14, n = 8) => goly(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p.map(q => new THREE.Vector3(...q)), false, 'centripetal'), seg, r, n));
const tocz = (p, n) => goly(new THREE.LatheGeometry(p.map(q => new THREE.Vector2(q[0], q[1])), n));
// równoległobok (błysk na szkle): lewy dolny róg x y, szerokość, wysokość, pochylenie
const poly4 = (x, y, w, h, d) => { const s = new THREE.Shape(); s.moveTo(x, y); s.lineTo(x + w, y); s.lineTo(x + w + d, y + h); s.lineTo(x + d, y + h); s.lineTo(x, y); return s; };
const ucho = (w, h, d, r, b) => slab(roundPoly([[-w / 2, 0], [w / 2, 0], [0, h]], r), d, b, 2);
// wygięcie bryły funkcją punktu; normalne liczone od nowa, na szwach wspólne
function wyg(g, fn) {
  const p = g.attributes.position, q = g.attributes.normal, zb = new Map(), kl = []; for (let i = 0; i < p.count; i++) p.setXYZ(i, ...fn(p.getX(i), p.getY(i), p.getZ(i)));
  g.computeVertexNormals(); for (let i = 0; i < p.count; i++) { const k = kl[i] = [p.getX(i), p.getY(i), p.getZ(i)].map(v => Math.round(v * 400)).join(), v = zb.get(k) || [0, 0, 0]; v[0] += q.getX(i); v[1] += q.getY(i); v[2] += q.getZ(i); zb.set(k, v); }
  for (let i = 0; i < p.count; i++) { const v = zb.get(kl[i]), l = Math.hypot(...v) || 1; q.setXYZ(i, v[0] / l, v[1] / l, v[2] / l); } g.boundingBox = null; return g;
}
// toczona bryła o obrysie prostokąta z bardzo okrągłymi rogami, dłuższa na boki o l; m = jak kanciasta
const owal = (p, n, l, fn = (x, y, z) => [x, y, z], m = 2.7) => wyg(tocz(p, n), (x, y, z) => { const r = Math.hypot(x, z); if (r < 1e-6) return fn(0, y, 0); const s = x / r, c = z / r, q = v => Math.sign(v) * abs(v) ** (2 / m); return fn(q(s) * (r + l), y, q(c) * r); });
// pas materiału: linia [[z, y], …] widziana z boku, szerokość w wzdłuż X, grubość t
function pas(P, w, t) {
  const n = P.length, V = [], U = [], J = [], q = P.map((_, i) => { const a = P[Math.max(0, i - 1)], b = P[Math.min(n - 1, i + 1)], z = b[0] - a[0], y = b[1] - a[1], l = Math.hypot(z, y) || 1; return [-y / l, z / l]; });
  const p = (i, s, g) => [s * w / 2, P[i][1] + g * q[i][1] * t / 2, P[i][0] + g * q[i][0] * t / 2];
  const kw = (A, H) => { const v = V.length / 3, [a, b, c] = A, e = b.map((x, k) => x - a[k]), f = c.map((x, k) => x - a[k]), x = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]], ok = x[0] * H[0][0] + x[1] * H[0][1] + x[2] * H[0][2] > 0; for (const u of A) V.push(...u); for (const u of H) U.push(...u); J.push(...(ok ? [v, v + 1, v + 2, v, v + 2, v + 3] : [v, v + 2, v + 1, v, v + 3, v + 2])); };
  for (let i = 0; i < n - 1; i++) { for (const g of [1, -1]) kw([p(i, -1, g), p(i, 1, g), p(i + 1, 1, g), p(i + 1, -1, g)], [i, i, i + 1, i + 1].map(k => [0, g * q[k][1], g * q[k][0]])); for (const s of [1, -1]) kw([p(i, s, 1), p(i + 1, s, 1), p(i + 1, s, -1), p(i, s, -1)], [0, 0, 0, 0].map(() => [s, 0, 0])); }
  for (const [i, s] of [[0, -1], [n - 1, 1]]) kw([p(i, -1, 1), p(i, 1, 1), p(i, 1, -1), p(i, -1, -1)], [0, 0, 0, 0].map(() => [0, -s * q[i][0], s * q[i][1]]));
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(V, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(U, 3)); g.setIndex(J); return g;
}
// naklejka: krążek promienia r położony na powierzchni fn(u, v) → [x, y, z], gruby na h; s = 1 z przodu, -1 z tyłu
const naklejka = (r, n, fn, h = .1, s = 1) => wyg(tocz([[r, 0], [r * .96, h], [r * .6, h], [0, h]], n), (x, y, z) => { const p = fn(x, -z); return [p[0], p[1], p[2] + s * (y - .03)]; });
// opaska wokół złożonego ręcznika: pętla o obrysie h × g (pół koła na końcach), szerokość w wzdłuż X
const petla = (w, h, g, n = 14) => { const d = PI / n, c = cos(d), s = sin(d); return wyg(tocz([[h / 2, -w / 2], [h / 2, w / 2]], n), (x, y, z) => { const v = z * c - x * s; return [-y, x * c + z * s, v + Math.sign(v) * (g - h) / 2]; }); };
// zwężenie bez zmiany normalnych (zęby grzebienia)
const zwez = (g, f) => { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const q = f(p.getX(i)); p.setY(i, p.getY(i) * q); p.setZ(i, p.getZ(i) * q); } return g; };
// gwiazdka o ściętych ściankach (20 trójkątów); falbana = gruba, falista obrączka na kuli (szerokość geograficzna lat, wysokość h, grubość gr)
function gw(r, q, d) {
  const V = [], K = []; for (let i = 0; i < 10; i++) { const t = PI / 2 + i * PI / 5, e = i % 2 ? q : r; K.push([cos(t) * e, sin(t) * e, 0]); }
  for (let i = 0; i < 10; i++) { const u = K[i], v = K[(i + 1) % 10]; V.push(...u, ...v, 0, 0, d / 2, ...v, ...u, 0, 0, -d / 2); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(V, 3)); g.computeVertexNormals(); return g;
}
function falbana(R, lat, amp, fal, seg, h, gr, faza = 0) {
  const P = [], I = [], S = 4, d = u => { const f = (lat + amp * sin(fal * u + faza)) * RAD; return new THREE.Vector3(cos(f) * sin(u), sin(f), cos(f) * cos(u)); };
  for (let i = 0; i < seg; i++) { const u = i / seg * PI * 2, n = d(u), b = d(u + .02).sub(d(u - .02)).cross(n).normalize(); for (let s = 0; s < S; s++) { const q = s / S * PI * 2; P.push(...n.clone().multiplyScalar(R + h * cos(q)).addScaledVector(b, gr * sin(q)).toArray()); const a = i * S + s, c = i * S + (s + 1) % S, e = (i + 1) % seg * S; I.push(a, c, e + s, c, e + (s + 1) % S, e + s); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
}
// gumowa kaczka patrząca w +Z, wysoka na 10
const kaczka = (a, x, y, z, o = {}) => {
  const b = grupa(a, x, y, z, o), n = o.n || 16, g = { ...G, g: .14 }, m = k => Math.max(6, n - k);
  b(ball(7.8, 6, 9.2, n), Z2, 0, 2.9, 0, g); b(ball(3.6, 2.6, 4.8, m(4)), Z2, 0, 4.9, -3.7, { ...g, rx: 40 }); b(ball(5.6, 5.4, 5.4, n), Z2, 0, 7.3, 2, { ...g, g: .06 });
  for (const s of [1, -1]) { b(ball(1.8, 3.4, 5.6, m(5)), Y, s * 3.5, 2.7, -.7, { ...g, rz: s * -14, rx: 14, ry: s * 6 }); b(ball(1.05, 1.35, .5, m(6)), I, s * 1.35, 7.95, 4.42, { ...G, g: 0, ry: s * 24, rx: -14 }); b(ball(.4, .48, .2, 6), B, s * 1.35 - .12, 8.3, 4.66, { ...L }); }
  b(ball(3.4, 1.05, 2.6, m(4)), O, 0, 7, 4.9, { ...G, g: 0, rx: -8 }); b(ball(2.6, .8, 2, m(5)), '#FF7A2A', 0, 6.38, 4.6, { ...G, g: 0, rx: 10 });
};
// bańka: błękitna kulka z białym błyskiem
const banka = (a, x, y, z, r, o = {}) => { a(ball(r * 2, r * 2, r * 2, o.n || 12), o.c || '#8FE3FF', x, y, z, { ...G, g: 0 }); a(ball(r * .62, r * .42, r * .2, 6), B, x - r * .42, y + r * .5, z + r * .74, { ...L, rz: 35, rx: -34 }); };
// szczoteczka do zębów stojąca, wysoka na h, włosie w stronę +Z
const szczotka = (a, x, y, z, h, c, o = {}) => { const b = grupa(a, x, y, z, o), q = h / 14; b(cyl(.5 * q, .62 * q, h - 3 * q, 11), c, 0, (h - 3 * q) / 2, 0, G); b(rbox(1.7 * q, 4 * q, .85 * q, .4 * q, 1), c, 0, h - 1.9 * q, 0, G); b(rbox(1.36 * q, 3.1 * q, 1.3 * q, .24 * q, 1), B, 0, h - 1.8 * q, .95 * q, { g: 0 }); b(box(1.52 * q, 1 * q, 1.3 * q), c, 0, h - 1.8 * q, 1.08 * q, { mat: 'gloss', g: 0 }); };

export const SWIAT2 = {
  /* ---------------------------------------------------------------- meble */
  // moduł na jeden tor: kaflowy łuk z zasłonami, w środku ciemna wnęka z rurami; otwór jak w kuchni (44,6 × 63), nad nim niski łuk
  sciana_l: () => j(a => {
    const o = { ...G, g: .08 }, kat = 52.5 * RAD, rr = { ...M, g: 0 };
    a(box(46, 76, 1), '#1D1E2E', 0, 38, -43.2, { g: .2 }); for (const s of [1, -1]) a(box(1, 76, 42), '#2C2E44', s * 22.9, 38, -23, { g: .45 }); a(box(46, 1, 42), '#1D1E2E', 0, 75.7, -23, { g: 0 });
    for (let i = 0; i < 4; i++) for (let k = 0; k < 3; k++) a(box(10.8, 5, 13.2), (i + k) % 2 ? T : B, -16.5 + i * 11, 2.5 - ((i + k) % 2) * .12, -36.2 + k * 13.3, { ...G, g: 0 });
    a(box(44.9, 4.6, 40), TC, 0, 2.3, -23.2, { ...G, g: 0 });
    // rury na tylnej ścianie
    for (const [p, q] of [[[-15, 5, -40.6], [-15, 47, -40.6]], [[-15, 47, -40.6], [5, 47, -40.6]], [[5, 47, -40.6], [5, 75.7, -40.6]], [[14, 5, -40.6], [14, 29, -40.6]], [[14, 29, -40.6], [22.5, 29, -40.6]]]) bel(a, p, q, 1.7, 1.7, '#8FA2B5', rr, 14);
    for (const [x, y] of [[-15, 47], [5, 47], [14, 29]]) a(ball(4.6, 4.6, 4.6, 10), '#8FA2B5', x, y, -40.6, rr); for (const [x, y] of [[-15, 9], [-15, 38], [5, 60], [14, 9], [5, 74.2]]) a(cyl(2.4, 2.4, 2.6, 14), '#C4D0DE', x, y, -40.6, rr); a(cyl(2.4, 2.4, 2.6, 14), '#C4D0DE', 21.4, 29, -40.6, { rz: 90, ...rr });
    a(tor(3.6, .8, 18, 6), R, -15, 24, -37.2, { ...G, g: 0 }); a(cyl(.7, .7, 4, 9), Y, -15, 24, -38.4, { rx: 90, ...M }); for (const r of [0, 60, 120]) a(box(6.8, .9, .6), R, -15, 24, -37.2, { rz: r, ...G, g: 0 });
    // ściana z łukiem, kafle, zwornik z łapką, kapitele
    const s0 = new THREE.Shape(); s0.moveTo(-32, 0); s0.lineTo(-22.3, 0); s0.lineTo(-22.3, 63); s0.absarc(0, 45.9, 28.1, PI / 2 + kat, PI / 2 - kat, true); s0.lineTo(22.3, 0); s0.lineTo(32, 0); s0.lineTo(32, 81.6); s0.lineTo(-32, 81.6);
    a(slab(s0, 3, .05, 8), N, 0, 0, -1.5, { ...G, g: 0 }); for (const s of [1, -1]) a(box(9.2, 81, 41), N, s * 27.3, 40.5, -23, { ...G, g: .1 });
    for (let i = -4; i < 5; i++) { const t = i * 11.67 * RAD; i && a(rbox(6.15, 6.7, 2.8, .7, 1), i % 2 ? T2 : T, sin(t) * 31.7, 45.9 + cos(t) * 31.7, .3, { ...o, rz: -t / RAD }); }
    a(rbox(8.6, 8.8, 4, 1.1, 1), P, 0, 77.6, .6, o); lapa(a, B, 0, 77.2, 2.6, 2.3, { gr: 1, n: 10 });
    for (const s of [1, -1]) { for (let i = 0; i < 5; i++) a(rbox(6.9, 12, 2.8, .7, 1), i % 2 ? T2 : T, s * 25.9, 6.3 + i * 12.4, .3, o); a(rbox(9, 3.6, 5, .9, 1), B, s * 26.9, 64.6, .8, G); }
    // złoty drążek i zasłony w pasy
    a(cyl(1.15, 1.15, 64, 14), Y, 0, 64.8, 7.4, { rz: 90, ...M }); for (const s of [1, -1]) {
      a(ball(3.8, 3.8, 3.8, 10), Y, s * 30.1, 64.8, 7.4, M); bel(a, [s * 25.5, 64.8, 2], [s * 25.5, 64.8, 7.4], 1, 1, Y, M, 12); a(tor(2.75, .8, 18, 6), Y, s * 28.9, 26.6, 5.6, { rx: 90, ...M }); for (const x of [23.9, 27.1]) a(tor(1.6, .42, 14, 5), Y, s * x, 64.6, 7.4, { ry: 90, ...M });
      for (let i = 0; i < 6; i++) { const c = i % 2 ? B : P, d = i % 2 ? .1 : 0, q = { g: .06 }, t = [s * (23.7 + i * 1.5), 63.8 + d * 3.5, 7.2 + d], m = [s * (27.1 + i * .7), 26.5 + d * 2, 5.4 + d], e = [s * (24 + i * 1.42), 1.5 + d * 2, 6.6 + d]; bel(a, t, m, 1.16, .95, c, q, 14); bel(a, m, e, .95, 1.24, c, q, 14); }
    }
    a(cyl(1, 1, 64, 12), Y, 0, 81.2, 4.6, { rz: 90, ...M }); a(rbox(64, 5.4, 50, 1.5, 2), B, 0, 84.2, -19, { ...G, g: .06 });
  }),
  // szafka wisząca: dwa lustrzane skrzydła i rząd żarówek
  gorna_l: () => j(a => {
    const o = { ...G, g: .08 }; a(rbox(61, 46, 24, 1.4, 1), B, 0, 23, -14, o); a(rbox(62, 10.4, 25, 1.6, 1), T, 0, 50.2, -13.6, o); a(rbox(65, 3.6, 29.6, 1.3, 2), B, 0, 56.9, -11.6, G);
    for (const s of [1, -1]) { a(rbox(29.4, 43, 3, 1.4, 2), T2, s * 15.1, 22.8, -1, o); a(rbox(23.6, 36.6, 1.2, 1, 1), '#8FDCFF', s * 15.1, 23, .7, L); for (const [x, w] of [[-9.6, 6.4], [-1, 2.2]]) a(slab(poly4(x, -14, w, 28, 8.6), .3, 0), w > 3 ? '#C9F0FF' : '#FFFFFF', s * 15.1, 23, 1.34, L); a(ball(3.2, 3.2, 3.2, 10), Y, s * 2.9, 13, 2, M); }
    for (let i = -2; i < 3; i++) { a(cyl(2.9, 3.4, 1.8, 14), Y, i * 11.8, 50.2, -.6, { rx: 90, ...M }); a(ball(5.2, 5.2, 5.2, 10), '#FFF3B0', i * 11.8, 50.2, 1.9, L); }
  }),
  // wielkie lustro z kocimi uszami i żarówkami
  lustro: () => j(a => {
    const rr = (x, y, w, h, r, p) => { p.moveTo(x - w / 2 + r, y - h / 2); p.lineTo(x + w / 2 - r, y - h / 2); p.absarc(x + w / 2 - r, y - h / 2 + r, r, -PI / 2, 0); p.lineTo(x + w / 2, y + h / 2 - r); p.absarc(x + w / 2 - r, y + h / 2 - r, r, 0, PI / 2); p.lineTo(x - w / 2 + r, y + h / 2); p.absarc(x - w / 2 + r, y + h / 2 - r, r, PI / 2, PI); p.lineTo(x - w / 2, y - h / 2 + r); p.absarc(x - w / 2 + r, y - h / 2 + r, r, PI, PI * 1.5); return p; };
    const s1 = rr(0, 45, 174, 114, 26, new THREE.Shape()); s1.holes.push(rr(0, 45, 150, 90, 15, new THREE.Path())); a(slab(s1, 7, 1.6, 5), Y, 0, 0, 1.2, { ...M, g: 0 });
    const s2 = rr(0, 45, 152, 92, 16, new THREE.Shape()); s2.holes.push(rr(0, 45, 145, 85, 13, new THREE.Path())); a(slab(s2, 3, .1, 5), B, 0, 0, .4, { ...G, g: 0 });
    a(box(151, 90, 2), '#8FDCFF', 0, 45, -1.4, L);
    for (const s of [1, -1]) { a(ucho(50, 33, 6, 8, 1.4), Y, s * 52, 94.5, -.2, { rz: -s * 11, ...M, g: 0 }); a(ucho(30, 19, 2, 5, .5), P, s * 52.8, 100, 3.2, { rz: -s * 11, ...G, g: 0 }); }
    // błyski, bańki, odcisk łapki, piana na dole
    for (const [x, w] of [[-4, 20], [24, 7]]) a(slab(poly4(x, 2.6, w, 84.8, 36), .3, 0), x < 0 ? '#C9F0FF' : '#FFFFFF', 0, 0, -.2, L);
    lapa(a, '#C9F0FF', -47, 52, -.2, 12, { gr: .7, mat: 'glow', rz: 14, n: 16 });
    for (const [x, y, r] of [[58, 66, 6], [46, 78, 3.6], [64, 50, 3.4], [-62, 76, 4.4], [-26, 24, 5], [-16, 36, 2.8]]) { a(ball(r * 2, r * 2, .8, 14), '#BFE8FF', x, y, .2, L); a(tor(r, r * .14, 24, 4), B, x, y, .5, L); a(ball(r * .6, r * .42, .4, 7), B, x - r * .42, y + r * .45, .6, { ...L, rz: 40 }); }
    for (const [x, y, r] of [[-70, 6, 13], [-56, 3, 11], [-44, 3, 8], [70, 5, 12], [57, 3, 10], [46, 2, 6]]) a(ball(r * 2, r * 1.7, 1.4, 14), B, x, y, .2, L);
    // żarówki na ramie
    const Z = []; for (let i = -3; i < 4; i++) Z.push([i * 21.4, -6], [i * 21.4, 96]); for (let i = -1; i < 2; i++) Z.push([-81, 45 + i * 24], [81, 45 + i * 24]); for (const s of [1, -1]) for (const y of [2.4, 87.6]) Z.push([s * 76.6, y + (y > 45 ? 2 : -2)]);
    for (const [x, y] of Z) { a(cyl(3.6, 4.2, 1.6, 12), '#E09A1E', x, y, 5, { rx: 90, ...M }); a(ball(6.6, 6.6, 6.6, 10), '#FFF3B0', x, y, 7.6, L); }
    // półeczka pod lustrem z kaczką i buteleczkami
    a(rbox(120, 3.6, 13, 1.4, 2), B, 0, -15, 3.4, G); for (const s of [1, -1]) bel(a, [s * 44, -20, -2.6], [s * 44, -16, 6], 1.4, 1.4, Y, M, 10); kaczka(a, 36, -13.4, 4, { s: 1.5, ry: -24, n: 12 });
    a(cyl(4, 4.4, 9, 18), P, -36, -8.8, 3.4, G); a(cyl(2, 2, 3, 12), Y, -36, -3, 3.4, M); a(cyl(3.4, 3.4, 12, 16), T, -26, -7.4, 3.4, G); a(ball(6.2, 4, 6.2, 11), B, -26, -1, 3.4, G);
  }),
  // wanna na złotych łapach, pełna piany, z kaczką i kranem
  wanna: () => j(a => {
    const nad = x => 13 * Math.max(0, (abs(x) - 26) / 89) ** 2, wst = (x, y, z) => [x, y + nad(x) * clamp((y - 16) / 60, 0, 1.1), z];
    a(owal([[0, 15.6], [19, 15.6], [26.6, 18.4], [31, 26], [33.2, 42], [34, 69]], 44, 78, wst), B, 0, 0, 0, { ...G, g: .1 });
    a(owal([[33, 66], [35.6, 67.2], [37, 70.4], [36.8, 74], [34.6, 76.3], [32, 76], [30.4, 73.4], [30.2, 66]], 44, 78, wst), B, 0, 0, 0, { ...G, g: 0 });
    a(owal([[33.4, 58.6], [35, 59.2], [35, 61.4], [33.4, 62]], 44, 78, wst), T, 0, 0, 0, { ...G, g: 0 });
    // lwie łapy
    for (const s of [1, -1]) for (const z of [1, -1]) { const b = grupa(a, s * 78, 0, z * 20, { ry: z > 0 ? s * 24 : 180 - s * 24 }); b(ball(19, 11, 19, 12), Y, 0, 5.2, 1, M); for (const x of [-6, 0, 6]) b(ball(7.4, 7.6, 8.6, 9), Y, x, 3.8, x ? 7.6 : 9.4, M); bel(b, [0, 7, -1], [0, 17, -4.6], 5.4, 7.4, Y, M, 14); b(ball(23, 15, 14, 11), Y, 0, 20.5, -4, M); }
    // piana
    a(owal([[31.6, 66], [30, 74], [20, 79], [0, 81]], 30, 78, wst), B, 0, 0, 0, { g: 0 });
    for (const [x, y, z, r, c] of [[-96, 88, 4, 14], [-84, 84, -14, 13], [-80, 86, 16, 14, 1], [-70, 82, 24, 11], [-14, 82, 18, 15], [-20, 84, -16, 14, 1], [2, 84, 2, 17], [16, 82, 22, 12], [18, 84, -16, 15], [32, 86, 4, 16, 1], [46, 82, -18, 13], [44, 84, 10, 13], [62, 82, 2, 13, 1], [70, 82, 18, 12], [84, 84, -16, 13], [86, 84, 10, 12], [-62, 82, -22, 13], [-40, 80, 26, 11], [4, 92, -6, 12], [-90, 94, -4, 11, 1], [28, 95, -4, 11]]) a(ball(r * 2, r * 1.7, r * 1.8, 13), c ? '#D9F4FF' : B, x, y, z, { g: .06 });
    for (const [x, y, z, r] of [[-88, 80, 27, 10], [-80, 72, 32, 9], [-90, 66, 29, 8], [-83, 59, 32, 6.4], [-87, 52, 30, 4.8]]) a(ball(r * 2, r * 1.9, r * 1.6, 11), B, x, y, z, { g: .06 });
    for (const [x, y, z, r] of [[-104, 101, 2, 5], [-72, 98, 14, 6.4], [10, 104, 6, 7], [18, 102.4, 12, 4], [40, 102, 2, 5.4], [76, 95, 12, 5], [-12, 96, 24, 4.6]]) banka(a, x, y, z, r);
    kaczka(a, -44, 77, 0, { s: 6.1, ry: 26, n: 18 });
    // kran
    const g = { ...M, g: .06 }; a(cyl(7, 8.4, 4, 20), Y, 100, 87, 0, g); a(cyl(4.6, 5.6, 14, 16), Y, 100, 94, 0, g); a(ball(11.4, 11.4, 11.4, 12), Y, 100, 101, 0, g); a(waz([[100, 102, 0], [99, 118, 0], [90, 130, 0], [75, 130, 0], [66, 119, 0], [65.4, 110, 0]], 3.5, 16, 10), Y, 0, 0, 0, g); a(cyl(4.4, 5, 6, 16), Y, 65.4, 108.6, 0, g);
    a(cyl(2.3, 2.9, 26, 12), '#BFE8FF', 65.4, 95, 0, L); for (const s of [1, -1]) { bel(a, [100, 101, 0], [100, 101, s * 14], 2.2, 2.2, Y, g, 12); for (const r of [20, 110]) a(rbox(13, 3.2, 3.2, 1.5, 1), Y, 100, 101, s * 15, { ...g, rz: r }); a(ball(4.4, 4.4, 2.4, 9), s > 0 ? R : '#46B4FF', 100, 101, s * 17, { ...G, g: 0 }); }
    // ręcznik i łapka
    a(pas([[12, 80], [22, 81.6], [30, 80.2], [35, 79.2], [38, 76.8], [39.2, 71], [38.8, 58], [37.8, 40]], 30, 2.2), P, 50, 0, 0, { g: 0 }); for (const [p, q] of [[56, 52.6], [50, 48.6]]) a(pas([[38.8 - (58 - p) * .055, p], [38.8 - (58 - q) * .055, q]], 30.4, 2.8), B, 50, 0, 0, { g: 0 });
    lapa(a, T, -6, 40, 33.4, 9.4, { gr: 3, rx: 3, n: 16 });
  }),
  // szafka z umywalką
  umywalka: () => j(a => {
    const o = { ...G, g: .08 }, g = { ...M, g: 0 }; a(rbox(84, 8, 48, 2, 1), TC, 0, 4, -32, { ...G, g: 0 }); a(rbox(92, 68, 56, 4, 2), T, 0, 40, -32, o); for (const s of [1, -1]) { a(rbox(40, 54, 3, 3, 2), T2, s * 21.6, 37, -3.6, o); a(rbox(30, 42, 1.6, 2, 1), N, s * 21.6, 37, -1.9, o); } a(ball(4, 4, 4, 10), Y, -5, 40, 0, M);
    lapa(a, P, -21.6, 37, -1, 7, { gr: 1.6 }); a(rbox(98, 6.4, 61, 2.6, 2), B, 0, 77, -30.6, { ...G, g: .06 });
    // misa z wodą i pianą
    const c = { ...G, g: 0, s: [1.2, 1, .8] }; a(tocz([[0, 79], [14, 79], [18, 81], [25, 88], [28.4, 95], [29, 98], [27.8, 99.4], [26, 98.6], [24.6, 94], [20, 88]], 28), B, 0, 0, -28, c); a(tocz([[25.2, 94.4], [0, 94.8]], 28), '#7CE0FF', 0, 0, -28, c);
    for (const [x, y, z, r] of [[-17, 98, -22, 7], [-8, 97, -14, 5.4], [-25, 97, -31, 4.6], [14, 97, -16, 5]]) a(ball(r * 2, r * 1.8, r * 2, 10), B, x, y, z, { g: 0 }); banka(a, -21, 106, -20, 3.6); banka(a, -9, 102.6, -13, 2.4, { n: 9 });
    // kran
    a(cyl(5.4, 6.4, 3, 18), Y, 0, 81.4, -54, g); a(waz([[0, 82, -54], [0, 106, -54], [0, 119, -48], [0, 120, -38], [0, 109, -33]], 2.7, 16, 9), Y, 0, 0, 0, g); a(cyl(3, 3.5, 4, 14), Y, 0, 108, -32.8, { ...g, rx: -14 }); a(ball(3, 5, 3, 8), N2, 0, 104, -32.4, { ...G, g: 0 });
    for (const s of [1, -1]) { a(cyl(2, 2.8, 9, 12), Y, s * 15, 84, -54, g); for (const r of [20, 110]) a(rbox(11, 2.6, 2.6, 1.2, 1), Y, s * 15, 89.4, -54, { ...g, ry: r }); a(ball(3.6, 2.2, 3.6, 8), s > 0 ? '#46B4FF' : R, s * 15, 91, -54, { ...G, g: 0 }); }
    // kubek ze szczoteczkami, mydło
    a(tocz([[0, 80], [4.6, 80], [5.4, 81], [5.8, 92.4], [5, 92.4], [4.6, 84], [0, 84]], 16), Z2, 41, 0, -13, G); szczotka(a, 39.8, 83, -13, 23, P, { rz: 9 }); szczotka(a, 42.2, 83, -13.6, 22, '#46E07A', { rz: -12 });
    a(rbox(18, 2.6, 12, 1.2, 1), T, -38, 81.2, -9, G); a(rbox(13, 5.4, 8, 2.4, 2), P2, -38, 84.6, -9, { ...G, ry: 12, g: .1 }); a(ball(6, 5, 6, 8), B, -31.4, 85, -7, { g: 0 }); a(ball(4.4, 4, 4.4, 8), B, -44.6, 84.4, -7, { g: 0 });
    // ręcznik na uchwycie
    a(cyl(1.4, 1.4, 38, 12), Y, 21.6, 58, 4.4, { rz: 90, ...g }); for (const s of [1, -1]) { bel(a, [21.6 + s * 16.4, 58, -2.4], [21.6 + s * 16.4, 58, 4.4], 1.6, 1.6, Y, g, 11); a(ball(4.4, 4.4, 4.4, 9), Y, 21.6 + s * 19, 58, 4.4, g); }
    a(pas([[1.6, 34], [1.9, 50], [2.2, 57], [3, 59.4], [4.5, 60.1], [6, 59.4], [6.8, 57], [7.3, 46], [7, 20]], 25, 1.8), P, 21.6, 0, 0, { g: 0 }); for (const y of [26, 30.4]) a(pas([[7.05 + (y - 20) * .015, y + 1.2], [7.05 + (y - 20) * .015, y - 1.2]], 25.4, 2.4), B, 21.6, 0, 0, { g: 0 });
  }),
  // prysznic z zasłoną w pasy
  kabina: () => j(a => {
    const o = { ...G, g: .06 }, g = { ...M, g: 0 }; a(rbox(96, 14, 70, 5, 2), B, 0, 7, -35, o); a(rbox(84, 2, 58, .9, 1), '#D7E3EE', 0, 13.6, -35, { ...G, g: 0 }); a(cyl(5, 5, 1, 16), Y, 12, 14.4, -26, g);
    // dwie ściany w kafle, biały gzyms
    a(rbox(94, 160, 5, 2, 1), T2, 0, 93, -66.6, { ...G, g: .1 }); a(rbox(5, 160, 64, 2, 1), T2, 44.6, 93, -36, { ...G, g: .1 }); for (let x = 0; x < 6; x++) for (let y = 0; y < 10; y++) (x + y) % 2 || a(box(14, 14, 1), T, -38.4 + x * 15, 23 + y * 15.2, -64, { ...G, g: 0 }); for (let z = 0; z < 4; z++) for (let y = 0; y < 10; y++) (z + y) % 2 && a(box(1, 14, 14), T, 42, 23 + y * 15.2, -56 + z * 15, { ...G, g: 0 });
    a(rbox(97, 6, 9, 2.6, 2), B, 0, 174, -66, o); a(rbox(9.2, 6.4, 70, 2.6, 2), B, 44.6, 174, -35, o);
    // drążek w literę L i zasłona
    bel(a, [-44, 171, -66], [-44, 171, -3], 1.9, 1.9, Y, g, 13); bel(a, [-44, 171, -3], [44, 171, -3], 1.9, 1.9, Y, g, 13); a(ball(6, 6, 6, 11), Y, -44, 171, -3, g);
    for (let i = 0; i < 9; i++) { const x = -42 + i * 5, c = i % 2 ? B : P; bel(a, [x, 169 + (i % 2) * .4, -3], [x + (i - 2) * .3, 15 + i % 2, -4 + (i % 2) * 1.6], 2.9, 3.4, c, { g: .05 }, 15); i % 2 || a(tor(2.8, .7, 14, 5), Y, x, 170.4, -3, { ry: 90, ...g }); }
    for (let i = 1; i < 12; i++) { const z = -3 - i * 5.3, c = i % 2 ? B : P; bel(a, [-44, 169 + (i % 2) * .4, z], [-44 + (i % 2) * 1.4, 15 + i % 2, z], 2.9, 3.3, c, { g: .05 }, 15); i % 4 == 2 && a(tor(2.8, .7, 14, 5), Y, -44, 170.4, z, g); }
    // złota słuchawka, woda, kurki
    a(waz([[24, 66, -62], [24, 150, -62], [24, 163, -58], [24, 164, -46], [24, 158, -38]], 2.2, 14, 8), Y, 0, 0, 0, g); { const b = grupa(a, 24, 156, -36.6, { rx: -24 }); b(tocz([[0, 6], [3, 5.6], [5, 2], [13, -1.6], [13.6, -3.4], [12.4, -4.4], [0, -4.4]].reverse(), 20), Y, 0, 0, 0, g); b(cyl(10.8, 10.8, .6, 18), '#D7E3EE', 0, -4.6, 0, { ...G, g: 0 }); }
    for (let i = 0; i < 7; i++) { const t = i * PI / 3 + .3, x = i ? cos(t) * 7.4 : 0, z = i ? sin(t) * 7.4 : 0; bel(a, [24 + x, 151.9 + .407 * z, -34.8 + .914 * z], [24 + x * 1.12, 14.4, -34.8 + z], .7, .9, i % 2 ? '#BFE8FF' : '#8FE3FF', L, 6); }
    a(rbox(30, 7, 6, 3, 1), Y, 24, 72, -61, g); for (const s of [1, -1]) { a(cyl(4, 4.6, 4, 12), s > 0 ? '#46B4FF' : R, 24 + s * 11, 72, -56.6, { rx: 90, ...G, g: 0 }); }
    for (const [x, z, r] of [[30, -52, 7], [18, -58, 6], [36, -40, 5], [34, -58, 6], [4, -58, 5]]) a(ball(r * 2, r * 1.6, r * 2, 10), B, x, 15.6, z, { g: 0 }); lapa(a, T, 28, 6.8, 0, 3.4, { gr: 1.2, n: 10 });
  }),
  // półka: rulony ręczników, butelki, roślinka i ręcznik na drążku
  polka_l: () => j(a => {
    const g = { ...M, g: 0 }; a(rbox(110, 3.4, 20, 1.2, 2), B, 0, 0, 0, G); for (const s of [1, -1]) { a(rbox(3, 12, 3, 1.2, 1), Y, s * 45, -6.4, -8, g); bel(a, [s * 45, -11, -8], [s * 45, -2, 6], 1.2, 1.2, Y, g, 10); }
    const rul = (x, y, c, d, r = 5.6) => { a(tocz([[0, 0], [r - .9, 0], [r, .9], [r, 16.6], [r - .9, 17.5], [0, 17.5]], 16), c, x, y, -8.6, { rx: 90, g: .08 }); for (const q of [.72, .4]) a(tor(r * q, .36, 24, 4), d, x, y, 8.9, { g: 0 }); a(cyl(r * 1.02, r * 1.02, 1.8, 26), d, x, y, 3.4, { rx: 90, g: 0 }); };
    rul(-45.6, 7.2, P, '#FFE1E8'); rul(-34, 7.2, '#7BE3EE', B); rul(-39.8, 16.9, B, P3);
    // butelki
    const o = { ...G, g: .12 }; a(cyl(4.6, 5, 13, 20), F, -19, 8.2, 0, o); a(cyl(5.06, 5.16, 4, 20), B, -19, 7.4, 0, { ...G, g: 0 }); a(cyl(2, 2, 2, 12), Y, -19, 15.6, 0, g); a(ball(5, 5, 5, 11), F, -19, 18.6, 0, o);
    a(rbox(9, 17, 8, 2.4, 2), '#FF8A5C', -6, 10.2, 0, o); a(rbox(9, 17, 8, 2.4, 2), B, -6, 9.4, 0, { ...G, g: 0, s: [1.03, .42, 1.034] }); a(cyl(2.4, 2.6, 4, 14), B, -6, 20.4, 0, G); a(cyl(6, 5, 7, 20), Z2, 8, 5.2, 0, o); a(cyl(6.4, 6.4, 2.4, 20), B, 8, 9.6, 0, G); a(ball(2.4, 2.4, 2.4, 8), Y, 8, 11.6, 0, g);
    kaczka(a, 24, 1.4, 0, { s: 1.5, ry: 14, n: 12 }); a(cyl(6.6, 5, 9, 18), P, 44, 6.2, 0, o); a(cyl(7.1, 7.1, 2, 18), P3, 44, 10, 0, { g: 0 }); obrot(9, (q, i) => a(cyl(.2, 1.7, 13, 7), i % 2 ? '#4FB35A' : '#6FCB74', 44 + sin(q) * 4.4, 15.4, cos(q) * 4.4, { rz: -sin(q) * 34, rx: cos(q) * 34 })); a(cyl(.2, 1.9, 14, 7), '#6FCB74', 44, 17, 0);
    // drążek z ręcznikiem
    a(cyl(1, 1, 62, 11), Y, 0, -8.6, 2, { rz: 90, ...g }); for (const s of [1, -1]) { bel(a, [s * 28, -1, 2], [s * 28, -8.6, 2], 1, 1, Y, g, 10); a(ball(3.2, 3.2, 3.2, 9), Y, s * 31, -8.6, 2, g); }
    a(pas([[.6, -20], [.4, -12], [.6, -8.2], [2, -7], [3.4, -8.2], [3.9, -13], [3.7, -26]], 25, 1.3), Z2, -6, 0, 0, { g: 0 }); for (const y of [-22.6, -20]) a(pas([[3.76, y + .8], [3.76, y - .8]], 25.4, 1.9), B, -6, 0, 0, { g: 0 });
  }),
  // puszysty dywanik; ten sam obrys i wysokości co w kuchni
  dywan_l: () => j(a => {
    a(cyl(17, 17.3, .4, 48), B, 0, .2, 0, { g: 0 }); a(cyl(15.4, 15.4, .1, 44), T, 0, .42, 0, { g: 0 }); a(cyl(14.4, 14.4, .12, 44), '#7BE3EE', 0, .46, 0, { g: 0 }); lapa(a, B, 0, .52, -.8, 6, { rx: -90, rz: 180, gr: .16, mat: 'fur', n: 16 });
    obrot(44, (q, i) => a(ball(3.1, 1.1, 3.1, 9), i % 2 ? B : '#D9F4FF', sin(q) * 17.3, .28, cos(q) * 17.3, { g: 0 }));
  }),

  /* ---------------------------------------------------------------- granice torów (długość 39) */
  szczoteczka: () => j(a => {
    a(tocz([[0, 0], [.8, .1], [1.16, .8], [1.2, 2], [1.15, 7], [1.3, 13], [1, 19], [.62, 23], [.62, 28], [0, 28.2]], 10), '#46E07A', 0, .85, 19.2, { rx: -90, s: [1, 1, .68], ...G, g: 0 }); for (const z of [3.4, 5.4, 7.4]) a(rbox(1.7, .5, .9, .24, 1), B, 0, 1.62, z, { ...G, g: 0 });
    a(rbox(2.3, 1.1, 10.6, .5, 1), '#46E07A', 0, .85, -14, { ...G, g: 0 }); for (let i = 0; i < 4; i++) a(box(1.9, 1.5, 2.1), i % 3 ? '#46B4FF' : B, 0, 2.05, -17.7 + i * 2.4, { g: .2 });
  }),
  grzebien: () => j(a => {
    a(rbox(1.5, 1.5, 38.6, .6, 1), '#FF4F93', -.9, .75, 0, { ...G, g: 0 }); a(box(.46, .16, 35), B, -.9, 1.5, 0, { ...G, g: 0 }); for (let i = 0; i < 21; i++) { const k = i % 20 === 0; a(zwez(box(k ? 2.8 : 2.6, k ? 1.2 : 1, k ? 1.5 : 1.1), x => 1 - .5 * (x / 2.8 + .5) * (k ? .6 : 1)), '#FF4F93', k ? .9 : .8, k ? .65 : .55, -18.4 + i * 1.84, { ...G, g: 0 }); }
  }),
  patyczek: () => j(a => {
    a(cyl(.6, .6, 31, 11), Y, 0, 1.1, 0, { rx: 90, ...G, g: 0 }); for (const s of [1, -1]) { a(ball(2.5, 2.3, 6, 13), B, 0, 1.12, s * 16.2, { g: 0 }); a(ball(1.9, 1.8, 2.6, 8), '#F7FBFC', 0, 1.1, s * 13.6, { g: 0 }); }
  }),
  tubka: () => j(a => {
    // płaski, zawinięty koniec z przodu (+Z), zakrętka i wyciśnięta pasta z tyłu
    const f = (x, y, z) => { const t = clamp((y - 4) / 22), q = 1 + .12 * sin(y * .7); return [-x * mix(1, 1.32, t), z * mix(1, .2, t) * q + mix(1.35, .5, t), y - 9.8]; };
    a(wyg(tocz([[0, 0], [1.2, .2], [1.35, 1.4], [1.3, 4], [1.3, 5.3], [1.3, 13], [1.3, 14.3], [1.3, 21], [1.3, 27.4], [0, 27.4]], 10), f), B, 0, 0, 0, { ...G, g: 0 }); for (const [c, u, v] of [[Z2, 4, 5.3], [F, 5.3, 13], [Z2, 13, 14.3]]) a(wyg(tocz([[1.38, u], [1.38, v]], 10), f), c, 0, 0, 0, { ...G, g: 0 });
    a(cyl(.72, .72, 3.6, 9), F, 0, .8, 18.2, { rz: 90, ...G, g: 0 }); a(cyl(.72, 1.1, 1.5, 11), F, 0, 1.3, -10.4, { rx: 90, ...G, g: 0 });
    a(waz([[0, 1.3, -10.6], [.1, 1.2, -13], [-.5, .75, -15.4], [.5, .72, -17.6], [0, .72, -19.2]], .72, 6, 5), P2, 0, 0, 0, { ...G, g: 0 }); a(ball(1.5, 1.5, 1.7, 6), P2, 0, .74, -19.1, { ...G, g: 0 });
  }),

  /* ---------------------------------------------------------------- wielkie rzeczy między torami */
  szampon: () => j(a => {
    const o = { ...G, g: .14, s: [1, 1, .74] }; a(tocz([[0, 0], [3.4, 0], [3.95, .5], [4.1, 2], [4.1, 8], [3.7, 9.8], [2.4, 11], [1.4, 11.5], [1.4, 12.2], [0, 12.2]], 20), T, 0, 0, 0, o);
    a(cyl(4.17, 4.17, 5.6, 32), B, 0, 5, 0, { ...o, g: 0 }); for (const y of [2.1, 7.9]) a(cyl(4.24, 4.24, .5, 32), P, 0, y, 0, { ...o, g: 0 }); lapa(a, P, 0, 4.8, 3.14, 1.9, { gr: .5, z: x => 3.086 * (Math.sqrt(1 - (x / 4.17) ** 2) - 1) });
    a(cyl(1.75, 1.75, 1.5, 18), Y, 0, 12.6, 0, M); a(cyl(.55, .55, 2, 10), B, 0, 14.2, 0, G); a(rbox(3, 1.5, 2.6, .7, 2), B, .1, 15.5, 0, G); bel(a, [1, 15.6, 0], [4, 15.3, 0], .62, .55, B, G, 11); bel(a, [3.9, 15.5, 0], [4.2, 14.2, 0], .55, .5, B, G, 11); a(ball(1.05, 1.5, 1.05, 9), T2, 4.24, 13.6, 0, { ...G, g: 0 });
  }),
  // tubka żelu stojąca na zakrętce
  zel: () => j(a => {
    const o = { ...G, g: .1 }; a(cyl(2.9, 3.1, 2.6, 26), B, 0, 1.3, 0, G); a(cyl(3.16, 3.16, .5, 26), Y, 0, 2.5, 0, M);
    a(wyg(tocz([[0, 2.6], [2.9, 2.6], [3.3, 3.4], [3.3, 5.2], [3.3, 7.4], [3.3, 9.6], [3.3, 11.6], [3.3, 13.4], [0, 13.4]], 22), (x, y, z) => { const t = clamp((y - 3.4) / 10); return [x * mix(1, 1.36, t), y, z * mix(1, .13, t ** 1.35)]; }), O, 0, 0, 0, o);
    a(rbox(9.4, 1.7, 1, .45, 1), '#FF7A2A', 0, 13.8, 0, { ...G, g: 0 }); for (let i = -3; i < 4; i++) a(box(.34, 1.3, 1.14), O, i * 1.24, 13.8, 0, { ...G, g: 0 });
    const lico = (x, y) => { const t = clamp((y - 3.4) / 10), q = x / (3.3 * mix(1, 1.36, t)); return 3.3 * mix(1, .13, t ** 1.35) * Math.sqrt(Math.max(0, 1 - q * q)); };
    for (const s of [1, -1]) { a(naklejka(2.75, 24, (u, v) => [s * u, 7.4 + v, s * lico(u, 7.4 + v)], .1, s), B, 0, 0, 0, { ...G, g: 0 }); for (const [x, y, r] of [[-2.8, 11, .6], [2.9, 11.3, .8], [1.9, 4.4, .5]]) a(naklejka(r, 12, (u, v) => [s * (x + u), y + v, s * lico(x + u, y + v)], .1, s), '#FFE1A0', 0, 0, 0, { ...G, g: 0 }); }
    lapa(a, O, 0, 7.3, 2.62, 1.42, { gr: .34, n: 12, rx: -14 });
  }),
  // rolka papieru z odwiniętym końcem
  rolka_papieru: () => j(a => {
    const b = grupa(a, 0, 4.7, -3.2, { ry: 10 }), c = { g: 0 }; b(tocz([[1.7, 0], [4.3, 0], [4.65, .35], [4.65, 8.25], [4.3, 8.6], [1.7, 8.6], [1.7, 0]], 22), B, 4.3, 0, 0, { rz: 90, g: .04 });
    b(tocz([[1.25, -.16], [1.82, -.16], [1.82, 8.76], [1.25, 8.76], [1.25, -.16]], 14), '#D79A5C', 4.3, 0, 0, { rz: 90, ...c }); for (const s of [1, -1]) for (const r of [2.6, 3.5]) b(tor(r, .11, 26, 4), '#D9E3EC', s * 4.3, 0, 0, { ry: 90, ...c });
    // wstęga: schodzi z rolki po podłodze i zawija się w górę
    const L1 = [[-1.2, 4.72], [1.4, 4.6], [3.3, 3.45], [4.5, 1.5], [4.9, -.6], [5.15, -2.8], [5.95, -4.15], [7.2, -4.5], [8.9, -4.42], [10.1, -4.5], [10.9, -4.1], [11.4, -3.3]]; b(pas(L1, 8.3, .26), B, 0, 0, 0, c); for (const [i, t] of [[4, .3], [8, .75]]) { const p = L1[i], q = L1[i + 1], z = mix(p[0], q[0], t), y = mix(p[1], q[1], t), k = Math.atan2(q[1] - p[1], q[0] - p[0]) / RAD; for (let x = -3; x < 4; x++) b(box(.7, .1, .16), '#A9DCF2', x * 1.18, y + .12 * cos(k * RAD), z - .12 * sin(k * RAD), { rx: -k, g: 0 }); }
    lapa(b, '#A9DCF2', 0, -4.28, 8.2, 1.06, { rx: -86, gr: .16, n: 10, mat: 'fur' }); lapa(b, '#A9DCF2', 0, .3, 4.8, 1.25, { rx: -11, gr: .34, n: 10, mat: 'fur' });
  }),
  // kubek-kot z trzema szczoteczkami
  kubek_szczotek: () => j(a => {
    const o = { ...G, g: .12 }; a(tocz([[0, 0], [3.7, 0], [4.1, .5], [4.4, 7.6], [4.3, 8], [3.8, 8], [3.6, 7.4], [3.5, 1.4], [0, 1.2]], 20), Z2, 0, 0, 0, o);
    for (const s of [1, -1]) { a(ucho(2.9, 2.9, 1.1, .5, .1), Z2, s * 2.5, 7.3, 2.9, { ...o, g: 0, rz: -s * 14, ry: s * 32 }); a(ucho(1.5, 1.5, .3, .3, .05), P2, s * 2.62, 7.95, 3.46, { ...G, g: 0, rz: -s * 14, ry: s * 32 }); a(ball(.95, 1.3, .5, 9), I, s * 1.6, 4.9, 3.98, { ...G, g: 0, ry: s * 21 }); a(ball(.34, .42, .2, 6), B, s * 1.6 - .1, 5.2, 4.24, L); a(ball(1.3, .8, .3, 7), P3, s * 2.55, 3.6, 3.34, { g: 0, ry: s * 38 }); a(tor(.42, .1, 10, 5, PI), I, s * .42, 3.5, 4.26, { rz: 180, g: 0 }); }
    a(ucho(.9, .6, .4, .2, .06), P, 0, 4.4, 4.3, { ...G, rz: 180, g: 0 }); for (const [x, z, c, rz, rx] of [[-1.3, -.3, P, 15, -5], [1.2, -.9, '#46B4FF', -14, -8], [.4, .8, '#46E07A', -4, 8]]) szczotka(a, x, 1.05, z, 14.4, c, { rz, rx });
  }),
  // mydło w pianie
  mydelniczka: () => j(a => {
    const o = { ...G, g: .1, s: [1, 1, .74] }; a(tocz([[0, 0], [4.6, 0], [5, .5], [6.6, 1.9], [7, 2.7], [6.5, 3], [5.6, 2.2], [0, 1.6]], 22), T, 0, 0, 0, o);
    const b = grupa(a, 0, 4.1, -.2, { rx: 19, ry: -6 }); b(rbox(9.6, 3.9, 6.2, 1.8, 2), P2, 0, 0, 0, { ...G, g: .1 }); b(rbox(7.4, .8, 4.2, .39, 1), P, 0, 1.76, 0, { ...G, g: 0 }); lapa(b, '#FFE1E8', 0, 2.2, .15, 1.24, { rx: -90, gr: .4, n: 11, mat: 'fur' });
    for (const [x, y, z, r] of [[-4.9, 3.6, 1.8, 1.6], [-3.4, 3.3, 3.1, 1.4], [-5.3, 3.4, -.6, 1.3], [4.9, 3.5, 1.4, 1.5], [3.7, 3.2, 3, 1.2], [-1.6, 3, 3.7, 1.15], [1.4, 2.9, 3.8, 1], [5.4, 3.4, -.9, 1.1], [-3.6, 4, -3.2, 1.6], [3.4, 4, -3.3, 1.5], [0, 3.8, -3.7, 1.5]]) a(ball(r * 2, r * 1.8, r * 2, 8), B, x, y, z, { g: 0 }); banka(a, -5, 5.6, .8, .95, { n: 10 }); banka(a, 5, 5.3, .5, .75, { n: 9 }); banka(a, -3.9, 5, 2.6, .55, { n: 8 });
  }),
  // stos ręczników z kaczuszką
  reczniki: () => j(a => {
    const st = [[T, B, 11.6, 8.8, 0], [B, P, 11.2, 8.4, 3], [P, '#FFE1E8', 10.8, 8.2, -4]]; st.forEach(([c, d, w, g, r], i) => { const b = grupa(a, (i % 2) * .3, 1.35 + i * 2.55, 0, { ry: r }); b(rbox(w, 2.7, g, 1.3, 2), c, 0, 0, 0, { g: .14 }); b(box(6.2, .2, .2), d, 1.35, -.1, g / 2 - .02, { g: 0 }); for (const [x, q] of [[-3.6, 1.1], [-2.5, .4]]) b(petla(q, 2.94, g + .24), d, x, 0, 0, { g: .1 }); });
    kaczka(a, .5, 7.6, -.2, { s: .72, ry: -16, n: 11 });
  }),
  // okrągły flakon z pompką-gruszką
  perfumy: () => j(a => {
    const g = { ...M, g: 0 }; a(tocz([[0, 0], [3, 0], [3.2, .5], [2.5, 1.3], [0, 1.3]], 18), Y, -1.6, 0, 0, g); a(ball(9, 8.4, 7.4, 18), F, -1.6, 5.2, 0, { ...G, g: .22 }); for (const s of [1, -1]) { a(naklejka(2.4, 22, (u, v) => [-1.6 + s * u, 5.1 + v, s * 3.7 * Math.sqrt(1 - (u / 4.5) ** 2 - ((v - .1) / 4.2) ** 2)], .1, s), B, 0, 0, 0, { ...G, g: 0 }); } lapa(a, F, -1.6, 5, 3.76, 1.14, { gr: .3, n: 10 });
    a(cyl(1.5, 1.9, 1.3, 16), Y, -1.6, 9.7, 0, g); a(ball(2.8, 2.4, 2.8, 11), Y, -1.6, 11.2, 0, g); a(cyl(.5, .7, 1.7, 9), Y, -3.6, 11.3, 0, { ...g, rz: 90 }); a(waz([[-1, 11.3, 0], [1.2, 11.5, 0], [2.8, 11, .4], [3.9, 9.9, .8]], .5, 7, 6), P3, 0, 0, 0, { g: 0 });
    { const b = grupa(a, 5.3, 8, 1.1, { rz: 34, ry: -10 }); b(ball(4.4, 5.2, 4.4, 14), P2, 0, 0, 0, { ...G, g: .12 }); for (const r of [0, 60, 120]) b(tor(2.24, .13, 22, 4), Y, 0, 0, 0, { ry: r, s: [1, 1.18, 1], ...g }); b(ball(1.3, 1, 1.3, 7), Y, 0, 2.6, 0, g); b(ball(1.3, 1.2, 1.3, 7), Y, 0, -2.8, 0, g); b(cyl(.4, 1.3, 2.6, 9), P, 0, -4.4, 0, { g: .2 }); }
  }, -1.7, 0),
  // myjka z siateczki
  pufa: () => j(a => {
    // miękka kula w grubych falbanach
    const b = grupa(a, 0, 5, 0, { rx: 12, rz: -10 }), K = [P2, P, P3]; b(ball(8.4, 8.4, 8.4, 12), '#FF4F93', 0, 0, 0, { g: .2 });
    [[-60, 4], [-41, 6], [-23, 8], [-6, 9], [11, 9], [28, 8], [46, 6], [64, 4], [80, 0]].forEach(([l, f], i) => b(falbana(4.2, l, f ? 6.5 : 0, f, f * 4 || 8, 1.05, .56, i * 2.1), K[i % 3], 0, 0, 0, { g: .04 }));
    b(tor(2.3, .36, 22, 7), B, 0, 6.9, 0, { ry: 24, s: [.8, 1.12, 1], g: 0 }); b(ball(2, 1.6, 2, 8), Y, 0, 5.15, 0, G);
  }),
  // pęknięta kula do kąpieli, z której sypią się gwiazdki
  kula: () => j(a => {
    const q = 4.7, luk = (r, od, d, n) => Array.from({ length: n + 1 }, (_, i) => { const t = (od + (d - od) * i / n) * RAD; return [Math.max(0, cos(t) * r), sin(t) * r]; }), zab = (x, y, z) => { const r = Math.hypot(x, z); return r > .5 && y > .55 ? [x, y + (Math.round(Math.atan2(x, z) / (PI / 10)) % 2 ? .75 : -.55), z] : [x, y, z]; };
    const b = grupa(a, 0, 4.6, -1.6, { rx: 24, rz: -6 }); b(wyg(tocz([...luk(q, -90, 12, 8), ...luk(q - .8, 12, -30, 2)], 20), zab), P2, 0, 0, 0, { ...G, g: .12 }); for (const [h, c] of [[-1.7, '#46B4FF'], [-3, Z2]]) b(tor(Math.sqrt(q * q - h * h) - .1, .34, 32, 5), c, 0, h, 0, { rx: 90, s: [1, 1, 1.3], ...G, g: 0 }); b(ball(8, 5, 8, 12), '#FFE36B', 0, .3, 0, L);
    // druga połówka leży obok
    { const zab2 = (x, y, z) => [x, y < 1.2 ? y + (Math.round(Math.atan2(x, z) / (PI / 10)) % 2 ? .5 : -.5) : y, z], c = grupa(a, -6, .1, .2, { rz: 11, rx: 6, ry: 20, s: .8 }); c(wyg(tocz(luk(q, 12, 90, 5), 20), zab2), P2, 0, 0, 0, { ...G, g: .1 }); for (const [h, k] of [[2.5, '#46B4FF'], [3.7, Z2]]) c(tor(Math.sqrt(q * q - h * h) - .1, .34, 28, 5), k, 0, h, 0, { rx: 90, s: [1, 1, 1.3], ...G, g: 0 }); }
    // gwiazdki: w środku, na brzegu kuli i na podłodze
    const K = [Z2, T2, P, B, '#46E07A'], s = r => gw(r, r * .5, r * .9), m = { ...G, g: 0 };
    [[0, 2.7, -1.5, 2.1, 10], [-2.1, 2.3, .2, 1.7, 40], [2.2, 2.3, 0, 1.8, -30], [.1, 2.4, 1.6, 1.8, 5]].forEach(([x, y, z, r, t], i) => b(s(r), K[i], x, y, z, { ...m, rx: -56, rz: t }));
    [[-13, 26, 1.6], [15, 16, 1.6], [-22, 2, 1.5], [5, -7, 1.6], [-9, -31, 1.5], [24, -26, 1.4]].forEach(([p, w, r], i) => { const x = sin(p * RAD) * cos(w * RAD), y = sin(w * RAD), z = cos(p * RAD) * cos(w * RAD); a(s(r), K[(i + 4) % 5], x * 4.8, 4.6 + y * 4.8, -1.6 + z * 4.8, { ...m, rx: Math.atan2(-y, z) / RAD, ry: Math.asin(x) / RAD, rz: i * 25 }); });
    [[-2.5, 4.4, 1.4], [.4, 5.2, 1.5], [3, 4.7, 1.5], [5, 3, 1.3], [-.9, 7.3, 1.3], [2.5, 7.1, 1.2], [-4, 6.4, 1.3], [4.7, 5.2, 1.1]].forEach(([x, z, r], i) => a(s(r), K[(i * 2 + 1) % 5], x, r * .46, z, { ...m, rx: -86 + (i % 3) * 5, rz: i * 40 }));
  }, 1.6, -1),
  // otwarty krem z odciskiem łapki, oparty o wieczko
  krem: () => j(a => {
    const g = { ...M, g: 0 }; { const b = grupa(a, .6, 1.15, .4, { rx: 15 }); b(tocz([[0, 0], [4.5, 0], [5.1, .7], [5.2, 4.6], [4.7, 5.4], [0, 5.4]], 24), '#8FE3FF', 0, 0, 0, { ...G, g: .1 }); b(cyl(5.3, 5.3, 1.7, 36), B, 0, 2.7, 0, { ...G, g: 0 }); b(cyl(4.6, 4.6, 1, 32), Y, 0, 5.8, 0, g); b(tocz([[4.3, 6.2], [4.1, 6.9], [3.4, 7.3], [0, 7.35]], 22), '#FFFFFF', 0, 0, 0, { g: 0 }); lapa(b, P4, 0, 7.34, .3, 1.75, { rx: -90, gr: .34, n: 13, mat: 'fur' }); lapa(b, T, 0, 2.7, 5.24, .85, { gr: .3, n: 8 }); }
    { const c = grupa(a, -2.4, 1.35, -5.2, { rx: 5, rz: 5 }); c(tocz([[0, -1.2], [5, -1.2], [5.3, -.9], [5.3, .8], [4.8, 1.3], [0, 1.4]], 22), T, 0, 0, 0, { ...G, g: 0 }); c(cyl(5.42, 5.42, .5, 32), Y, 0, -.5, 0, g); }
  }, 0.9, 2.2),
  // dodatek poza listą: wielka gumowa kaczka w kole do pływania; stoi na y = 0 („duck” z rzeczy.js ma środek w y = 0 i tonie w podłodze)
  kaczka_l: () => j(a => {
    kaczka(a, 0, .1, 0, { s: 1.12, n: 14 });
    for (let i = 0; i < 8; i++) a(goly(new THREE.TorusGeometry(5.1, 1.4, 8, 3, PI / 4)).rotateZ(i * PI / 4 + .39).rotateX(PI / 2).scale(1, 1, 1.12), i % 2 ? B : P, 0, 2.2, .1, { ...G, g: 0 });
    for (const [x, z, r] of [[-4.6, 5.4, 1.9], [-2.6, 6.6, 1.35], [-6, 3.6, 1.3], [5.2, 4.8, 1.7], [6.2, 3, 1.15], [3.7, -6.3, 1.7], [5.4, -5, 1.2]]) a(ball(r * 2, r * 1.7, r * 2, 8), B, x, r * .6, z, { g: 0 });
    banka(a, 5.5, 3.3, 4.6, 1.2, { n: 11 }); banka(a, -5, 3.3, 5.3, .85, { n: 9 });
  }),
};
