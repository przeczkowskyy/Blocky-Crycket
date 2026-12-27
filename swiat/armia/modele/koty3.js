// Siedem kotów z pudeł ogrodu i gabinetu: pielęgniarka, bokser, kot z pistoletem na wodę, królowa, kot ze spa, kosmita i papryczka. Zapis jak w koty2.js, przód = +Z.
import { THREE, mix, sin, cos, PI, abs, malo, box, rbox, ball, cyl, cap, tor, lathe, slab, tri, poly, star, roundPoly, belka, G, M, L } from './bryly.js';
const LR = ['Left', 'Right'], W = '#FFFDF6', I = '#1E1720', Y = '#FFC636', RAD = PI / 180;

/* ------------------------------------------------------------------ narzędzia */
const gest = (a, b) => malo() ? b : a;                    // gęstość: duży kot, kot w tłumie
// miejsce i obrót (stopnie) dla grupy brył: { in: MX(...) }
const MX = (x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => new THREE.Matrix4().makeTranslation(x, y, z).multiply(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(rx * RAD, ry * RAD, rz * RAD, 'YXZ')));
const geo = (P, F, N) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(F); N ? g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)) : g.computeVertexNormals(); return g; };
const naLiscie = (r, u) => { const f = u * (r.length - 1), j = Math.min(r.length - 2, Math.floor(f)); return mix(r[j], r[j + 1], f - j); };
// bryła z owalnych przekrojów wzdłuż Y: [wysokość, promień x, promień z, środek x, środek z], od dołu do góry; e > 2 = zaokrąglony prostokąt; o.d / o.g = 0: otwarty dół / góra
const loft = (S, q = 20, o = {}) => {
  const P = [], F = [], e = 2 / (o.e || 2), m = S.length, pkt = ([y, rx, rz, x = 0, z = 0]) => { for (let i = 0; i < q; i++) { const a = i / q * PI * 2, c = cos(a), s = sin(a); P.push(x + Math.sign(c) * abs(c) ** e * rx, y, z + Math.sign(s) * abs(s) ** e * rz); } };
  S.forEach(pkt); for (let j = 0; j < m - 1; j++) for (let i = 0; i < q; i++) { const a = j * q + i, b = j * q + (i + 1) % q; F.push(a, a + q, b + q, a, b + q, b); }
  for (const [t, gora] of [[S[0], 0], [S[m - 1], 1]]) if ((gora ? o.g : o.d) !== 0 && t[1] > .02) { const v = P.length / 3; pkt(t); P.push(t[3] || 0, t[0], t[4] || 0); for (let i = 0; i < q; i++) gora ? F.push(v + q, v + (i + 1) % q, v + i) : F.push(v + q, v + i, v + (i + 1) % q); }
  return geo(P, F);
};
// gładki wąż przez punkty; R = lista promieni, fala(kąt, u) = mnożnik promienia
const waz = (P, R0, q = 14, m = 8, fala, skr = 0) => {
  const C = new THREE.CatmullRomCurve3(P.map(p => new THREE.Vector3(...p))), K = C.computeFrenetFrames(q, false), r = Array.isArray(R0) ? R0 : [R0, R0], V = [], F = [];
  for (let i = 0; i <= q; i++) { const u = i / q, c = C.getPointAt(u), a = naLiscie(r, u), n = K.normals[i], b = K.binormals[i]; for (let s = 0; s < m; s++) { const t0 = s / m * PI * 2, t = t0 + u * skr, d = a * (fala ? fala(t0, u) : 1), x = cos(t) * d, y = sin(t) * d; V.push(c.x + n.x * x + b.x * y, c.y + n.y * x + b.y * y, c.z + n.z * x + b.z * y); } }
  for (let i = 0; i < q; i++) for (let s = 0; s < m; s++) { const a = i * m + s, b = i * m + (s + 1) % m; F.push(a, b, b + m, a, b + m, a + m); }
  for (const e of [0, 1]) if (r[e ? r.length - 1 : 0] > .03) { const v = V.length / 3, w = e * q * m * 3, c = C.getPointAt(e); for (let s = 0; s < m * 3; s++) V.push(V[w + s]); V.push(c.x, c.y, c.z); for (let s = 0; s < m; s++) e ? F.push(v + m, v + s, v + (s + 1) % m) : F.push(v + m, v + (s + 1) % m, v + s); }
  return geo(V, F);
};
// powierzchnia z punktów fn(u, v); zamk = brzegi u się stykają, odw = druga strona, gr = arkusz o grubości
const pole = (fn, nu, nv, o = {}) => {
  const V = [], F = [], id = (i, j) => j * (nu + 1) + i, n = (nu + 1) * (nv + 1); for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) V.push(...fn(i / nu, j / nv));
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = id(i, j), b = id(i + 1, j), c = id(i + 1, j + 1), d = id(i, j + 1); o.odw ? F.push(a, c, b, a, d, c) : F.push(a, b, c, a, c, d); }
  const g = geo(V, F), N = g.attributes.normal, a3 = new THREE.Vector3(), b3 = new THREE.Vector3(); if (o.zamk) for (let j = 0; j <= nv; j++) { const a = id(0, j), b = id(nu, j); a3.fromBufferAttribute(N, a).add(b3.fromBufferAttribute(N, b)).normalize(); N.setXYZ(a, a3.x, a3.y, a3.z); N.setXYZ(b, a3.x, a3.y, a3.z); }
  if (!o.gr) return g; const P = [], Q = [], T = [], h = o.gr / 2; for (const s of [1, -1]) for (let i = 0; i < n; i++) { const x = [N.getX(i), N.getY(i), N.getZ(i)]; for (let c = 0; c < 3; c++) { P.push(V[i * 3 + c] + x[c] * h * s); Q.push(x[c] * s); } }
  T.push(...F); for (let t = 0; t < F.length; t += 3) T.push(n + F[t], n + F[t + 2], n + F[t + 1]);
  const ob = [], ii = [...Array(nu + 1).keys()], jj = [...Array(nv + 1).keys()]; ob.push(ii.map(i => id(i, 0)), [...ii].reverse().map(i => id(i, nv))); if (!o.zamk) ob.push(jj.map(j => id(nu, j)), [...jj].reverse().map(j => id(0, j)));
  for (const l0 of ob) { const l = o.odw ? [...l0].reverse() : l0; for (let i = 0; i < l.length - 1; i++) { const a = l[i], b = l[i + 1], v = P.length / 3; a3.set(V[b * 3] - V[a * 3], V[b * 3 + 1] - V[a * 3 + 1], V[b * 3 + 2] - V[a * 3 + 2]).cross(b3.fromBufferAttribute(N, a)).normalize(); for (const q of [a, n + a, n + b, b]) { P.push(P[q * 3], P[q * 3 + 1], P[q * 3 + 2]); Q.push(a3.x, a3.y, a3.z); } T.push(v, v + 1, v + 2, v, v + 2, v + 3); } }
  return geo(P, T, Q);
};
// jedna gładka siatka w kilku kolorach: fn(numer czworokąta) → numer koloru
const dziel = (k, b, g, C, fn, x = 0, y = 0, z = 0, o = {}) => {
  const P = g.attributes.position, N = g.attributes.normal, F = g.index, gr = C.map(() => ({ m: new Map(), p: [], n: [], i: [] }));
  for (let t = 0; t < F.count; t++) { const q = gr[fn(Math.floor(t / 6))], v = F.getX(t); let w = q.m.get(v); if (w === undefined) { w = q.p.length / 3; q.m.set(v, w); q.p.push(P.getX(v), P.getY(v), P.getZ(v)); q.n.push(N.getX(v), N.getY(v), N.getZ(v)); } q.i.push(w); }
  gr.forEach((q, i) => q.i.length && k.add(b, geo(q.p, q.i, q.n), C[i], x, y, z, o));
};
// skręcona lina (mokry ręcznik) w paski
const lina = (k, b, P, r, C, obr, q, m, o = {}) => { const n = C.length, w = m / n; dziel(k, b, waz(P, r, q, m, t => 1 + .13 * cos(n * t), obr), C, f => f >= q * m ? 0 : Math.floor((f % m + w / 2) / w) % n, 0, 0, 0, { ...G, g: .06, ...o }); };
// wyrzuca zasłonięte bryły ciała: fn(część, x, y, z) → prawda = usuń
const bez = (k, fn) => { k.parts = k.parts.filter(p => !fn(p, p.m.elements[12], p.m.elements[13], p.m.elements[14])); };
// lżejsze siatki o tym samym wyglądzie: kapsułki z obrotu, cienkie paski futra i nogi z jednym ścięciem
const FI = (1 + 5 ** .5) / 2, IW = [[-1, FI, 0], [1, FI, 0], [-1, -FI, 0], [1, -FI, 0], [0, -1, FI], [0, 1, FI], [0, -1, -FI], [0, 1, -FI], [FI, 0, -1], [FI, 0, 1], [-FI, 0, -1], [-FI, 0, 1]], IS = [0, 11, 5, 0, 5, 1, 0, 1, 7, 0, 7, 10, 0, 10, 11, 1, 5, 9, 5, 11, 4, 11, 10, 2, 10, 7, 6, 7, 1, 8, 3, 9, 4, 3, 4, 2, 3, 2, 6, 3, 6, 8, 3, 8, 9, 4, 9, 5, 2, 4, 11, 6, 2, 10, 8, 6, 7, 9, 8, 1];
const dwudz = (w, h, d) => { const P = [], N = [], l = Math.hypot(1, FI), v = new THREE.Vector3(); for (const [x, y, z] of IW) { P.push(x / l * w * .54, y / l * h * .54, z / l * d * .54); v.set(x / w, y / h, z / d).normalize(); N.push(v.x, v.y, v.z); } return geo(P, IS, N); };
const lekko = k => { for (const p of k.parts) {
  const g = p.geo, a = g.parameters; if (!a) continue; g.computeBoundingBox(); const s = g.boundingBox.getSize(new THREE.Vector3()), m = Math.min(s.x, s.y, s.z), w = Math.max(s.x, s.y, s.z);
  if (g.type === 'CapsuleGeometry' && a.radius < .35) { const r = a.radius, l = (a.height ?? a.length) / 2; p.geo = lathe([[0, -l - r], [r * .72, -l - r * .7], [r, -l], [r, l], [r * .72, l + r * .7], [0, l + r]], malo() ? 7 : Math.ceil(Math.min(10, a.radialSegments) / .8)); }
  else if (g.type === 'CylinderGeometry' && p.bone === 'TailTip') p.m.elements[12] -= .05;   // pręgi współśrodkowo z ogonem
  else if (g.type === 'BoxGeometry' && a.widthSegments === 5) { if (m < .24 || /(Leg|Foot|Hand)$/.test(p.bone)) p.geo = rbox(s.x, s.y, s.z, Math.min(.16, m * .45), 1); }
  else if (malo() && g.type === 'SphereGeometry' && a.widthSegments <= 9) { if (w < .42) p.geo = dwudz(s.x, s.y, s.z); else { p.geo = new THREE.SphereGeometry(.515, 7, 4); p.geo.deleteAttribute('uv'); p.geo.scale(s.x, s.y, s.z); } }
} };
// wąsy krócej, żeby nie przebijały kaptura
const wasy = k => { for (const p of k.parts) { const e = p.m.elements; if (p.bone === 'Head' && abs(e[12]) > .85 && e[13] < .8 && p.c.getHexString() === '1e1720') e[12] -= Math.sign(e[12]) * .2; } };
const TULOW = ['UpperTorso', 'LowerTorso'], UDA = ['LeftUpperLeg', 'RightUpperLeg'], LYDKI = ['LeftLowerLeg', 'RightLowerLeg'], RAMIONA = ['LeftUpperArm', 'RightUpperArm', 'LeftLowerArm', 'RightLowerArm'];
const kulka4 = (w, h, d) => { const g = new THREE.SphereGeometry(.5, 8, 4); g.deleteAttribute('uv'); g.scale(w, h, d); return g; };
const osmio = r => { const g = new THREE.OctahedronGeometry(r, 0); g.deleteAttribute('uv'); return g; };
// szlifowana gwiazdka: wierzchołek pośrodku, ostre ścianki, mało trójkątów
const gwiazda = (n, R, r2, d) => { const P = [], F = [], pt = i => { const a = PI / 2 + i * PI / n, q = i % 2 ? r2 : R; return [cos(a) * q, sin(a) * q]; }; for (let i = 0; i < n * 2; i++) { const [a, b] = pt(i), [c, e] = pt(i + 1), v = P.length / 3; P.push(0, 0, d, a, b, 0, c, e, 0, a, b, 0, a, b, -d * .6, c, e, -d * .6, c, e, 0); F.push(v, v + 1, v + 2, v + 3, v + 4, v + 5, v + 3, v + 5, v + 6); } return geo(P, F); };
const klin = (w, h, d, r, b) => slab(roundPoly([[-w / 2, 0], [w / 2, 0], [0, h]], r), d, b, 2);
const zab = (w, h, q = 7) => lathe([[w * .5, 0], [w * .43, h * .42], [w * .2, h * .84], [0, h]], q);
const kropla = (r, q = 9) => lathe([[0, -1], [.62, -.8], [.86, -.25], [.64, .4], [.26, 1], [0, 1.7]].map(([x, y]) => [x * r, y * r]), q);
const kam = (r, h = r, q = 6) => lathe([[0, -h], [r * .86, -h * .5], [r * .86, h * .5], [0, h]], q);
// muszla przegrzebka: żebra rozłożone w wachlarz, nasada w punkcie 0
const muszla = (k, b, m, r, C, o = {}) => { const n = o.ile || gest(7, 5); for (let i = 0; i < n; i++) { const a = (i / (n - 1) - .5) * 2.5, l = r * (1 - abs(a) * .16); k.add(b, ball(r * (n < 6 ? .6 : .44), l * 1.12, r * .3, gest(n < 6 ? 6 : 8, 5)), C[i % C.length], sin(a) * l * .52, cos(a) * l * .52, 0, { ...G, g: .16, ...o, rz: -a / RAD, in: m }); } k.add(b, ball(r * .62, r * .34, r * .32, 7), C[0], 0, 0, 0, { ...G, ...o, in: m }); };
const swieca = (k, b, x, y, z, c, h = .62) => { const m = { in: MX(x, y, z) }; k.add(b, cyl(.1, .1, h, 9), c, 0, h / 2, 0, { ...G, ...m, g: 0 }); if (!malo()) for (const q of [.3, .66]) k.add(b, cyl(.108, .108, .08, 9), W, 0, h * q, 0, { rz: 22, ...G, ...m, g: 0 }); k.add(b, lathe([[0, 0], [.12, .1], [.13, .2], [.06, .36], [0, .5]], gest(9, 6)), '#FFB45C', 0, h + .01, 0, { ...L, ...m }); if (!malo()) k.add(b, ball(.13, .2, .13, 6), '#FFF3B0', 0, h + .17, .06, { ...L, ...m }); };
// kaptur z rozwartą paszczą: skorupa, wnętrze i warga; twarz kota zostaje w otworze
const kaptur = (k, C, wn, warga, { r = 1.42, ot = 1.2, y = .82, z = -.1, s = [1.02, 1.05, .98], mat = G, luski } = {}) => {
  const a0 = Math.asin(ot / r), pr = []; for (let i = 0; i <= 9; i++) { const a = mix(PI, a0, i / 9); pr.push([sin(a) * r, cos(a) * r]); } const zo = cos(a0) * r, o = { rx: 90, s };
  if (luski) { const nu = gest(20, 12), nv = gest(9, 7); dziel(k, 'Head', pole((u, v) => { const f = -u * PI * 2 + v * nv * PI / nu, a = mix(PI - .02, a0, v); return [cos(f) * sin(a) * r, cos(a) * r, sin(f) * sin(a) * r]; }, nu, nv, { zamk: 1 }), [C, luski], f => (Math.floor(f / nu) + f % nu) % 2, 0, y, z, { ...mat, ...o, g: 0 }); }
  else k.add('Head', lathe(pr, 28), C, 0, y, z, { ...mat, ...o, g: .1 });
  k.add('Head', lathe([[ot + .02, zo + .03], [ot * .9, zo - .3], [ot * .6, zo - .42]], 24), wn, 0, y, z, { ...G, ...o, g: 0 }).add('Head', tor(ot, .11, 28, 7), warga, 0, y, z + zo * s[1], { ...mat, s: [s[0], s[2], 1], g: 0 }); return z + zo * s[1];
};
// pękate serce: zarys i kopuła z obu stron
const serce = (r, d) => {
  const n = gest(20, 10), O = [], P = [], F = [], pr = malo() ? [.72, 1, .72] : [.5, .84, 1, .84, .5], z = malo() ? [.72, 0, -.72] : [.88, .56, 0, -.56, -.88];
  for (let i = 0; i < n; i++) { const t = i / n * PI * 2; O.push([16 * sin(t) ** 3 / 17 * r, (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 17 * r]); }
  P.push(0, 0, d / 2); pr.forEach((q, j) => O.forEach(([x, y]) => P.push(x * q, y * q, z[j] * d / 2))); P.push(0, 0, -d / 2); const e = pr.length, w = 1 + e * n;
  for (let i = 0; i < n; i++) { const a = i, b = (i + 1) % n; F.push(0, 1 + b, 1 + a, w, 1 + (e - 1) * n + a, 1 + (e - 1) * n + b); for (let j = 0; j < e - 1; j++) { const u = 1 + j * n, v = u + n; F.push(u + a, u + b, v + b, u + a, v + b, v + a); } }
  return geo(P, F);
};
// punkt na ubraniu z loft(S, …, { e }): wysokość, kąt od przodu (w stronę +X), odsunięcie na zewnątrz
const plat = (S, e = 2) => (y, f, o = 0) => { let j = 0; while (j < S.length - 2 && y > S[j + 1][0]) j++; const A = S[j], B = S[j + 1], t = Math.min(1, Math.max(0, (y - A[0]) / (B[0] - A[0]))), q = 2 / e, c = sin(f), s = cos(f); return [Math.sign(c) * abs(c) ** q * (mix(A[1], B[1], t) + o) + mix(A[3] || 0, B[3] || 0, t), y, Math.sign(s) * abs(s) ** q * (mix(A[2], B[2], t) + o) + mix(A[4] || 0, B[4] || 0, t)]; };
const lapka = (k, b, m, r, c, o = {}) => { k.add(b, ball(1.24 * r, 1 * r, .3 * r, gest(10, 12)), c, 0, -.24 * r, 0, { ...G, g: 0, ...o, in: m }); for (const [x, y] of [[-.74, .42], [-.28, .82], [.28, .82], [.74, .42]]) k.add(b, ball(.42 * r, .52 * r, .26 * r, 6), c, x * r, y * r, 0, { ...G, g: 0, ...o, in: m }); };
const uszy = (c, x, y, z) => { c.rest.LeftEar.set(x, y, z); c.rest.RightEar.set(-x, y, z); };
const barki = (c, x, y) => { for (const s of [1, -1]) { const r = c.rest[(s > 0 ? 'Left' : 'Right') + 'UpperArm']; r.x = s * x; if (y) r.y = y; } };
const STRONY = [['Left', 1], ['Right', -1]], potega = (x, e = .5) => Math.sign(x) * abs(x) ** e;

/* ------------------------------------------------------------------ koty */
export const KOTY3 = {
  // pielęgniarka: czepek z sercem, fartuszek, wielki termometr
  nurse: { futro: 'cream', ubierz(k, c) {
    const P = '#FF8FB4', S = '#FF4F93', q = gest(24, 12); k.drop(...TULOW, ...UDA, 'LeftUpperArm', 'RightUpperArm', 'LeftFoot', 'RightFoot'); uszy(c, .86, 1.2, -.16); barki(c, .92); c.rest.Tail.set(.1, -.3, -.92);
    // sukienka
    const SD = [[-.48, 1.03, .91], [-.36, 1.04, .92], [-.1, .95, .83], [.2, .83, .7], [.46, .74, .6]], pd = plat(SD, 2.5), ST = [[-.36, .74, .6], [0, .73, .59], [.46, .72, .57], [.8, .62, .48], [.94, .46, .34]], pt = plat(ST, 2.8);
    k.add('UpperTorso', loft(ST, q, { e: 2.8, d: 0 }), P, 0, 0, 0, { g: 0 }).add('LowerTorso', loft(SD, q, { e: 2.5 }), P, 0, 0, 0, { g: .06 }).add('LowerTorso', loft([[-.54, 1.05, .93], [-.52, 1.1, .98], [-.38, 1.08, .96], [-.35, 1.02, .9]], q, { e: 2.5, d: 0, g: 0 }), W, 0, 0, 0, { ...G, g: 0 });
    // fartuszek: spódniczka, przód, pas i kokarda z tyłu
    k.add('LowerTorso', pole((u, v) => pd(mix(-.36, .4, v), (u * 2 - 1) * mix(.86, .66, v) * (v < .3 ? Math.sqrt(1 - ((.3 - v) / .3) ** 2 * .7) : 1), .06), gest(12, 6), gest(8, 3), { gr: .07 }), W, 0, 0, 0, { ...G, g: 0 }).add('LowerTorso', loft([[.28, .81, .68], [.32, .87, .74], [.5, .83, .7], [.54, .75, .62]], q, { e: 2.6, d: 0, g: 0 }), W, 0, 0, 0, { ...G, g: 0 });
    k.add('UpperTorso', pole((u, v) => pt(mix(.12, .62, v), (u * 2 - 1) * mix(.62, .5, v), .05), gest(8, 4), gest(3, 1), { gr: .07 }), W, 0, 0, 0, { ...G, g: 0 }).add('LowerTorso', serce(.38, .22), S, 0, -.02, .96, { rx: -20, ...G, g: 0 });
    { const m = { in: MX(0, .42, -.76, 0, 180) }; for (const s of [1, -1]) k.add('LowerTorso', ball(.62, .46, .26, 9), W, s * .34, .06, .04, { rz: s * 20, ...G, ...m }).add('LowerTorso', rbox(.2, .56, .08, .035, 1), W, s * .17, -.36, .14, { rz: s * 15, rx: -26, ...G, ...m, g: 0 }); k.add('LowerTorso', ball(.26, .28, .3, 7), S, 0, .02, .1, { ...G, ...m, g: 0 }); }
    // rękawki, kołnierzyk, buciki
    for (const [n, s] of STRONY) { k.add(n + 'UpperArm', ball(.68, .62, .66, 11), P, 0, -.08, 0, { g: .08 }).add(n + 'UpperArm', tor(.24, .07, 14, 6), W, 0, -.32, 0, { rx: 90, ...G, g: 0 }).add(n + 'Foot', rbox(.6, .32, .92, .15), W, 0, -.02, .15, G); if (!malo()) k.add('UpperTorso', ball(.56, .22, .16, 8), W, s * .25, .72, .5, { rz: s * 24, rx: -14, ...G, g: 0 }).add(n + 'Foot', rbox(.63, .1, .2, .04, 1), S, 0, .1, .16, { ...G, g: 0 }); }
    if (!malo()) k.add('UpperTorso', serce(.14, .14), S, 0, .64, .62, { ...G, g: 0 });
    // czepek: wywinięte rondo z sercem i miękka główka
    const cz = (u, v, o = 0) => { const f = (u * 2 - 1) * 1.4, r = .82 + .15 * v + o; return [sin(f) * r * 1.02, 1.34 + v * (.5 + .26 * cos(f) ** 2), cos(f) * r * .92 - .1]; };
    k.add('Head', ball(1.5, 1.44, 1.3, 14), W, 0, 1.56, -.18, { ...G, g: .06 }).add('Head', pole((u, v) => cz(u, v), gest(18, 9), gest(4, 2), { gr: .13 }), W, 0, 0, 0, { ...G, g: 0 }).add('Head', pole((u, v) => cz(u, mix(.06, .2, v), .075), gest(18, 9), 1, { gr: .03 }), S, 0, 0, 0, { ...G, g: 0 }).add('Head', serce(.34, .24), S, 0, 1.76, .77, { rx: -12, ...G, g: 0 });
    // plasterek na policzku
    { const m = { in: MX(.57, .42, .765, 6, 20, 32) }; k.add('Head', rbox(.54, .2, .07, .034, 1), S, 0, 0, 0, { ...G, ...m, g: 0 }).add('Head', rbox(.17, .21, .09, .03, 1), '#FFE1E8', 0, 0, 0, { ...m, g: 0 }); }
    // termometr trzymany za koniec, lekko na zewnątrz, żeby przy zamachu mijał głowę
    { const m = { in: MX(0, -.17, 0, 10, -24).multiply(MX(0, 0, .3)) }, h = 'RightHand'; k.add(h, loft([[-.66, .14, .09], [-.6, .25, .15], [-.4, .31, .18], [1.5, .31, .18], [1.76, .24, .16], [1.95, .2, .15]], gest(14, 9), { e: 2.6 }), W, 0, 0, 0, { rx: 90, ...G, ...m, g: 0 }).add(h, ball(.62, .56, .62, 12), '#F2384C', 0, 0, 2.2, { ...G, ...m, g: 0 }).add(h, rbox(.13, .41, 1.7, .06, 1), '#F2384C', 0, 0, 1.25, { ...G, ...m, g: 0 }).add(h, rbox(.66, .4, .3, .1, 1), S, 0, 0, -.5, { ...G, ...m, g: 0 });
      for (let i = 0; i < gest(5, 3); i++) k.add(h, box(.15, .39, .06), I, .17, 0, .62 + i * gest(.22, .4), { ...m, g: 0 }); if (!malo()) k.add(h, ball(.16, .1, .2, 6), '#FFFFFF', -.12, .24, 2.3, { ...L, ...m }); }
  } },

  // bokser: ogromne rękawice, kask i złoty pas mistrza
  boxer: { futro: 'tux', ubierz(k, c, f) {
    const C = '#F2384C', D = '#C22640', Z = '#FFC636', B = '#2F6FE0', F = f.fur, J = f.light, q = gest(24, 12); k.drop('LeftHand', 'RightHand', ...TULOW, ...UDA); barki(c, 1.14, .8); bez(k, (p, x) => p.bone === 'Head' && abs(x) > .9);
    // napakowany tułów i spodenki
    k.add('UpperTorso', loft([[-.4, .6, .5], [-.1, .66, .54], [.3, .84, .6], [.62, .94, .56], [.86, .78, .45], [.96, .5, .3]], q, { e: 2.6, d: 0 }), F, 0, 0, 0, { g: 0 }); for (const s of [1, -1]) k.add('UpperTorso', ball(.7, .56, .36, 10), J, s * .33, .5, .48, { rz: s * -8, g: 0 }); k.add('UpperTorso', ball(.9, .8, .24, 10), J, 0, .06, .47, { g: 0 });
    k.add('LowerTorso', loft([[-.36, .8, .68], [-.26, .87, .74], [.05, .85, .72], [.3, .78, .64]], q, { e: 2.6 }), B, 0, 0, 0, { ...G, g: .06 });
    for (const [n, s] of STRONY) k.add(n + 'UpperLeg', loft([[-.42, .4, .44], [-.38, .42, .46], [.1, .36, .4]], gest(16, 9), { e: 2.6 }), B, s * .04, 0, 0, { ...G, g: 0 });
    // białe lampasy po bokach (na tułowiu, nie na nogawkach: lamówka nogawek przebijałaby spodenki w biegu)
    { const ps = plat([[-.36, .8, .68], [-.26, .87, .74], [.05, .85, .72], [.3, .78, .64]], 2.6); for (const s of [90, -90]) k.add('LowerTorso', pole((u, v) => ps(mix(-.25, .2, v), (s + (u - .5) * 22) * RAD, .012), 2, gest(4, 3), { gr: .03 }), W, 0, 0, 0, { ...G, g: 0 }); }
    // pas mistrza: wielka tarcza z łapką, mniejsze po bokach i z tyłu
    const SP = [[.18, .82, .68], [.22, .88, .74], [.6, .87, .71], [.64, .8, .64]], pp = plat(SP, 2.6); k.add('LowerTorso', loft(SP, q, { e: 2.6, d: 0, g: 0 }), '#8E1F2E', 0, 0, 0, { ...G, g: 0 });
    { const m = { in: MX(0, .4, .74, -4) }; k.add('LowerTorso', cyl(.58, .62, .2, 24), Z, 0, 0, .04, { rx: 90, s: [1.14, 1, .84], ...M, ...m, g: 0 }).add('LowerTorso', tor(.57, .075, 24, 6), '#FFF1B8', 0, 0, .13, { s: [1.14, .84, 1], ...M, ...m, g: 0 }); lapka(k, 'LowerTorso', MX(0, .39, .9, -4), .3, C); }
    for (const a of [74, -74, 142, -142]) { const [x, y, z] = pp(.41, a * RAD, .04); k.add('LowerTorso', cyl(.24, .26, .14, 12), Z, x, y, z, { ry: a, rx: 90, ...M, g: 0 }); if (!malo()) k.add('LowerTorso', ball(.2, .2, .12, 6), '#5CE0E6', x * 1.08, y, z * 1.08, { ry: a, ...G, g: 0 }); }
    // rękawice
    for (const [n, s] of STRONY) {
      if (!malo()) k.add(n + 'UpperArm', ball(.56, .6, .56, 10), F, s * .02, -.06, 0, { g: 0 });
      k.add(n + 'Hand', loft([[-.94, .2, .22, 0, .1], [-.88, .38, .4, 0, .08], [-.68, .53, .56, 0, .06], [-.42, .58, .63, 0, .05], [-.16, .5, .54, 0, .02], [.02, .37, .39]], gest(18, 11), { e: 2.2 }), C, s * .03, 0, 0, { ...G, g: .1 }).add(n + 'Hand', ball(.36, .66, .44, 9), C, -s * .4, -.42, .42, { rz: s * 10, rx: -12, ...G, g: .1 });
      k.add(n + 'Hand', loft([[-.04, .36, .38], [0, .43, .45], [.26, .45, .47], [.32, .38, .4]], gest(16, 9), { e: 2.2, d: 0 }), W, 0, 0, 0, { ...G, g: 0 }).add(n + 'Hand', loft([[.07, .455, .475], [.17, .46, .48]], gest(16, 9), { e: 2.2, d: 0, g: 0 }), Z, 0, 0, 0, { ...M, g: 0 }); if (!malo()) lapka(k, n + 'Hand', MX(s * .62, -.42, .06, 0, s * 90), .2, W);
    }
    // kask: skorupa dookoła głowy, gruby wałek nad oczami i na policzkach, z tyłu łapka
    k.add('Head', pole((u, v) => { const a = mix(.7, PI * 2 - .7, u), g = 1 - .1 * abs(v * 2 - 1) ** 2.4; return [potega(sin(a), .6) * 1 * g, mix(.18, 1.52, v), potega(cos(a), .6) * .93 * g - .02]; }, gest(24, 12), gest(5, 2), { gr: .2 }), C, 0, 0, 0, { ...G, g: .08 }).add('Head', rbox(1.84, .44, 1.68, .2), C, 0, 1.45, -.04, { ...G, g: 0 }).add('Head', rbox(.34, .1, 1.46, .045, 1), W, 0, 1.68, -.06, { ...G, g: 0 });
    k.add('Head', waz([[-.9, 1.42, .4], [-.82, 1.42, .74], [-.42, 1.33, .9], [0, 1.27, .93], [.42, 1.33, .9], [.82, 1.42, .74], [.9, 1.42, .4]], [.12, .19, .22, .22, .22, .19, .12], gest(16, 9), gest(10, 6)), C, 0, 0, 0, { ...G, g: 0 });
    for (const s of [1, -1]) k.add('Head', waz([[s * .84, 1.42, .72], [s * .87, 1, .8], [s * .87, .56, .78], [s * .66, .16, .74], [s * .34, .02, .7]], [.16, .19, .27, .22, .1], gest(9, 5), gest(10, 6)), C, 0, 0, 0, { ...G, g: 0 });
    k.add('Head', waz([[-.5, .06, .72], [0, -.08, .76], [.5, .06, .72]], .09, gest(8, 4), gest(6, 4)), W, 0, 0, 0, { ...G, g: 0 }); lapka(k, 'Head', MX(0, 1.32, 1.12, -8), .17, W); lapka(k, 'Head', MX(0, .84, -1.06, 0, 180), .34, W);
  } },

  // pistolet na wodę: zbiornik na plecach, okulary pływackie na czole
  splash: { futro: 'grey', ubierz(k, c) {
    const O = '#FF7A2A', Z = '#FFD23A', B = '#8FE3FF', N = '#2F8FD0', V = '#46C878', S = '#FF4F93', q = gest(22, 12); k.drop('LowerTorso', ...UDA); c.rest.Tail.x = .4; barki(c, .94);
    // kąpielówki
    k.add('LowerTorso', loft([[-.32, .68, .55], [-.22, .78, .64], [.12, .78, .63], [.36, .73, .57]], q, { e: 2.8 }), S, 0, 0, 0, { ...G, g: .06 }).add('LowerTorso', loft([[.24, .79, .64], [.27, .82, .66], [.4, .8, .64], [.42, .74, .58]], q, { e: 2.8, d: 0, g: 0 }), W, 0, 0, 0, { ...G, g: 0 });
    for (const [n, s] of STRONY) k.add(n + 'UpperLeg', loft([[-.38, .34, .37], [-.34, .37, .4], [.06, .33, .36]], gest(14, 8), { e: 2.6 }), S, s * .04, 0, 0, { ...G, g: 0 });
    // zbiornik na plecach: woda faluje w środku
    { const m = { in: MX(0, .4, -1.34) }, w = gest(20, 12); k.add('UpperTorso', rbox(.9, 1, .5, .14), '#33307A', 0, .34, -.66, G).add('UpperTorso', lathe([[.57, .1], [.58, .3], [.52, .56], [.3, .72], [0, .76]], w), B, 0, 0, 0, { ...G, ...m, g: 0 }).add('UpperTorso', lathe([[0, -.78], [.3, -.74], [.52, -.58], [.59, -.3]], w), N, 0, 0, 0, { ...G, ...m, g: 0 }).add('UpperTorso', pole((u, v) => { const a = -u * PI * 2, r = .595; return [cos(a) * r, mix(-.3, .2 + .09 * sin(a * 3), v), sin(a) * r]; }, w, 1, { zamk: 1 }), N, 0, 0, 0, { ...G, ...m, g: 0 });
      k.add('UpperTorso', tor(.6, .085, 24, 7), O, 0, -.44, 0, { rx: 90, ...G, ...m, g: 0 }).add('UpperTorso', tor(.57, .085, 24, 7), O, 0, .46, 0, { rx: 90, ...G, ...m, g: 0 }).add('UpperTorso', cyl(.24, .3, .24, 14), Z, 0, .84, 0, { ...G, ...m }).add('UpperTorso', cyl(.32, .32, .1, 14), O, 0, .98, 0, { ...G, ...m, g: 0 });
      if (!malo()) for (const [a, y, r] of [[200, -.1, .16], [250, .02, .12], [300, -.2, .18], [330, .06, .1], [275, -.28, .1]]) k.add('UpperTorso', ball(r, r, r * .6, 7), '#FFFFFF', cos(a * RAD) * .6, y, sin(a * RAD) * .6, { ry: 90 - a, ...G, ...m, g: 0 }); }
    for (const s of [1, -1]) k.add('UpperTorso', waz([[s * .4, .7, -.5], [s * .44, .92, -.2], [s * .46, .86, .3], [s * .46, .5, .54], [s * .5, .39, .53], [s * .67, .31, .2], [s * .64, .33, -.4]], .085, gest(16, 9), gest(7, 5)), Z, 0, 0, 0, { ...G, g: 0 }); if (!malo()) k.add('UpperTorso', rbox(1, .15, .12, .05, 1), Z, 0, .34, .56, { ...G, g: 0 }).add('UpperTorso', rbox(.24, .22, .16, .06, 1), O, 0, .34, .6, { ...G, g: 0 });
    // okulary na czole
    { const m = { in: MX(0, 1.42, .72, -30) }; for (const s of [1, -1]) k.add('Head', tor(.28, .1, 20, 7), Z, s * .36, 0, .04, { ...G, ...m, g: 0 }).add('Head', ball(.56, .56, .2, 11), N, s * .36, 0, .02, { ...G, ...m, g: 0 }).add('Head', box(.09, .22, .04), '#FFFFFF', s * .36 - .08, .05, .13, { rz: -28, ...L, ...m }); k.add('Head', rbox(.2, .12, .12, .04, 1), Z, 0, 0, .06, { ...G, ...m, g: 0 }); }
    k.add('Head', waz([[.62, 1.44, .66], [.88, 1.4, .3], [.9, 1.3, -.3], [.6, 1.24, -.8], [0, 1.22, -.86], [-.6, 1.24, -.8], [-.9, 1.3, -.3], [-.88, 1.4, .3], [-.62, 1.44, .66]], .08, gest(26, 12), gest(6, 5)), '#33307A', 0, 0, 0, { ...G, g: 0 });
    // pistolet: chwyt w łapie, korpus przed łapą, kula z wodą na wierzchu, całość wychylona na zewnątrz od głowy
    { const h = 'RightHand', m = { in: MX(0, -.16, 0, 14, -36, 6) }, a = { ...G, ...m, g: 0 }; k.add(h, rbox(.3, .7, .34, .1, 1), O, 0, -.18, 0, { ...G, ...m }).add(h, loft([[.18, .2, .22], [.26, .31, .33], [1.3, .33, .36], [1.52, .24, .26]], gest(14, 9), { e: 3 }), O, 0, 0, 0, { rx: 90, ...a }).add(h, cyl(.19, .23, 1.3, 14), Z, 0, .04, 2.1, { rx: 90, ...a }).add(h, cyl(.34, .2, .3, 14), S, 0, .04, 2.8, { rx: 90, ...a }).add(h, ball(.4, .4, .2, 8), N, 0, .04, 2.95, a);
      k.add(h, ball(0.688, 0.624, 0.816, 13), B, 0, 0.46, 1.12, a).add(h, ball(0.712, 0.4, 0.84, 12), N, 0, 0.364, 1.12, a).add(h, cyl(0.16, 0.192, 0.144, 10), Z, 0, 0.78, 1.12, a).add(h, cyl(.31, .31, .6, 14), V, 0, -.04, 2.02, { rx: 90, ...a });
      if (!malo()) { for (const z of [-.18, 0, .18]) k.add(h, tor(.31, .045, 14, 5), '#2F8743', 0, -.04, 2.02 + z, a); k.add(h, tor(.17, .05, 14, 6), Z, 0, -.38, .38, { ry: 90, ...a }).add(h, star(5, .24, .12, .74, .04, .03), Z, 0, 0, .86, { ry: 90, ...a }).add(h, kropla(.12), '#46B4FF', 0, -.36, 2.92, a); } }
  } },

  // królowa: korona, płaszcz z białym futerkiem, berło z rybą
  queen: { futro: 'white', ubierz(k, c) {
    const Z = '#FFC636', J = '#FFF1B8', F = '#8A4FD0', P = '#FF7AC8', R = '#F2384C', q = gest(24, 12); k.drop(...TULOW, ...UDA, ...LYDKI, 'Tail', 'TailTip'); uszy(c, .92, 1.16, -.08); barki(c, .98);
    // suknia ze złotym rąbkiem
    const SD = [[-.52, 1.06, .92, 0, .05], [-.4, 1.04, .9, 0, .05], [-.1, .95, .86, 0, .06], [.24, .8, .68], [.5, .7, .58]], pd = plat(SD, 2.4), ST = [[-.34, .7, .56], [0, .7, .56], [.5, .7, .55], [.82, .62, .46], [.95, .46, .32]], pt = plat(ST, 2.8);
    k.add('UpperTorso', loft(ST, q, { e: 2.8, d: 0 }), P, 0, 0, 0, { ...G, g: 0 }).add('LowerTorso', loft(SD, q, { e: 2.4 }), P, 0, 0, 0, { ...G, g: .06 }).add('LowerTorso', loft([[-.56, 1.07, .93, 0, .05], [-.54, 1.12, .98, 0, .05], [-.42, 1.1, .96, 0, .05], [-.4, 1.04, .9, 0, .05]], q, { e: 2.4, d: 0, g: 0 }), Z, 0, 0, 0, M).add('LowerTorso', loft([[.24, .77, .65], [.28, .83, .7], [.42, .79, .67], [.46, .72, .6]], q, { e: 2.6, d: 0, g: 0 }), Z, 0, 0, 0, M);
    k.add('LowerTorso', pole((u, v) => pd(mix(-.42, .3, v), (u * 2 - 1) * mix(.52, .3, v), .035), gest(8, 4), gest(5, 2), { gr: .05 }), W, 0, 0, 0, { ...G, g: 0 }); for (const [y, r] of [[-.22, .15], [.06, .12]].slice(0, gest(2, 1))) { const [x, a, z] = pd(y, 0, .08); k.add('LowerTorso', serce(r, .14), '#FF4F93', x, a, z, { rx: -18, ...G, g: 0 }); }
    // płaszcz: zewnątrz fiolet, w środku róż, brzeg z futerka w czarne kropki
    const nu = gest(14, 9), nv = gest(7, 4), fala = (u, v) => { const x = u * 2 - 1, w = mix(.8, 1.62, v ** .75), z = -.52 - .88 * v ** 1.15 + .52 * x * x * (1 - v * .2) + .07 * v * cos(x * PI * 3); return [x * w, .84 - v * 1.66, z]; };
    dziel(k, 'UpperTorso', pole(fala, nu, nv, { gr: .1 }), ['#C23F9E', F], a => Math.floor(a / (nu * nv)) === 0 ? 1 : 0, 0, 0, 0, { ...G, g: 0 });
    { const B = [], n = gest(5, 3); for (let i = 1; i <= n; i++) B.push(fala(0, i / n)); for (let i = 1; i < gest(8, 5); i++) B.push(fala(i / gest(8, 5), 1)); for (let i = n; i >= 1; i--) B.push(fala(1, i / n)); k.add('UpperTorso', waz(B, .15, gest(34, 18), gest(8, 5), malo() ? null : (t, u) => 1 + .1 * sin(u * 90 + t)), W, 0, 0, 0, { g: 0 }); const C = new THREE.CatmullRomCurve3(B.map(p => new THREE.Vector3(...p))), m = gest(15, 8); for (let i = 0; i < m; i++) { const p = C.getPointAt((i + .5) / m); k.add('UpperTorso', malo() ? osmio(.1) : ball(.15, .24, .15, 6), I, p.x + Math.sign(p.x) * .02, p.y + .05, p.z + (i % 2 ? .1 : -.11), { g: 0 }); } }
    // kołnierz z futerka i serce z klejnotu
    k.add('UpperTorso', tor(.74, .27, 28, 10), W, 0, .8, -.02, { rx: 82, s: [1.06, .88, 1], g: 0 }); for (let i = 0; i < gest(11, 7); i++) { const a = (i + .5) / gest(11, 7) * PI * 2 + PI / 2; k.add('UpperTorso', malo() ? osmio(.1) : ball(.14, .22, .14, 6), I, cos(a) * .92, .86 + (i % 2) * .1 - .1 * sin(a), sin(a) * .8 - .02, { rz: -cos(a) * 40, rx: sin(a) * 40, g: 0 }); }
    k.add('UpperTorso', serce(.34, .3), Z, 0, .5, .78, { rx: -6, ...M, g: 0 }).add('UpperTorso', serce(.25, .3), R, 0, .5, .84, { rx: -6, ...G, g: 0 });
    // korona: falisty brzeg, perły na czubkach, klejnoty w obręczy
    { const n = gest(32, 16), h = (u) => .3 + .52 * abs(cos(u * PI * 8)) ** 1.6 + (1 + cos(u * PI * 2)) * .1, ko = (u, v, o = 0) => { const a = u * PI * 2, r = .74 + .26 * v + o; return [sin(a) * r, 1.36 + v * h(u), cos(a) * r * .92 - .02]; };
      k.add('Head', pole((u, v) => ko(1 - u, 1 - v), n, gest(3, 2), { zamk: 1, gr: .09 }), Z, 0, 0, 0, M).add('Head', tor(.79, .1, 26, 7), J, 0, 1.42, -.02, { rx: 90, s: [1, .92, 1], ...M }).add('Head', ball(1.36, 1.1, 1.26, 11), F, 0, 1.5, -.02, { ...G, g: 0 });
      for (let i = 0; i < 8; i++) { const [x, y, z] = ko(i / 8, 1); k.add('Head', ball(.21, .21, .21, gest(8, 5)), W, x, y + .04, z, { ...G, g: 0 }); if (i && (!malo() || i % 2 === 0)) { const [a, b, e] = ko(i / 8, .42, .06); k.add('Head', kam(.1, .13), ['#5CE0E6', R, '#46C878'][i % 3], a, b, e, { ry: i * 45, ...G, g: 0 }); } } k.add('Head', serce(.24, .24), R, 0, 1.76, .87, { rx: 12, ...G, g: 0 }); }
    // rzęsy i pieprzyk
    if (!malo()) { for (const s of [1, -1]) for (const [x, y, a] of [[.62, 1.12, 50], [.68, 1, 68]]) k.add('Head', rbox(.17, .045, .05, .02, 1), I, s * x, y, .765, { rz: s * (90 - a), g: 0 }); k.add('Head', ball(.06, .06, .04, 6), I, .36, .34, .81, { g: 0 }); }
    // berło trzymane za koniec, na nim ryba (płasko, żeby było ją widać z góry i z przodu)
    const be = MX(0, -.17, 0, 10, -22).multiply(MX(0, 0, 0, 90)), bm = { in: be }; belka(k, 'RightHand', [0, -.56, 0], [0, 1.5, 0], .085, .085, Z, { ...M, ...bm }, 10); k.add('RightHand', ball(.3, .3, .3, 9), R, 0, -.6, 0, { ...G, ...bm, g: 0 }).add('RightHand', tor(.13, .06, 12, 5), J, 0, .62, 0, { rx: 90, ...M, ...bm }).add('RightHand', lathe([[.08, 0], [.26, .16], [.3, .3], [.12, .32]], gest(12, 7)), Z, 0, 1.36, 0, { ...M, ...bm });
    { const m = { in: be.clone().multiply(MX(.2, 1.96, 0, 0, 0, 6)) }, A = '#46B4FF', B = '#2F8FD0'; k.add('RightHand', loft([[-.62, .05, .04], [-.5, .2, .14], [-.15, .4, .24], [.2, .4, .24], [.48, .26, .17], [.62, .06, .05]], gest(12, 8)), A, 0, 0, 0, { rz: -90, ...G, ...m, g: 0 }).add('RightHand', ball(.76, .34, .5, 8), '#EAF7FF', .06, -.2, 0, { ...G, ...m, g: 0 }); for (const s of [1, -1]) k.add('RightHand', loft([[0, .08, .07], [.24, .2, .07], [.46, .16, .05], [.54, .03, .02]], gest(8, 6)), B, -.5, 0, 0, { rz: 90 - s * 38, ...G, ...m, g: 0 }).add('RightHand', ball(.17, .18, .09, 7), W, .32, .08, s * .2, { ...G, ...m, g: 0 }).add('RightHand', ball(.1, .11, .06, 6), I, .34, .08, s * .245, { ...G, ...m, g: 0 }); k.add('RightHand', loft([[0, .3, .08], [.2, .2, .06, -.08], [.3, .05, .03, -.14]], gest(8, 6)), B, -.02, .34, 0, { ...G, ...m, g: 0 }); }
  } },

  // spa: szlafrok, turban z ręcznika, ogórek na oczach, zielona maseczka
  spa: { futro: 'calico', oczy: { r: .4, z: .7, blik: false }, ubierz(k, c, f) {
    const P = '#FF9CC6', D = '#FF6FAE', J = '#FFE1E8', T = '#8FE3C8', q = gest(24, 12); k.drop(...TULOW, ...UDA, ...LYDKI, ...RAMIONA, 'LeftFoot', 'RightFoot'); uszy(c, .95, 1, -.04); barki(c, .98); c.rest.Tail.set(.1, -.3, -.88);
    // szlafrok: zakładka, szalowy kołnierz, pasek
    const SD = [[-.52, 1, .93, 0, -.05], [-.4, 1.01, .94, 0, -.05], [-.1, .94, .86, 0, -.05], [.2, .85, .74, 0, -.01], [.5, .78, .66]], pd = plat(SD, 2.6), ST = [[-.34, .78, .66], [.1, .8, .68], [.52, .78, .63], [.84, .64, .48], [.96, .46, .32]], pt = plat(ST, 2.8);
    k.add('UpperTorso', loft(ST, q, { e: 2.8, d: 0 }), P, 0, 0, 0, { g: 0 }).add('LowerTorso', loft(SD, q, { e: 2.6 }), P, 0, 0, 0, { g: .08 }).add('LowerTorso', loft([[-.56, 1, .93, 0, -.05], [-.54, 1.07, 1, 0, -.05], [-.38, 1.06, .99, 0, -.05], [-.36, 1, .93, 0, -.05]], q, { e: 2.6, d: 0, g: 0 }), J, 0, 0, 0, { g: 0 });
    { const a = [[-.5, .3], [-.34, .34], [-.1, .36], [.14, .34], [.3, .26]].map(([y, x]) => pd(y, x, .03)); k.add('LowerTorso', waz(a, .1, gest(8, 4), gest(7, 5)), J, 0, 0, 0, { g: 0 }); }
    for (const s of [1, -1]) { const a = [[.94, 2.5, .02], [.86, 1.5, .06], [.72, .92, .08], [.52, .54, .08], [.34, .28, .04], [.17, .14, -.08]].map(([y, x, o]) => pt(y, s * x, o)); k.add('UpperTorso', waz(a, [.14, .17, .19, .18, .15, .11], gest(12, 7), gest(9, 5)), J, 0, 0, 0, { g: 0 }); }
    k.add('LowerTorso', loft([[.24, .82, .7], [.28, .9, .78], [.44, .88, .76], [.48, .8, .68]], q, { e: 2.6, d: 0, g: 0 }), D, 0, 0, 0, { g: 0 }); { const m = { in: MX(-.24, .36, .82, 0, -12) }; k.add('LowerTorso', ball(.34, .32, .28, 9), D, 0, 0, 0, { ...m, g: 0 }); for (const s of [1, -1]) k.add('LowerTorso', ball(.42, .3, .2, 8), D, s * .27, .06, 0, { rz: s * 22, ...m, g: 0 }).add('LowerTorso', rbox(.17, .56, .1, .045, 1), D, s * .13, -.34, .08, { rz: s * 13, rx: -20, ...m, g: 0 }); }
    { const [x, y, z] = pd(-.1, .84, .03); k.add('LowerTorso', serce(.2, .14), W, x, y, z, { ry: 48, rx: -12, ...G, g: 0 }); }
    // szerokie rękawy i kapcie-króliczki
    for (const [n, s] of STRONY) { k.add(n + 'UpperArm', cap(.31, .2, 12), P, 0, -.1, 0, { g: 0 }).add(n + 'LowerArm', loft([[-.34, .34, .35], [-.1, .32, .33], [.12, .28, .29]], gest(14, 8)), P, 0, 0, 0, { g: 0 }).add(n + 'LowerArm', tor(.31, .1, 16, 7), J, 0, -.3, 0, { rx: 90, g: 0 });
      c.rest[n + 'UpperLeg'].z = -.14; k.add(n + 'Foot', rbox(.62, .34, .92, .16), W, 0, 0, .14, { g: .06 }); if (!malo()) { for (const x of [1, -1]) k.add(n + 'Foot', cap(.08, .26, 7), W, x * .15, .23, .12, { rx: -62, rz: -x * 12, g: 0 }).add(n + 'Foot', ball(.07, .09, .05, 6), I, x * .13, .05, .6, { ...G, g: 0 }); k.add(n + 'Foot', ball(.11, .09, .08, 6), D, 0, -.03, .61, { ...G, g: 0 }); } }
    // turban: skręcone fałdy, pas nad czołem, podwinięty koniec
    { const n = gest(24, 12), m = gest(9, 5), fa = gest(6, 4), R = [.98, 1.1, 1.16, 1.1, .92, .62, .16]; dziel(k, 'Head', pole((u, v) => { const a = -u * PI * 2 + v * 1.7, r = naLiscie(R, v) * (1 + .055 * cos(u * PI * 2 * fa) * (1 - v * .6)); return [cos(a) * r * .98, 1.1 + 1.5 * v - .1 * v * v, sin(a) * r * .94 - .06 - .5 * v ** 1.6]; }, n, m, { zamk: 1 }), [W, T], a => Math.floor((a % n) / (n / fa)) % 2 && a % n % (n / fa) < n / fa / 2 ? 1 : 0, 0, 0, 0, { ...G, g: 0 });
      k.add('Head', tor(.96, .19, 28, 9), W, 0, 1.26, -.06, { rx: 97, s: [1.02, .96, 1], ...G, g: 0 }).add('Head', ball(.62, .42, .46, 9), T, .02, 2.42, -.62, { rx: -30, ...G, g: 0 }); if (!malo()) k.add('Head', tor(.98, .05, 28, 5), T, 0, 1.27, .01, { rx: 97, s: [1.13, 1.06, 1], ...G, g: 0 }); }
    // maseczka na pyszczku i ogórek na oczach
    for (const p of k.parts) if (p.bone === 'Head') { const z = p.m.elements[14], h = p.c.getHexString(); if (z > .69 && z < .71 && h === 'e88a3a') p.m.elements[14] = .62; if (abs(z - .72) < .001 && abs(p.m.elements[12]) < .01) { p.c.set('#7BD07C'); p.mat = 'gloss'; } }
    k.add('Head', pole((u, v) => { const x = u * 2 - 1, y = v * 2 - 1, r = 1 / Math.max(1, Math.hypot(x, y) ** .55), f = 1 + .05 * sin(Math.atan2(y, x) * 7); return [x * .76 * r * f, .62 + y * .58 * r * f, .772 - .03 * (x * x + y * y)]; }, gest(12, 6), gest(8, 5), { gr: .05 }), '#7BD07C', 0, 0, 0, { ...G, g: 0 });
    for (const s of [1, -1]) { const m = { in: MX(s * .4, .9, .81, -4, s * 6) }; k.add('Head', cyl(.33, .33, .1, 18), '#2F8743', 0, 0, 0, { rx: 90, ...G, ...m, g: 0 }).add('Head', cyl(.285, .285, .13, 18), '#FFF3DC', 0, 0, 0, { rx: 90, ...G, ...m, g: 0 }); for (let i = 0; i < gest(6, 4); i++) { const a = i / gest(6, 4) * PI * 2 + s * .3; k.add('Head', malo() ? box(.07, .11, .15) : ball(.075, .13, .05, 6), '#8FC94A', cos(a) * .15, sin(a) * .15, malo() ? 0 : .065, { rz: a / RAD - 90, ...G, ...m, g: 0 }); } }
  } },

  // kosmita: czułki, srebrny kombinezon, wielkie czarne gogle i talerz latający wokół pasa
  alien: { futro: 'kaktus', oczy: { r: .4, z: .7, blik: false }, ubierz(k, c) {
    const S = '#D7E3EE', S2 = '#8FA2B5', N = '#08060C', C = '#5CE0E6', q = gest(22, 12); k.drop(...TULOW, ...UDA, ...LYDKI, ...RAMIONA, 'LeftFoot', 'RightFoot'); c.rest.UpperTorso.y += .54; c.rest.Tail.set(.1, .52, -.5); c.rest.LeftUpperLeg.set(.36, .02, 0); c.rest.RightUpperLeg.set(-.36, .02, 0); barki(c, .94, .86);
    // kombinezon
    k.add('UpperTorso', loft([[-.5, .6, .5], [-.2, .68, .56], [.3, .74, .58], [.7, .68, .52], [.94, .48, .36]], q, { e: 2.8 }), S, 0, 0, 0, { ...M, g: 0 }).add('UpperTorso', tor(.6, .13, 24, 8), S2, 0, .84, 0, { rx: 90, s: [1, .84, 1], ...M, g: 0 }).add('UpperTorso', cyl(.27, .3, .12, 18), S2, 0, .38, .58, { rx: 90, ...M, g: 0 }).add('UpperTorso', ball(.4, .4, .2, 10), '#46E07A', 0, .38, .63, L); if (!malo()) for (const s of [1, -1]) k.add('UpperTorso', cap(.045, .5, 5), S2, s * .46, .34, .55, { rz: s * 10, ry: s * 18, ...M, g: 0 });
    for (const [n, s] of STRONY) { k.add(n + 'UpperArm', cap(.255, .22, 12), S, 0, -.08, 0, { ...M, g: 0 }).add(n + 'LowerArm', cap(.245, .14, 12), S, 0, -.1, 0, { ...M, g: 0 }).add(n + 'LowerArm', cyl(.3, .3, .14, 14), C, 0, -.28, 0, { ...G, g: 0 }); if (!malo()) k.add(n + 'UpperArm', ball(.56, .4, .54, 9), S2, 0, .02, 0, { ...M, g: 0 });
      k.add(n + 'UpperLeg', cap(.24, .3, 10), S, 0, -.14, 0, { ...M, g: 0 }).add(n + 'LowerLeg', cap(.24, .14, 10), S, 0, -.1, 0, { ...M, g: 0 }).add(n + 'Foot', rbox(.56, .34, .84, .16), S2, 0, -.02, .12, { ...M, g: 0 }).add(n + 'LowerLeg', cyl(.29, .29, .12, 14), C, 0, -.16, 0, { ...G, g: 0 }); }
    // talerz: kołnierz stoi, spodek ze światełkami kręci się i kołysze
    k.add('LowerTorso', tor(.82, .27, 26, 9), '#33307A', 0, .16, 0, { rx: 90, ...G, g: 0 }).add('LowerTorso', ball(1.5, 1.1, 1.3, 11), '#33307A', 0, .06, 0, { ...G, g: 0 });
    c.kosci = { Dysk: ['LowerTorso', 0, 0, 0] }; const w = gest(38, 42); k.add('Dysk', lathe([[.94, -.16], [1.2, -.3], [1.6, -.2], [1.92, -.05], [1.98, .02], [1.92, .08], [1.56, .17], [1.16, .28], [.94, .22]], w), S, 0, 0, 0, { ...M, g: 0 }).add('Dysk', tor(1.06, .12, gest(28, 36), 7), C, 0, .27, 0, { rx: 90, ...G, g: 0 }).add('Dysk', tor(1.95, .07, w, 5), S2, 0, .02, 0, { rx: 90, ...M, g: 0 });
    { const n = gest(10, 8), K = ['#FFD23A', '#FF7AC8', '#46E07A', '#5FDFFF']; for (let i = 0; i < n; i++) { const a = i / n * PI * 2; k.add('Dysk', ball(.3, .22, .3, gest(8, 5)), K[i % (malo() ? 4 : 2)], cos(a) * 1.6, .16, sin(a) * 1.6, L); } k.add('Dysk', tor(1.36, .08, gest(30, 36), 5), '#FFF0C8', 0, -.27, 0, { rx: 90, ...L }); }
    // pistolet laserowy: kula, trzy pierścienie i świecąca końcówka
    { const h = 'RightHand', m = { in: MX(0, -.16, 0, 10, -22) }, a = { ...G, ...m, g: 0 }; k.add(h, rbox(.28, .62, .32, .1, 1), '#33307A', 0, -.12, 0, { ...G, ...m }).add(h, ball(.62, .64, 1, 13), '#8A4FD0', 0, 0, .66, a).add(h, cyl(.12, .18, .9, 12), S, 0, 0, 1.46, { rx: 90, ...M, ...m, g: 0 }).add(h, ball(.36, .36, .36, 10), '#46E07A', 0, 0, 1.94, { ...L, ...m }).add(h, loft([[0, .09, .36], [.24, .07, .22, 0, -.1], [.4, .04, .08, 0, -.22]], gest(10, 7)), '#FF7AC8', 0, .27, .6, a);
      for (const [z, r] of [[1.16, .27], [1.4, .23], [1.64, .19]].slice(0, gest(3, 2))) k.add(h, tor(r, .06, 18, 6), C, 0, 0, z, a); if (!malo()) for (const s of [1, -1]) k.add(h, ball(.09, .26, .26, 8), '#FFD23A', s * .3, 0, .66, a); }
    // gogle
    for (const s of [1, -1]) { const m = { in: MX(s * .41, .92, .75, -4, s * 10, s * 24) }; k.add('Head', ball(.86, .66, .4, 14), N, 0, 0, 0, { ...G, ...m, g: 0 }).add('Head', tor(.4, .06, 24, 6), S, 0, 0, .03, { s: [1.08, .84, 1], ...M, ...m, g: 0 }).add('Head', ball(.2, .13, .08, 7), '#FFFFFF', -.14, .14, .17, { rz: 20, ...L, ...m }); if (!malo()) k.add('Head', ball(.09, .07, .06, 6), '#FFFFFF', .12, -.12, .18, { ...L, ...m }).add('Head', rbox(.12, .24, 1.1, .05, 1), S2, s * .86, 1, .2, { ...M, g: 0 }); }
    // czułki
    for (const s of [1, -1]) k.add('Head', waz([[s * .2, 1.44, .06], [s * .24, 1.86, .1], [s * .44, 2.2, .18], [s * .66, 2.36, .3]], [.075, .06, .055, .055], gest(10, 5), gest(6, 4)), '#2F8743', 0, 0, 0, { ...G, g: 0 }).add('Head', ball(.4, .4, .4, 11), '#FF7AC8', s * .74, 2.42, .34, L);
  } },

  // papryczka: kaptur z szypułką, czerwony strój, płomyk na końcu ogona
  chili: { futro: 'orange', ubierz(k, c) {
    const R = '#F2384C', D = '#C22640', V = '#3C9A4C', V2 = '#8FC94A', q = gest(22, 12); k.drop('LeftEar', 'RightEar', 'Tail', 'TailTip', ...TULOW, ...RAMIONA, ...UDA, ...LYDKI); bez(k, (p, x, y, z) => p.bone === 'Head' && z < .5 && p.c.getHexString() === 'cf571a'); wasy(k); barki(c, .92);
    kaptur(k, R, '#8E1F2E', D, { r: 1.4, ot: 1.16, y: .84, z: -.12, s: [1, 1.1, .98] });
    // czubek papryki wygięty na bok, zielony kielich i szypułka
    { const ST = [[1.4, 1.24, .95, 0, -.38], [1.8, 1.12, .87, .01, -.31], [2.14, .98, .81, .04, -.24], [2.44, .84, .75, .1, -.21], [2.74, .67, .63, .19, -.24], [2.96, .47, .45, .27, -.27], [3.06, .26, .25, .3, -.28]], pt = plat(ST, 2), n = gest(30, 18); k.add('Head', loft(ST, q), R, 0, 0, 0, { ...G, g: 0 });
      k.add('Head', pole((u, v) => { const a = -u * PI * 2, j = Math.round(v * 4), d = .2 + .44 * abs(cos(a * 3)) ** .7; if (j < 3) return pt(2.98 - d * [1, .5, 0][j], a, [.05, .08, .07][j]); return [.3 + sin(a) * [.25, .06][j - 3], [3.12, 3.16][j - 3], -.28 + cos(a) * [.25, .06][j - 3]]; }, n, 4, { zamk: 1, odw: 1, gr: .07 }), V, 0, 0, 0, { ...G, g: 0 });
      k.add('Head', waz([[.29, 3.02, -.28], [.32, 3.4, -.28], [.48, 3.72, -.26], [.84, 3.92, -.22]], [.19, .13, .12, .18], gest(10, 5), gest(9, 6)), V, 0, 0, 0, { ...G, g: 0 }).add('Head', ball(.3, .16, .3, 8), V2, .88, 3.93, -.215, { rz: -64, ...G, g: 0 }); }
    // uszy pod kapturem, groźne brwi
    for (const s of [1, -1]) { k.add('Head', tri(.86, .8, .44, .2, .14), R, s * .92, 1.62, -.1, { rz: -s * 34, ...G, g: 0 }).add('Head', tri(.44, .44, .08, .1, .02), '#FF6B5E', s * .97, 1.7, .115, { rz: -s * 34, ...G, g: 0 }).add('Head', rbox(.5, .15, .16, .06, 1), '#8A5528', s * .42, 1.24, .79, { rz: s * 20, g: 0 }); }
    // strój
    k.add('UpperTorso', loft([[-.4, .72, .6], [0, .82, .68], [.44, .84, .68], [.8, .68, .52], [.96, .48, .34]], q, { e: 2.4 }), R, 0, 0, 0, { ...G, g: 0 }).add('LowerTorso', loft([[-.36, .46, .4], [-.28, .62, .54], [-.04, .8, .68], [.26, .84, .7], [.44, .8, .66]], q, { e: 2.4 }), R, 0, 0, 0, { ...G, g: 0 }); if (!malo()) k.add('UpperTorso', ball(.2, .66, .1, 8), '#FF6B5E', -.4, .38, .62, { rz: -8, ry: -26, ...G, g: 0 });
    for (const [n, s] of STRONY) { k.add(n + 'UpperArm', cap(.27, .22, 12), R, 0, -.08, 0, { ...G, g: 0 }).add(n + 'LowerArm', cap(.265, .16, 12), R, 0, -.1, 0, { ...G, g: 0 }).add(n + 'LowerArm', tor(.25, .07, 14, 6), V, 0, -.29, 0, { rx: 90, ...G, g: 0 }).add(n + 'UpperLeg', cap(.3, .16, 12), R, 0, -.1, 0, { ...G, g: 0 }).add(n + 'LowerLeg', cyl(.3, .3, .3, 14), R, 0, -.06, 0, { ...G, g: 0 }).add(n + 'LowerLeg', tor(.29, .07, 14, 6), V, 0, -.2, 0, { rx: 90, ...G, g: 0 }); }
    // ogon: szpic papryki z ogniem
    c.rest.Tail.set(0, -.3, -.56); k.add('Tail', waz([[0, .16, .3], [0, .02, -.2], [.12, -.04, -.7], [.4, .06, -1.16]], [.5, .44, .34, .26], gest(9, 5), gest(12, 7)), R, 0, 0, 0, { ...G, g: 0 }); c.rest.TailTip.set(.4, .06, -1.16); k.add('TailTip', waz([[-.06, -.02, .1], [.16, .1, -.14], [.4, .44, -.24], [.46, .86, -.2]], [.255, .23, .16, .08], gest(9, 5), gest(11, 7)), R, 0, 0, 0, { ...G, g: 0 });
    const b = malo() ? 'TailTip' : 'Plomien', o = malo() ? [.47, .8, -.2] : [0, 0, 0]; if (!malo()) c.kosci = { Plomien: ['TailTip', .47, .8, -.2] };
    k.add(b, lathe(malo() ? [[0, -.1], [.3, .04], [.36, .3], [.22, .7], [0, 1.2]] : [[0, -.1], [.2, -.04], [.33, .12], [.37, .32], [.31, .54], [.2, .76], [.09, .98], [0, 1.2]], gest(13, 8)), '#FF6A12', ...o, { s: [1.1, 1, .62], ...L }).add(b, lathe([[0, -.06], [.2, .02], [.28, .2], [.24, .38], [.13, .62], [0, .88]], gest(11, 6)), '#FFD23A', ...o, { s: [.96, .92, 1.1], ...L }); if (!malo()) k.add(b, lathe([[0, 0], [.2, .1], [.2, .3], [.08, .56], [0, .74]], 9), '#FF8A1E', .2, .04, -.02, { rz: -24, ...L }).add(b, lathe([[0, 0], [.18, .1], [.18, .28], [.06, .5], [0, .64]], 9), '#FF8A1E', -.2, .06, -.02, { rz: 26, ...L }).add(b, ball(.24, .36, .6, 8), '#FFF3B0', 0, .16, 0, L);
  } },
};

for (const d of Object.values(KOTY3)) { const f = d.ubierz; d.ubierz = (k, c, q) => { f(k, c, q); lekko(k); }; }
