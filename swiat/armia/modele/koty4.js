// Dwanaście kotów z pudeł ogrodu i kliniki (pszczoła, żaba, muchomor, słonecznik, strach na wróble, jednorożec; mumia, szkielet, doktor, robot, wampir, faraon) i dwa pudła: donica i transporterek.
// Zapis jak w koty3.js, przód = +Z. Kości dodatkowe: Skrzydla (pszczoła), Orbita (jednorożec, faraon).
import { THREE, mix, sin, cos, PI, abs, malo, box, rbox, ball, cyl, cap, tor, lathe, slab, tri, poly, star, roundPoly, belka, G, M, L, Kit, FUTRA } from './bryly.js';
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
  for (const e of [0, 1]) if (r[e ? r.length - 1 : 0] > (malo() ? .03 : .008)) { const v = V.length / 3, w = e * q * m * 3, c = C.getPointAt(e); for (let s = 0; s < m * 3; s++) V.push(V[w + s]); V.push(c.x, c.y, c.z); for (let s = 0; s < m; s++) e ? F.push(v + m, v + s, v + (s + 1) % m) : F.push(v + m, v + (s + 1) % m, v + s); }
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

/* ------------------------------------------------------------------ dodatki tej partii */
Object.assign(FUTRA, {
  pszczola: { fur: '#FFD23A', dark: '#3A2417', light: '#FFF3DC', paw: '#33262D', tip: '#33262D', tabby: 1 },
  ziarno: { fur: '#8C5A33', dark: '#5A2A18', light: '#F1D2A2', paw: '#F1D2A2', tip: '#F1D2A2' },
  noc: { fur: '#2C2E44', dark: '#1D1E2E', light: '#FBF6EC', paw: '#2C2E44', tip: '#FBF6EC' },
  papier: { fur: '#FFF6EA', dark: '#E3D7C8', light: '#FFFFFF', paw: '#FFF6EA', tip: '#FFF6EA' },
  wampir: { fur: '#867D92', dark: '#3A3745', light: '#F1ECEA', paw: '#F1ECEA', tip: '#3A3745' },
  piasek: { fur: '#D79A5C', dark: '#8A5528', light: '#FFE1A0', paw: '#D79A5C', tip: '#8A5528' },
});
// liść albo płatek: nasada w punkcie 0, rośnie w górę (+Y), wygina się do przodu (+Z)
const lisc = (l, w, ug = .2, fald = .25, nv = gest(6, 4), sz = .8, gr = .07) => pole((u, v) => { const x = (u * 2 - 1) * Math.max(.03, w * Math.max(0, sin(PI * v ** sz)) ** .8); return [x, v * l, ug * l * v * v + abs(x) * fald]; }, gest(4, 2), nv, { gr });
// kępka słomy: stożki rozłożone wokół +Y miejsca m
const sloma = (k, b, m, n, l, roz, C = ['#FFD23A', '#F2B91E', '#FFE1A0'], r = .1) => { for (let i = 0; i < n; i++) { const a = i * 2.39996, t = roz * Math.sqrt((i + .5) / n), h = l * (1 - .3 * ((i * .618) % 1)); k.add(b, lathe([[r * .75, 0], [r, h * .3], [r * .55, h * .8], [0, h]], gest(5, 4)), C[i % C.length], 0, 0, 0, { ...G, g: .2, in: m.clone().multiply(MX(0, 0, 0, 0, a / RAD)).multiply(MX(0, 0, 0, t)) }); } };
// kratka na płacie materiału: pole pomalowane w szachownicę
const krata = (k, b, fn, nu, nv, C, o = {}) => dziel(k, b, pole(fn, nu, nv, { gr: o.gr || .05 }), C, f => { const n = nu * nv; if (f >= n * 2) return 0; const t = f % n; return C.length > 2 ? ((t % nu) % 2 + Math.floor(t / nu) % 2) : (t % nu + Math.floor(t / nu)) % 2; }, 0, 0, 0, { g: 0, ...o });

/* ------------------------------------------------------------------ ogród */
export const KOTY4 = {
  // pszczoła: pasiasty odwłok z żądłem, skrzydełka, czułki
  bee: { futro: 'pszczola', ubierz(k, c) {
    const Z = '#FFD23A', C = '#2B1A24', B = '#EAF7FF', q = gest(24, 13), n = gest(16, 10), m = gest(18, 10); k.drop(...TULOW, 'Tail', 'TailTip'); barki(c, .86);
    dziel(k, 'UpperTorso', loft([[-.42, .64, .57], [-.24, .67, .59], [.04, .7, .61], [.32, .71, .6], [.5, .69, .57], [.8, .58, .46], [.94, .42, .3]], q, { e: 2.4 }), [Z, C], f => { const i = Math.floor(f / q); return i === 1 || i === 3 ? 1 : 0; }, 0, 0, 0, { g: 0 });
    dziel(k, 'LowerTorso', waz([[0, .24, .44], [0, .24, .22], [0, .26, -.2], [0, .3, -.8], [0, .2, -1.36], [0, .02, -1.78]], [.24, .6, .7, .74, .56, .12], n, m), [Z, C], f => { const i = Math.floor(f / m); return i < n && (malo() ? i % 3 === 1 : i % 5 > 2) ? 1 : 0; }, 0, 0, 0, { ...G, g: 0 });
    k.add('LowerTorso', lathe([[.14, 0], [.11, .2], [.04, .44], [0, .56]], gest(9, 6)), C, 0, .06, -1.72, { rx: -108, ...G, g: 0 });
    // puchaty kołnierz
    for (let i = 0; i < gest(11, 7); i++) { const a = i / gest(11, 7) * PI * 2; k.add('UpperTorso', ball(gest(.44, .56), .36, gest(.4, .5), 7), i % 2 ? '#FFF3DC' : W, sin(a) * .56, .82, cos(a) * .46, { g: 0 }); }
    // skrzydełka: osobna kość, można nimi bzyczeć
    c.kosci = { Skrzydla: ['UpperTorso', 0, .6, -.62] };
    for (const s of [1, -1]) for (const [w, h, x, y, a] of [[1.12, 2.1, .08, 1.02, 40], [.86, 1.36, .08, .66, 96]]) { const o = { in: MX(s * x, 0, a > 60 ? -.08 : 0, -20, 0, -s * a), ...G, g: 0 }; k.add('Skrzydla', ball(w, h, .1, gest(13, 9)), B, 0, y, 0, o).add('Skrzydla', tor(.5, .04, gest(22, 14), 5), '#8FE3FF', 0, y, 0, { ...o, s: [w, h, 1.7] }); if (!malo()) for (const r of [-16, 0, 16]) k.add('Skrzydla', ball(.05, h * .62, .13, 6), '#8FE3FF', sin(-r * RAD) * h * .34, y - h * .12, 0, { ...o, rz: r }); }
    // czułki
    for (const s of [1, -1]) k.add('Head', waz([[s * .24, 1.42, .3], [s * .3, 1.9, .42], [s * .44, 2.22, .66], [s * .66, 2.3, .92]], [.07, .06, .05, .05], gest(9, 5), gest(6, 4)), C, 0, 0, 0, { ...G, g: 0 }).add('Head', ball(.32, .32, .32, gest(10, 7)), C, s * .7, 2.3, .96, { ...G, g: 0 });
  } },

  // żaba: kaptur z wielkimi oczami na czubku, żółty brzuch
  frog: { futro: 'cream', ubierz(k, c) {
    const V = '#4FB35A', V2 = '#8FC94A', J = '#FFD23A', q = gest(24, 13), o = { ...G, g: 0 }; k.drop('LeftEar', 'RightEar', ...TULOW, ...UDA, ...LYDKI, ...RAMIONA, 'LeftHand', 'RightHand', 'LeftFoot', 'RightFoot'); wasy(k); barki(c, 1);
    kaptur(k, V, '#1F5E30', V2, { r: 1.4, ot: 1.14, y: .88, z: -.1, s: [1.14, 1, .95] });
    for (const s of [1, -1]) { k.add('Head', ball(1.12, 1.12, 1, gest(14, 9)), V, s * .76, 2.08, .12, o).add('Head', ball(.9, .9, .5, gest(13, 8)), W, s * .77, 2.14, .44, o).add('Head', ball(.46, .54, .2, gest(10, 7)), I, s * .74, 2.14, .66, o).add('Head', ball(.17, .2, .08, 6), '#ffffff', s * .74 - .08, 2.26, .75, L); k.add('Head', ball(.12, .1, .08, 6), '#1F5E30', s * .2, 2.0, .92, o); }
    // lilia wodna między oczami
    for (let i = 0; i < gest(7, 5); i++) k.add('Head', ball(.24, .52, .12, 7), i % 2 ? '#FF7AC8' : '#FF9CC6', 0, .24, 0, { in: MX(0, 2.1, -.34, 0, i * 360 / gest(7, 5)).multiply(MX(0, 0, 0, 52)), ...o }); k.add('Head', ball(.24, .2, .24, 7), J, 0, 2.2, -.34, o);
    k.add('UpperTorso', loft([[-.42, .48, .4], [-.16, .66, .58], [.12, .72, .67], [.44, .74, .65], [.8, .62, .48], [.96, .44, .32]], q, { e: 2.3 }), V, 0, 0, 0, o).add('LowerTorso', loft([[-.34, .54, .5], [-.26, .72, .66], [0, .78, .76], [.28, .77, .74], [.44, .74, .68]], q, { e: 2.3 }), V, 0, 0, 0, o);
    const lata = (b, S, y0, y1, c0, rx) => { const p = plat(S, 2.3); k.add(b, pole((u, v) => { const y = mix(y0, y1, v), w = .59 * Math.sqrt(Math.max(.012, 1 - ((y - c0) / .67) ** 2)); return p(y, Math.asin(Math.min(1, w / rx) ** 1.15) * (u * 2 - 1), .03); }, gest(12, 6), gest(9, 5), { gr: .07 }), J, 0, 0, 0, o); };
    lata('LowerTorso', [[-.34, .54, .5], [-.26, .72, .66], [0, .78, .76], [.28, .77, .74], [.44, .74, .68]], -.33, .43, .3, .77); lata('UpperTorso', [[-.42, .48, .4], [-.16, .66, .58], [.12, .72, .67], [.44, .74, .65], [.8, .62, .48], [.96, .44, .32]], -.05, .71, .05, .73);
    for (const [n, s] of STRONY) { k.add(n + 'UpperArm', cap(.25, .24, 12), V, 0, -.08, 0, o).add(n + 'LowerArm', cap(.235, .2, 12), V, 0, -.12, 0, o).add(n + 'Hand', ball(.46, .42, .5, gest(10, 7)), V2, 0, -.16, 0, o); for (const [x, z] of [[-.16, .12], [0, .22], [.16, .12]]) k.add(n + 'Hand', ball(.24, .27, .25, 6), V2, x + s * .03, -.36, z, o);
      k.add(n + 'UpperLeg', cap(.3, .16, 12), V, 0, -.1, 0, o).add(n + 'LowerLeg', cyl(.3, .3, .3, 12), V, 0, -.08, 0, o).add(n + 'Foot', rbox(.6, .24, .7, .1), V2, 0, -.06, .08, o); for (const x of [-.24, 0, .24]) k.add(n + 'Foot', ball(.3, .24, .42, 7), V2, x * 1.1, -.06, .52 - abs(x) * .3, o); }
  } },

  // muchomor: kapelusz szerszy niż ramiona, blaszki i kryza
  mush: { futro: 'grey', ubierz(k, c) {
    const R = '#F2384C', J = '#FFF3DC', q = gest(26, 14), o = { ...G, g: 0 }; k.drop('LeftEar', 'RightEar', ...TULOW, ...UDA); barki(c, .98); c.rest.Tail.set(.1, -.3, -.8);
    const kz = MX(0, 1.52, -.12, -12), rx = 1.86, ry = 1.5, pr = [[1.56, -.2], [1.74, -.2], [1.86, -.08]]; for (let i = 0; i <= gest(9, 5); i++) { const e = i / gest(9, 5) * PI / 2; pr.push([Math.max(0, cos(e)) * rx, sin(e) * ry + .04]); }
    k.add('Head', lathe(pr, gest(34, 18)), R, 0, 0, 0, { ...G, g: .1, in: kz });
    // blaszki pod spodem i kryza
    k.add('Head', pole((u, v) => { const a = u * PI * 2, r = mix(.6, 1.6, v); return [sin(a) * r, mix(.12, -.17, v) + (malo() ? 0 : .035 * cos(a * 26)), cos(a) * r]; }, gest(104, 18), 1, { zamk: 1, odw: 0 }), J, 0, 0, 0, { g: 0, in: kz });
    k.add('Head', pole((u, v) => { const a = u * PI * 2, r = mix(1.0, 1.26 + .07 * cos(a * 9), v); return [sin(a) * r, mix(-.04, -.4 + .05 * cos(a * 9 + 1), v), cos(a) * r * .96]; }, gest(54, 18), gest(2, 1), { zamk: 1, gr: .07 }), J, 0, 0, 0, { g: 0, in: kz });
    // kropki i kocie uszy na kapeluszu
    const na = (f, e, d = 0) => { const a = f * RAD, b = e * RAD, x = cos(b) * rx, y = sin(b) * ry, el = Math.atan2(sin(b) / ry, cos(b) / rx); return kz.clone().multiply(MX(sin(a) * (x + d * cos(el)), y + .04 + d * sin(el), cos(a) * (x + d * cos(el)), -el / RAD, f)); };
    for (const [f, e, r] of [[0, 34, .3], [48, 16, .22], [-44, 20, .25], [96, 38, .3], [-98, 34, .27], [146, 18, .27], [-140, 30, .32], [180, 46, .3], [30, 64, .24], [-46, 66, .22], [170, 12, .2], [118, 68, .2], [-160, 72, .22]].slice(0, gest(13, 11))) k.add('Head', ball(r * 2, r * 2, .13, gest(11, 7)), W, 0, 0, 0, { ...G, in: na(f, e), g: 0 });
    for (const s of [1, -1]) k.add('Head', tri(.98, .9, .5, .22, .15), R, s * 1.0, 2.36, -.06, { rz: -s * 30, ...G, g: 0, in: MX(0, .24, -.2, -8) }).add('Head', tri(.5, .48, .08, .1, .02), '#FF9CC6', s * 1.04, 2.46, .2, { rz: -s * 30, ...G, g: 0, in: MX(0, .24, -.2, -8) });
    // trzon: kremowa sukienka-bulwa z serduszkiem
    k.add('UpperTorso', loft([[-.38, .46, .4], [-.1, .6, .52], [.16, .66, .57], [.44, .68, .55], [.8, .58, .44], [.94, .42, .3]], q, { e: 2.3, d: 0 }), J, 0, 0, 0, { g: 0 });
    const SD = malo() ? [[-.34, .74, .76], [-.28, .92, .94], [-.1, .9, .88], [.1, .8, .75], [.34, .68, .62], [.5, .64, .57]] : [[-.46, .72, .66], [-.4, .9, .84], [-.2, .92, .88], [.06, .8, .76], [.34, .68, .62], [.5, .64, .57]], pd = plat(SD, 2.2); k.add('LowerTorso', loft(SD, q, { e: 2.2 }), J, 0, 0, 0, { g: .14 });
    k.add('LowerTorso', pole((u, v) => { const a = u * PI * 2, r = mix(.64, .77 + .04 * cos(a * 8), v); return [sin(a) * r, mix(.5, .36 + .04 * cos(a * 8), v), cos(a) * r * .96]; }, gest(48, 16), gest(2, 1), { zamk: 1, gr: .06 }), W, 0, 0, 0, { g: 0 });
    { const [x, y, z] = pd(.08, 0, .05); k.add('LowerTorso', serce(.3, .22), '#FF4F93', x, y, z, { rx: -10, ...o }); }
    // trawa u stóp trzonu
    for (let i = 0; i < gest(12, 7); i++) { const a = i / gest(12, 7) * 360 + 14, [x, y, z] = pd(gest(-.42, -.3), a * RAD, .03); k.add('LowerTorso', lathe([[.12, 0], [.1, .16], [0, .42 + (i % 3) * .08]], gest(6, 4)), i % 2 ? '#8FC94A' : '#4FB35A', x, y, z, { ry: a, rx: 14, ...o }); }
  } },

  // słonecznik: wieniec płatków wokół twarzy, z tyłu zielony kielich, dwa liście pod szyją
  sunflower: { futro: 'ziarno', ubierz(k, c) {
    const Z = '#FFC636', Z2 = '#FFD93B', V = '#4FB35A', V2 = '#3C9A4C', q = gest(22, 12), o = { ...G, g: 0 }; k.drop(...TULOW, ...RAMIONA, ...UDA, ...LYDKI); uszy(c, .56, 1.34, .34); barki(c, .92);
    const kw = MX(0, .74, .34, -13), n = gest(15, 13), pl = (a, l, w, z, C, ug) => { const t = a * RAD, R = .8 / (abs(sin(t)) ** 4 + abs(cos(t)) ** 4) ** .25; k.add('Head', loft([[0, w * .5, .05], [l * .3, w * .94, .07], [l * .62, w, .06], [l * .88, w * .6, .05], [l, w * .1, .03]], gest(8, 5), { d: 0 }), C, 0, R, z, { ...o, g: .16, in: kw.clone().multiply(MX(0, 0, 0, 0, 0, -a)), rx: ug }); };
    const dol = a => { const f = Math.min(1, Math.max(0, (abs((a + 180) % 360 - 180) - 82) / 34)); return f * f * (3 - 2 * f); };
    for (let i = 0; i < n; i++) { const a = (i + .5) * 360 / n, d = dol(a); pl(a, mix(1.12, .56, d), mix(.27, .24, d), -.05, Z, -7); }
    if (!malo()) for (let i = 0; i < n; i++) { const a = i * 360 / n, d = dol(a); pl(a, mix(.94, .5, d), mix(.23, .21, d), .1, Z2, 8); } else for (let i = 0; i < 7; i++) pl((i - 3) * 27.7, .86, .24, .1, Z2, 8);
    // obwódka z pestek
    if (!malo()) for (let i = 0; i < 26; i++) { const t = i / 26 * PI * 2, R = .84 / (abs(sin(t)) ** 4 + abs(cos(t)) ** 4) ** .25; k.add('Head', ball(.22, .22, .2, 6), i % 2 ? '#5B3320' : '#8C5A33', sin(t) * R, .74 + cos(t) * R * .92, .5 + sin(t * 1 + PI / 2) * -.12, o); }
    // kielich z tyłu głowy
    k.add('Head', loft([[-.36, .05, .05], [-.35, .24, .23], [-.31, .5, .48], [-.23, .72, .69], [-.11, .86, .83], [.06, .91, .88], [.44, .91, .88], [.5, .85, .82]].filter((r, i) => !malo() || i % 2 === 0 || i === 7), gest(28, 14), { e: 4, g: 0 }), V2, 0, .73, -.72, { rx: 90, ...o }); for (let i = 0; i < gest(9, 6); i++) { const a = i * 360 / gest(9, 6); if (cos(a * RAD) < -.7) continue; k.add('Head', lisc(.78, .27, -.12, .1, gest(5, 3)), i % 2 ? '#8FC94A' : V, 0, .74, -.02, { in: MX(0, .74, -.5, 0, 0, -a), ...o }); }
    k.add('Head', waz([[0, .8, -1.0], [0, .4, -1.23], [0, -.02, -1.12]], [.15, .13, .11], gest(6, 4), gest(8, 5)), V2, 0, 0, 0, o);
    // łodyga i liście
    k.add('UpperTorso', loft([[-.42, .46, .38], [-.14, .62, .5], [.14, .68, .56], [.44, .66, .52], [.8, .56, .42], [.92, .4, .28]], q, { e: 2.5 }), V, 0, 0, 0, o).add('LowerTorso', loft([[-.3, .54, .48], [-.22, .74, .6], [.1, .78, .64], [.36, .72, .6], [.46, .66, .54]], q, { e: 2.6 }), V, 0, 0, 0, o);
    for (const s of [1, -1]) k.add('UpperTorso', lisc(.86, .34, .3, .3), '#8FC94A', 0, 0, 0, { in: MX(s * .06, .34, .66, 4, s * 16, -s * 128), ...o }); k.add('UpperTorso', ball(.34, .34, .26, 9), Z, 0, .42, .64, o);
    for (const [n2, s] of STRONY) k.add(n2 + 'UpperArm', cap(.23, .24, 12), V, 0, -.08, 0, o).add(n2 + 'LowerArm', cap(.225, .2, 12), V, 0, -.12, 0, o).add(n2 + 'LowerArm', tor(.22, .07, 14, 6), '#8FC94A', 0, -.3, 0, { rx: 90, ...o }).add(n2 + 'UpperLeg', cap(.26, .18, 12), V, 0, -.1, 0, o).add(n2 + 'LowerLeg', cyl(.25, .27, .34, 12), V, 0, -.08, 0, o);
  } },

  // strach na wróble: słomiany kapelusz z łatą-chochlikiem, ogrodniczki z kraciastą łatą, słoma z rękawów
  scarecrow: { futro: 'orange', ubierz(k, c) {
    const S = '#F2B91E', S2 = '#FFD97A', K = '#C98A4B', N = '#2F6FE0', q = gest(24, 13), o = { ...G, g: 0 }; k.drop(...TULOW, ...RAMIONA, ...UDA, ...LYDKI); uszy(c, .74, 1.44, .02); barki(c, 1.02);
    const kp = MX(0, 1.4, -.06, -8, 0, 5), nu = gest(36, 18), fal = a => .09 * cos(a * 3 + .6) + .05 * cos(a * 5);
    dziel(k, 'Head', pole((u, v) => { const a = u * PI * 2, r = mix(.7, 1.84 + .05 * cos(a * 7), v); return [sin(a) * r, .02 - .1 * v + fal(a) * v * v * 1.5, cos(a) * r * .97]; }, nu, gest(4, 3), { zamk: 1, gr: .12 }), [S2, S], f => Math.floor((f % (nu * gest(4, 3))) / nu) % 2, 0, 0, 0, { ...o, in: kp });
    dziel(k, 'Head', loft([[-.02, .96, .92], [.24, .96, .92], [.52, .88, .84, 0, -.03], [.82, .74, .7, .02, -.09], [1.12, .54, .52, .05, -.2], [1.38, .3, .3, .1, -.36], [1.52, .1, .1, .14, -.5]], gest(24, 14), { d: 0 }), [S2, S], f => Math.floor(f / gest(24, 14)) % 2, 0, 0, 0, { ...o, in: kp });
    k.add('Head', loft([[.0, 1.0, .96], [.05, 1.04, 1.0], [.24, 1.04, 1.0], [.29, .99, .95]], gest(24, 14), { d: 0, g: 0 }), '#C22640', 0, 0, 0, { ...o, in: kp });
    // łata z chochlikową miną
    { const m = { in: kp.clone().multiply(MX(.06, .62, .84, -14, 4, -6)) }; k.add('Head', rbox(.86, .66, .12, .09, 1), '#8A4FD0', 0, 0, 0, { ...o, ...m }); for (const s of [1, -1]) k.add('Head', poly([[-.13, -.04], [.13, -.1], [.1, .1], [-.1, .06]].map(([x, y]) => [x * s, y]).sort((a, b) => 0), .06, .02, .01), Z4, s * .2, .12, .07, { ...L, ...m }); k.add('Head', waz([[-.27, -.06, .07], [-.16, -.17, .08], [-.05, -.1, .08], [.05, -.19, .08], [.16, -.1, .08], [.28, -.02, .07]], .035, gest(12, 6), 4), Z4, 0, 0, 0, { ...L, ...m }); if (!malo()) for (const [x, y, r] of [[-.44, .2, 90], [-.44, -.1, 90], [.44, .14, 90], [.44, -.18, 90], [-.24, .34, 0], [.12, .34, 0], [-.1, -.34, 0], [.26, -.34, 0]]) k.add('Head', box(.04, .15, .05), '#FFF3DC', x, y, .06, { rz: r, ...o, ...m }); }
    // wrona na rondzie
    { const m = { in: kp.clone().multiply(MX(-1.28, .16, -.5, 0, -38)) }, C = '#1D1E2E'; k.add('Head', ball(.46, .46, .72, gest(10, 7)), C, 0, .26, 0, { ...o, ...m }).add('Head', ball(.38, .38, .38, gest(10, 7)), C, 0, .56, .24, { ...o, ...m }).add('Head', lathe([[.1, 0], [.08, .12], [0, .3]], 6), '#FF8A3D', 0, .54, .4, { rx: 96, ...o, ...m }).add('Head', poly([[-.1, 0], [.1, 0], [.17, .4], [-.17, .4]], .07, .04, .02), C, 0, .3, -.26, { rx: -112, ...o, ...m }); for (const s of [1, -1]) k.add('Head', ball(.11, .12, .08, 6), '#FFFFFF', s * .11, .62, .39, { ...L, ...m }); }
    // koszula z worka, ogrodniczki
    k.add('UpperTorso', loft([[-.42, .46, .4], [-.16, .62, .54], [.12, .68, .59], [.44, .73, .6], [.8, .62, .48], [.94, .46, .34]], q, { e: 2.5 }), K, 0, 0, 0, { g: 0 });
    const SD = [[-.34, .66, .58], [-.26, .75, .69], [.1, .77, .72], [.4, .77, .72], [.5, .76, .7], [.55, .7, .62]], pd = plat(SD, 2.6), ST = [[-.42, .5, .46], [-.1, .68, .64], [.12, .7, .65], [.44, .73, .61], [.8, .62, .48]], pt = plat(ST, 2.5); k.add('LowerTorso', loft(SD, q, { e: 2.6 }), N, 0, 0, 0, o);
    k.add('UpperTorso', pole((u, v) => pt(mix(-.3, .5, v), (u * 2 - 1) * mix(.8, .56, v), .03), gest(6, 4), gest(4, 2), { gr: .07 }), N, 0, 0, 0, o); for (const s of [1, -1]) k.add('UpperTorso', waz([[s * .36, .46, .64], [s * .42, .74, .52], [s * .44, .9, .1], [s * .42, .74, -.44], [s * .4, .2, -.66], [s * .38, -.2, -.66]], .09, gest(14, 8), gest(6, 4)), N, 0, 0, 0, o).add('UpperTorso', cyl(.12, .12, .08, 9), Z4, s * .36, .42, .7, { rx: 90, ...M, g: 0 });
    krata(k, 'LowerTorso', (u, v) => pd(mix(-.2, .4, v), .1 + (u * 2 - 1) * .5, .05), gest(6, 4), gest(4, 3), ['#F2384C', '#FFD23A', '#FFF3DC'], G); if (!malo()) for (let i = 0; i < 10; i++) { const a = i / 10 * PI * 2, [x, y, z] = pd(.1 + sin(a) * .33, .1 + cos(a) * .54, .09); k.add('LowerTorso', box(.04, .14, .05), '#FFF3DC', x, y, z, { rz: a / RAD + 90, ry: 6, ...o }); }
    // słoma: szyja, rękawy, nogawki
    for (let i = 0; i < gest(9, 6); i++) { const a = i / gest(9, 6) * 360; sloma(k, 'UpperTorso', MX(sin(a * RAD) * .4, .74, cos(a * RAD) * .32, 0, a).multiply(MX(0, 0, 0, 104)), gest(4, 1), .62, .5, undefined, gest(.1, .15)); }
    for (const [n2, s] of STRONY) { k.add(n2 + 'UpperArm', cap(.27, .22, 12), K, 0, -.08, 0, { g: 0 }).add(n2 + 'LowerArm', loft([[-.3, .29, .31], [-.1, .27, .28], [.12, .25, .25]], gest(12, 8)), K, 0, 0, 0, { g: 0 }).add(n2 + 'LowerArm', tor(.275, .055, 14, 5), '#C22640', 0, -.2, 0, { rx: 90, ...o }); for (let i = 0; i < gest(8, 4); i++) { const a = i / gest(8, 4) * 360 + 20; k.add(n2 + 'LowerArm', lathe([[.07, 0], [.08, .12], [0, .42]], gest(5, 4)), i % 2 ? S : S2, 0, 0, 0, { ...o, in: MX(sin(a * RAD) * .21, -.26, cos(a * RAD) * .23, 0, a).multiply(MX(0, 0, 0, sin(a * RAD) * s < -.4 ? 168 : 146)) }); }
      k.add(n2 + 'UpperLeg', cap(.31, .16, 12), N, 0, -.1, 0, o).add(n2 + 'LowerLeg', cyl(.32, .33, .26, 12), N, 0, -.02, 0, o); for (let i = 0; i < gest(7, 4); i++) { const a = i / gest(7, 4) * 360; k.add(n2 + 'LowerLeg', lathe([[.07, 0], [.08, .1], [0, .3]], gest(5, 4)), i % 2 ? S : S2, 0, 0, 0, { ...o, in: MX(sin(a * RAD) * .25, -.12, cos(a * RAD) * .25, 0, a).multiply(MX(0, 0, 0, 140)) }); } }
  } },

  // jednorożec: spiralny róg, tęczowa grzywa i ogon, złote kopytka, gwiazdki dookoła
  unicorn: { futro: 'white', ubierz(k, c) {
    const T = ['#F2384C', '#FF8A3D', '#FFD23A', '#46C878', '#46B4FF', '#8A4FD0'], Z = '#FFC636', o = { ...G, g: 0 }; k.drop('Tail', 'TailTip', 'LeftFoot', 'RightFoot');
    // róg
    k.add('Head', waz([[0, 1.42, .52], [0, 1.9, .72], [0, 2.44, .92], [0, 2.96, 1.1]], [.27, .2, .13, .032], gest(26, 10), gest(10, 6), t => 1 + .17 * cos(2 * t), 15), Z, 0, 0, 0, M).add('Head', tor(.29, .1, gest(18, 10), 6), W, 0, 1.45, .53, { rx: -66, g: 0 });
    // grzywa: sześć pasm od czoła przez głowę na kark
    T.forEach((C, i) => { const x = (i - 2.5) * .185, f = x * .55, w = i % 2 ? .07 : 0; k.add('Head', waz([[x * .9, 1.5, .5], [x, 1.76 + w, .2], [x * 1.05, 1.82 + w, -.3], [x * 1.1, 1.6, -.8], [x * 1.2 + f * .2, 1.0, -1.06 - w], [x * 1.3 + f * .5, .36, -1.02], [x * 1.4 + f, -.16 + abs(x) * .4, -1.26 - w]], [.1, .16, .175, .18, .18, .15, .04], gest(20, 9), gest(8, 5)), C, 0, 0, 0, o); });
    // grzywka na czole
    for (const [C, P] of [[T[4], [[-.1, 1.56, .5], [-.42, 1.6, .74], [-.7, 1.36, .84], [-.82, 1.06, .84]]], [T[1], [[.12, 1.56, .48], [.44, 1.62, .72], [.72, 1.4, .82], [.8, 1.14, .82]]], [T[0], [[-.06, 1.6, .44], [-.3, 1.73, .67], [-.52, 1.63, .88], [-.6, 1.45, 1.0]]]]) k.add('Head', waz(P, [.12, .15, .12, .03], gest(9, 5), gest(7, 5)), C, 0, 0, 0, o);
    // ogon z sześciu skręconych pasm
    c.rest.Tail.set(0, -.06, -.5); c.rest.TailTip.set(.3, -.14, -.8); const q = gest(10, 5), m = gest(24, 12);
    lina(k, 'Tail', [[0, .04, .16], [.04, -.02, -.24], [.3, -.14, -.8]], [.16, .3, .36], T, .5, gest(8, 4), m); lina(k, 'TailTip', [[0, 0, .1], [.18, .22, -.3], [.3, .8, -.36], [.2, 1.36, -.14], [.34, 1.82, .2]], [.36, .5, .5, .34, .05], T, 1.6, gest(18, 8), m);
    // złote kopytka
    for (const [n2, s] of STRONY) k.add(n2 + 'Hand', loft([[-.43, .27, .28], [-.4, .3, .31], [-.18, .29, .3], [-.12, .26, .27]], gest(16, 9), { e: 2.6 }), Z, 0, 0, .01, M).add(n2 + 'Foot', loft([[-.18, .34, .5, 0, .12], [-.14, .36, .52, 0, .12], [.06, .31, .44, 0, .08], [.14, .25, .32]], gest(18, 10), { e: 2.6 }), Z, 0, 0, 0, M).add(n2 + 'LowerLeg', tor(.25, .09, gest(16, 9), 6), '#FFFFFF', 0, -.14, 0, { rx: 90, g: 0 });
    // gwiazda na piersi i krąg gwiazdek
    k.add('UpperTorso', gwiazda(5, .34, .16, .12), Z, 0, .34, .58, M); for (const s of [1, -1]) k.add('UpperTorso', waz([[s * .12, .5, .56], [s * .42, .74, .42], [s * .5, .88, .04]], .05, gest(8, 4), 5), '#FF7AC8', 0, 0, 0, o);
    c.kosci = { Orbita: ['LowerTorso', 0, 1.1, 0] }; const n = gest(8, 5); for (let i = 0; i < n; i++) { const a = i * 360 / n; k.add('Orbita', gwiazda(gest(5, 4), i % 2 ? .2 : .3, i % 2 ? .09 : .13, .09), ['#FFE36B', '#FF9AD6', '#8FE3FF'][i % 3], 0, sin(i * 2.4) * .22, 2.45, { in: MX(0, 0, 0, 0, a), rz: i * 20, ...L }); }
  } },
};
const Z4 = '#FFD23A';
/* ------------------------------------------------------------------ klinika */
// zwoje taśmy na loftowanej bryle: obręcze o lekko różnym pochyleniu, od wysokości y0 do y1
const zwoje = (k, b, S, e, y0, y1, n, h, C, o = {}) => { const p = plat(S, e), nu = o.nu || gest(24, 12); for (let i = 0; i < n; i++) { const y = mix(y0, y1, (i + .5) / n), t = ((i * .618) % 1 - .5) * (o.t || .16), f0 = i * 1.9, d = .035 + (i % 2) * .022; k.add(b, pole((u, v) => { const a = u * PI * 2, yy = y + t * sin(a + f0) + (v - .5) * h, w = (1 - (v * 2 - 1) ** 2) * .03; return p(yy, a, d + w); }, nu, 2, { zamk: 1 }), C[i % C.length], 0, 0, 0, { g: 0 }); } };
const BIEL = ['#FFFFFF', '#FFF6EA', '#FFFDF6'];

Object.assign(KOTY4, {
  // mumia: cała w papierze toaletowym, na głowie rolka, z tyłu powiewa koniec wstęgi
  mummy: { futro: 'grey', ubierz(k, c) {
    const P = '#FFF6EA', P2 = '#FFFFFF', C = '#E3D7C8', q = gest(22, 12); k.drop(...TULOW, ...UDA, ...LYDKI, ...RAMIONA, 'LeftHand', 'RightHand', 'LeftFoot', 'RightFoot', 'Tail', 'TailTip'); uszy(c, .62, 1.38, -.02); barki(c, 1);
    // głowa: pasy zostawiają okno na oczy i pyszczek
    const SG = [[-.04, .8, .7], [.1, .87, .77], [.75, .89, .79], [1.4, .87, .77], [1.54, .8, .7]], pg = plat(SG, 5);
    const pas = (y, h, t, f0, d, okno, col) => { const a0 = okno || 0, nu = gest(26, 14); k.add('Head', pole((u, v) => { const a = a0 + u * (PI * 2 - a0 * 2), w = (1 - (v * 2 - 1) ** 2) * .03; return pg(Math.min(1.53, Math.max(-.03, y + t * sin(a + f0) + (v - .5) * h)), a, d + w); }, nu, 2, okno ? {} : { zamk: 1 }), col, 0, 0, 0, { g: 0 }); };
    pas(1.42, .3, .05, .4, .04, 0, P2); pas(1.22, .3, .07, 2.2, .06, 0, P); pas(.98, .3, .05, 1, .04, .92, P2); pas(.74, .3, .06, 3, .06, .98, P); pas(.5, .3, .05, .6, .04, 1.0, P2); pas(.24, .32, .05, 2, .06, .9, P); pas(.04, .22, .03, 0, .04, 0, P2);
    // jeden pas ukosem przez czoło
    k.add('Head', pole((u, v) => { const a = mix(-1.1, 1.15, u); return pg(mix(1.36, 1.08, u) + (v - .5) * .26, a, .1); }, gest(12, 7), 1, { gr: .05 }), P2, 0, 0, 0, { g: 0 });
    k.add('Head', loft([[1.34, .875, .775], [1.5, .85, .75], [1.575, .74, .64]], gest(24, 13), { e: 5, d: 0 }), P, 0, 0, 0, { g: 0 });
    // rolka na głowie, listek zwisa z przodu
    { const m = { in: MX(.12, 1.5, -.12, -6, 0, -9) }; k.add('Head', lathe([[.3, .04], [.66, 0], [.74, .08], [.75, .98], [.68, 1.06], [.3, 1.04]], gest(24, 13)), P2, 0, 0, 0, { g: 0, ...m }).add('Head', lathe([[.31, 1.045], [.31, .3]], gest(16, 9)), '#8C5A33', 0, 0, 0, { g: 0, ...m }).add('Head', lathe([[.3, 1.0], [.36, 1.075], [.3, 1.075]].reverse(), gest(16, 9)), '#C98A4B', 0, 0, 0, { g: 0, ...m }); if (!malo()) for (const r of [.46, .58]) k.add('Head', tor(r, .018, 24, 4), C, 0, 1.055, 0, { rx: 90, g: 0, ...m });
      k.add('Head', pole((u, v) => { const x = mix(-.3, .3, u); return [mix(.72, .78, v) + .05 * sin(v * 5), mix(.9, -.42, v), x + .06 * sin(v * 4)]; }, 2, gest(6, 4), { gr: .05 }), P2, 0, 0, 0, { g: 0, in: m.in.clone().multiply(MX(0, 0, 0, 0, 104)) }); }
    // tułów i pas
    const ST = [[-.42, .5, .42], [-.14, .63, .55], [.14, .68, .57], [.44, .68, .54], [.8, .58, .44], [.94, .42, .3]], SD = [[-.36, .5, .46], [-.26, .7, .62], [.1, .74, .66], [.4, .72, .63], [.52, .62, .54]];
    k.add('UpperTorso', loft(ST, q, { e: 2.5 }), C, 0, 0, 0, { g: 0 }).add('LowerTorso', loft(SD, q, { e: 2.6 }), C, 0, 0, 0, { g: 0 }); zwoje(k, 'UpperTorso', ST, 2.5, -.1, .86, gest(5, 4), gest(.23, .29), BIEL); zwoje(k, 'LowerTorso', SD, 2.6, -.28, .46, gest(4, 3), gest(.23, .3), BIEL);
    // serduszko-plaster na piersi
    { const pt = plat(ST, 2.5), [x, y, z] = pt(.42, .32, .1); k.add('UpperTorso', serce(.2, .14), '#FF6E9C', x, y, z, { ry: 20, ...G, g: 0 }); }
    for (const [n, s] of STRONY) { const SA = [[-.34, .2, .2], [.3, .22, .22]], SL = [[-.4, .24, .24], [.2, .26, .26]];
      k.add(n + 'UpperArm', cap(.23, .28, 10), P, 0, -.08, 0, { g: 0 }).add(n + 'LowerArm', cap(.215, .26, 10), P, 0, -.1, 0, { g: 0 }); for (const [y, r] of [[.02, 8], [-.2, -10]]) k.add(n + 'UpperArm', tor(.215, .055, gest(14, 8), 5), y > 0 ? P2 : C, 0, y, 0, { rx: 90 + r, s: [1, 1, 1.7], g: 0 }); for (const [y, r] of [[-.02, -8], [-.24, 10]]) k.add(n + 'LowerArm', tor(.2, .055, gest(14, 8), 5), y > -.1 ? P2 : C, 0, y, 0, { rx: 90 + r, s: [1, 1, 1.7], g: 0 });
      k.add(n + 'Hand', rbox(.48, .44, .5, .16), P, 0, -.17, 0, { g: 0 }).add(n + 'Hand', rbox(.5, .15, .52, .06, 1), P2, 0, -.14, 0, { rz: 9, g: 0 }).add(n + 'UpperLeg', cap(.26, .2, 10), P, 0, -.1, 0, { g: 0 }).add(n + 'LowerLeg', cyl(.25, .26, .36, 12), P, 0, -.08, 0, { g: 0 }).add(n + 'LowerLeg', tor(.235, .055, gest(14, 8), 5), P2, 0, -.06, 0, { rx: 98, s: [1, 1, 1.8], g: 0 });
      k.add(n + 'Foot', rbox(.52, .3, .7, .14), P, 0, -.03, .08, { g: 0 }).add(n + 'Foot', rbox(.54, .32, .17, .06, 1), P2, 0, -.03, .22, { ry: s * 8, g: 0 });
      k.add(n + 'Ear', rbox(.5, .14, .34, .05, 1), P2, 0, .16, 0, { rz: s * 14, g: 0 }); }
    // luźny koniec wstęgi: ogon z papieru
    c.rest.Tail.set(0, .1, -.55); c.rest.TailTip.set(0, -.1, -.6);
    const wst = (b, P0, w, n, co) => { const C1 = new THREE.CatmullRomCurve3(P0.map(p => new THREE.Vector3(...p))); dziel(k, b, pole((u, v) => { const p = C1.getPoint(v); return [p.x + (u - .5) * w, p.y + (u - .5) * p.x * .9, p.z]; }, 2, n, { gr: .08 }), [P2, '#D9E3EC'], f => f < 4 * n && Math.floor((f % (2 * n)) / 2) % co === co - 1 ? 1 : 0, 0, 0, 0, { g: 0 }); };
    wst('Tail', [[0, .12, .14], [0, .02, -.12], [.02, -.14, -.36], [.04, -.12, -.64]], .62, gest(9, 5), 5); wst('TailTip', [[.02, 0, .04], [.06, .02, -.26], [.2, .3, -.56], [.04, .68, -.6], [-.22, 1.0, -.52], [-.18, 1.36, -.74], [.12, 1.56, -1.06]], .62, gest(20, 10), gest(5, 3));
  } },

  // szkielet: czarna piżama w kości, w prawej łapie kość jak pałka
  skeleton: { futro: 'noc', ubierz(k, c) {
    const N = '#1D1E2E', B = '#FFFDF6', q = gest(22, 12), g = { ...G, g: 0 }, w = { g: 0 }; k.drop(...TULOW, ...UDA, ...LYDKI, ...RAMIONA, 'Tail', 'TailTip'); barki(c, .92);
    const ST = [[-.42, .5, .42], [-.14, .63, .55], [.14, .69, .58], [.44, .69, .55], [.8, .58, .44], [.94, .44, .32]], SD = [[-.34, .52, .48], [-.26, .72, .64], [.1, .75, .67], [.4, .74, .64], [.52, .66, .56]], pt = plat(ST, 2.5), pd = plat(SD, 2.6), o = { mat: 'fur', g: 0 };
    k.add('UpperTorso', loft(ST, q, { e: 2.5 }), N, 0, 0, 0, o).add('LowerTorso', loft(SD, q, { e: 2.6 }), N, 0, 0, 0, o).add('UpperTorso', tor(.46, .1, gest(20, 11), 6), B, 0, .86, 0, { rx: 90, s: [1, .76, 1], ...w });
    // żebra z przodu i z tyłu, kręgosłup
    const zebro = (y, l, a0, a1, r) => k.add('UpperTorso', waz([0, .34, .7, 1].map(u => { const a = mix(a0, a1, u); return pt(y - .1 * u * u, a, .02); }), [r, r, r * .9, r * .6], gest(8, 5), gest(6, 4)), B, 0, 0, 0, w);
    for (const [y, l] of [[.62, .92], [.38, 1.04], [.14, .96]]) for (const s of [1, -1]) { zebro(y, l, s * .06, s * l, .072); zebro(y, l, PI - s * .06, PI - s * l, .066); }
    k.add('UpperTorso', cap(.085, .5, 7), B, ...pt(.36, 0, .03), { ...w }); for (let i = 0; i < gest(4, 3); i++) { const y = mix(.72, .02, i / gest(3, 2)); k.add('UpperTorso', ball(.26, .2, .16, 7), B, ...pt(y, PI, .02), w); }
    // miednica i serduszko
    for (const s of [1, -1]) k.add('LowerTorso', ball(.42, .3, .14, gest(9, 6)), B, ...pd(.06, s * .3, .02), { rz: s * 26, ry: s * 14, ...w }); k.add('LowerTorso', ball(.2, .26, .14, 7), B, ...pd(-.02, 0, .03), w); k.add('UpperTorso', serce(.14, .12), '#FF4F93', ...pt(.62, .42, .07), { ry: 24, ...g });
    const kosc = (b, y0, y1, z, r, x = 0) => { k.add(b, cyl(r * .72, r * .72, y0 - y1, gest(7, 5)), B, x, (y0 + y1) / 2, z, w); for (const y of [y0, y1]) for (const e of gest([1, -1], [0])) k.add(b, ball(r * gest(1.9, 2.8), r * 1.9, r * 1.7, 6), B, x + e * r * .72, y, z, w); };
    for (const [n, s] of STRONY) { k.add(n + 'UpperArm', cap(.235, .26, 10), N, 0, -.08, 0, o).add(n + 'LowerArm', cap(.225, .22, 10), N, 0, -.1, 0, o).add(n + 'UpperLeg', cap(.27, .18, 10), N, 0, -.1, 0, o).add(n + 'LowerLeg', cyl(.26, .27, .34, 12), N, 0, -.08, 0, o).add(n + 'LowerArm', tor(.215, .05, gest(13, 8), 5), B, 0, -.3, 0, { rx: 90, ...w });
      kosc(n + 'UpperArm', .06, -.22, .21, .075); kosc(n + 'LowerArm', .02, -.2, .2, .07); kosc(n + 'LowerLeg', .04, -.17, .245, .075); for (const x of gest([-.14, 0, .14], [0])) k.add(n + 'Hand', ball(gest(.1, .3), .24, .08, 5), B, x, -.12, .235, w); }
    // ogon z kręgów
    c.rest.Tail.set(.06, -.24, -.5); c.rest.TailTip.set(.34, -.02, -.5); const kr = (b, P0, r) => { const C = new THREE.CatmullRomCurve3(P0.map(p => new THREE.Vector3(...p))), n = Math.round(C.getLength() / .19); k.add(b, waz(P0, r * .5, gest(10, 6), 5), N, 0, 0, 0, o); for (let i = 0; i <= n; i += gest(1, 2)) { const p = C.getPointAt(i / n); k.add(b, ball(r * 2.2, r * 1.8, r * 2.2, gest(7, 5)), B, p.x, p.y, p.z, w); } };
    kr('Tail', [[0, 0, .1], [.08, -.02, -.2], [.34, 0, -.5]], .13); kr('TailTip', [[0, 0, 0], [.16, .16, -.12], [.2, .56, -.1], [.08, .92, -.02]], .115); { const m = { in: MX(.05, 1.04, 0, 0, 0, 14) }; for (const s of [1, -1]) k.add('TailTip', ball(.2, .22, .18, 7), B, s * .09, .04, 0, { ...w, ...m }); }
    // biała plama wokół oka i kostka we włosach
    { const m = { in: MX(-.2, 1.56, .34, 14, 0, -16) }; k.add('Head', cyl(.07, .07, .62, 8), B, 0, 0, 0, { rz: 90, ...w, ...m }); for (const x of [1, -1]) for (const y of [1, -1]) k.add('Head', ball(.2, .2, .18, 7), B, x * .33, y * .08, 0, { ...w, ...m }); }
    // kość-pałka
    { const m = { in: MX(0, -.17, 0, 14, -34, 0) }; k.add('RightHand', lathe([[.13, -.34], [.115, -.1], [.11, .5], [.14, 1.1], [.19, 1.5]], gest(12, 7)), B, 0, 0, 0, { rx: 90, ...w, ...m }); for (const s of [1, -1]) k.add('RightHand', ball(.34, .32, .36, gest(10, 6)), B, s * .13, 0, -.38, { ...w, ...m }).add('RightHand', ball(.5, .46, .52, gest(11, 7)), B, s * .19, 0, 1.6, { ...w, ...m }); }
  } },

  // doktor: fartuch, lusterko na czole, stetoskop, lizak-tabliczka z łapką
  doctor: { futro: 'calico', ubierz(k, c) {
    const F = '#FFFFFF', T = '#5CC4A6', q = gest(24, 13), g = { ...G, g: 0 }, w = { g: 0 }; k.drop(...TULOW, ...RAMIONA); barki(c, .96); uszy(c, .62, 1.36, -.06); c.rest.Tail.set(.1, -.32, -.72);
    const ST = [[-.42, .5, .42], [-.14, .64, .56], [.14, .7, .6], [.44, .7, .57], [.8, .6, .46], [.94, .46, .34]], SD = malo() ? [[-.24, .82, .92, 0, -.02], [-.2, .84, .92, 0, -.02], [.02, .79, .76, 0, -.02], [.2, .76, .68], [.44, .74, .66], [.54, .68, .6]] : [[-.44, .8, .82, 0, -.1], [-.4, .82, .84, 0, -.1], [-.1, .79, .77, 0, -.06], [.2, .76, .68], [.44, .74, .66], [.54, .68, .6]], pt = plat(ST, 2.5), pd = plat(SD, 2.6), hd = gest(-.4, -.2);
    // fartuch rozchyla się z przodu, pod nim turkusowa koszula
    k.add('UpperTorso', loft(ST, q, { e: 2.5 }), F, 0, 0, 0, w).add('LowerTorso', loft(SD, q, { e: 2.6 }), F, 0, 0, 0, w);
    k.add('UpperTorso', pole((u, v) => pt(mix(.06, .9, v), (u * 2 - 1) * mix(.05, .56, v), .025), gest(6, 4), gest(4, 3)), T, 0, 0, 0, g); for (const s of [1, -1]) k.add('UpperTorso', pole((u, v) => { const a = mix(.05, .56, v); return pt(mix(.04, .92, v), s * (a + u * mix(.06, .5, Math.sin(PI * Math.min(1, v * .9)))), .06 + .03 * u); }, gest(3, 2), gest(6, 4), { gr: .05, odw: s < 0 ? 1 : 0 }), F, 0, 0, 0, w);
    k.add('LowerTorso', pole((u, v) => pd(mix(hd, .5, v), (u - .5) * .05, .03), 1, 3), '#D9E3EC', 0, 0, 0, w); for (const y of gest([.36, .08, -.2], [.36, .12, -.1])) k.add('LowerTorso', ball(.13, .13, .08, 7), T, ...pd(y, .14, .03), g);
    // kieszeń z termometrem i serduszkiem
    for (const s of gest([1, -1], [1])) { k.add('LowerTorso', pole((u, v) => pd(mix(gest(-.24, -.17), .1, v), s * mix(.4, .92, u), .05), gest(4, 3), 1, { gr: .05, odw: s < 0 ? 1 : 0 }), F, 0, 0, 0, w); k.add('LowerTorso', pole((u, v) => pd(mix(.06, .13, v), s * mix(.38, .94, u), .065), gest(4, 3), 1, { gr: .05, odw: s < 0 ? 1 : 0 }), T, 0, 0, 0, g); } k.add('LowerTorso', serce(.12, .1), '#F2384C', ...pd(gest(-.08, -.04), .66, .1), { ry: 38, ...g });
    // krawat w łapki
    k.add('UpperTorso', ball(.24, .2, .16, 8), '#FF6E9C', ...pt(.74, 0, .06), g).add('UpperTorso', poly([[-.08, .3], [.08, .3], [.15, -.16], [0, -.32], [-.15, -.16]], .08, .04, .02), '#FF6E9C', ...pt(.42, 0, .06), { rx: 2, ...g });
    // stetoskop
    const st = pt(.16, -.5, .1); k.add('UpperTorso', waz([[.5, .82, -.22], [.54, .9, .12], pt(.62, .62, .1), pt(.34, .46, .12), pt(.18, .1, .16), pt(.24, -.24, .14), pt(.62, -.6, .1), [-.54, .9, .12], [-.5, .82, -.22]], .055, gest(30, 14), gest(6, 4)), '#3B4256', 0, 0, 0, g).add('UpperTorso', waz([pt(.18, .1, .16), pt(.02, .02, .16), pt(-.04, -.2, .15)], .055, gest(7, 4), 5), '#3B4256', 0, 0, 0, g).add('UpperTorso', cyl(.17, .17, .1, gest(14, 8)), '#FFC636', ...pt(-.06, -.24, .13), { rx: 90, rz: 0, ...M }).add('UpperTorso', cyl(.12, .12, .12, gest(12, 7)), F, ...pt(-.06, -.24, .14), { rx: 90, ...g });
    // opaska z lusterkiem
    { const S0 = [[1.14, .885, .785], [1.38, .875, .775]], p = plat(S0, 5); k.add('Head', pole((u, v) => p(mix(1.16, 1.36, v), u * PI * 2, .035), gest(30, 16), 1, { zamk: 1, gr: .05 }), T, 0, 0, 0, g); const m = { in: MX(.16, 1.6, .9, -20, 8).multiply(new THREE.Matrix4().makeScale(.9, .9, .9)) }; k.add('Head', lathe([[0, -.1], [.36, -.06], [.44, .04], [.42, .1], [.36, .08], [.2, .02], [0, 0]], gest(24, 13)), '#E9EFF5', 0, 0, 0, { rx: 90, ...M, ...m }).add('Head', lathe([[.1, .02], [.07, .04], [0, .045]], gest(12, 7)), '#3A3745', 0, 0, .01, { rx: 90, ...M, ...m }).add('Head', tor(.45, .062, gest(24, 13), gest(6, 5)), '#FFC636', 0, 0, .06, { ...M, ...m }); }
    for (const [n, s] of STRONY) k.add(n + 'UpperArm', cap(.25, .26, 11), F, 0, -.08, 0, w).add(n + 'LowerArm', loft([[-.3, .27, .27], [-.27, .29, .29], [-.05, .26, .26], [.16, .22, .22]], gest(12, 8)), F, 0, 0, 0, w).add(n + 'LowerArm', tor(.285, .05, gest(14, 8), 5), T, 0, -.25, 0, { rx: 90, ...g });
    // lizak-tabliczka: kij i okrągła tarcza z łapką
    { const m = MX(0, -.17, 0, 14, -34, 0), o = { ...g, in: m }, t = m.clone().multiply(MX(0, 0, 1.36, 0, 0, 90)); k.add('RightHand', cyl(.08, .08, 1.3, gest(9, 6)), '#FFD23A', 0, 0, .34, { rx: 90, ...o });
      k.add('RightHand', lathe([[0, -.09], [.5, -.09], [.6, -.05], [.61, 0], [.6, .05], [.5, .09], [0, .09]], gest(26, 14)), T, 0, 0, 0, { ...g, in: t.clone().multiply(MX(0, 0, 0, 0, 0, 0)) }).add('RightHand', tor(.635, .085, gest(26, 14), gest(6, 5)), F, 0, 0, 0, { rx: 90, ...g, in: t });
      for (const s of [1, -1]) lapka(k, 'RightHand', t.clone().multiply(MX(0, s * .09, 0, s * 90, 0, 0)).multiply(MX(0, 0, 0, s > 0 ? 180 : 180, 0, s > 0 ? 0 : 0)), .36, F); }
    lapka(k, 'UpperTorso', MX(0, .3, -.6, -4, 180), .36, T, { g: 0 });
  } },

  // robot: puszka na głowie, talerzyki zamiast uszu, świecące lampki, antena, guziki na brzuchu
  robot: { futro: 'grey', ubierz(k, c) {
    const S = '#9FB0C2', S2 = '#D7E3EE', C = '#3A3745', T = '#2A8FA6', R = '#FF3B30', g = { ...G, g: 0 }, m0 = { ...M, g: 0 }; k.parts = []; barki(c, .98);
    // głowa z blachy, rant, nity
    k.add('Head', rbox(1.72, 1.4, 1.5, .3), S2, 0, .76, 0, m0).add('Head', rbox(1.78, .2, 1.56, .09, 1), S, 0, 1.3, 0, m0).add('Head', rbox(1.78, .2, 1.56, .09, 1), S, 0, .18, 0, m0);
    k.add('Head', rbox(1.44, .66, .16, .1, 1), C, 0, .88, .72, g); for (const s of [1, -1]) { k.add('Head', ball(.5, .5, .2, gest(14, 9)), R, s * .38, .88, .8, L).add('Head', ball(.14, .14, .08, 6), '#FFFFFF', s * .38 - .1, 1.0, .9, L).add('Head', tor(.27, .05, gest(20, 11), 5), S, s * .38, .88, .8, m0); }
    // nos, uśmiech z diodek, wąsy-druty
    k.add('Head', poly([[-.12, .08], [.12, .08], [0, -.1]], .12, .05, .03), '#F2728C', 0, .5, .78, g); for (let i = 0; i < 5; i++) { const x = (i - 2) * .17; k.add('Head', ball(.12, .12, .1, 6), '#5CE0FF', x, .26 + abs(i - 2) ** 1.5 * .035, .79, L); } for (const s of [1, -1]) for (const y of [0, 1]) k.add('Head', cyl(.028, .028, .56, 5), C, s * 1.0, .5 - y * .17, .66, { rz: 90 + s * (y ? 8 : -8), ry: s * -14, ...m0 });
    // uszy: talerzyki satelitarne w trójkątnych obejmach
    for (const [n, s] of STRONY) { const m = { in: MX(0, 0, 0, 8, s * 16, -s * 20) }; k.add(n + 'Ear', cyl(.09, .11, .3, 9), S, 0, .06, 0, { ...m0, ...m }).add(n + 'Ear', lathe([[0, -.14], [.2, -.12], [.36, -.02], [.46, .14], [.42, .16], [.32, .06], [.18, -.02], [0, -.04]], gest(20, 11)), S2, 0, .46, 0, { rx: 78, ...m0, ...m }).add(n + 'Ear', cyl(.03, .03, .3, 6), S, 0, .46, .12, { rx: 90, ...m0, ...m }).add(n + 'Ear', ball(.17, .17, .17, 8), '#FFC636', 0, .46, .28, { ...L, ...m }); }
    // antena
    k.add('Head', cyl(.18, .24, .16, gest(14, 8)), S, 0, 1.5, 0, m0).add('Head', cyl(.05, .05, .62, 7), S, 0, 1.84, 0, m0); for (const y of gest([1.72, 1.92], [1.82])) k.add('Head', tor(.1, .035, gest(12, 8), 5), '#FFC636', 0, y, 0, { rx: 90, ...m0 }); k.add('Head', ball(.32, .32, .32, gest(12, 8)), '#FF2A3C', 0, 2.24, 0, L);
    // korpus-puszka i panel
    const kor = gest(26, 14); k.add('UpperTorso', lathe([[.4, -.4], [.66, -.36], [.7, -.26], [.7, .66], [.66, .78], [.44, .84], [.4, .92]], kor), S2, 0, 0, 0, { ...m0, s: [1, 1, .86] }); for (const y of [-.24, .64]) k.add('UpperTorso', tor(.7, .06, kor, 6), S, 0, y, 0, { rx: 90, s: [1, .86, 1], ...m0 });
    k.add('UpperTorso', rbox(.94, .66, .16, .1), T, 0, .2, .58, g).add('UpperTorso', rbox(.8, .52, .06, .05, 1), C, 0, .2, .66, g); for (const [x, y, C1] of [[-.25, .1, '#FF5A4E'], [0, .1, '#FFD23A'], [.25, .1, '#46E07A']]) k.add('UpperTorso', ball(.17, .17, .12, 8), C1, x, y, .7, L); k.add('UpperTorso', rbox(.6, .11, .05, .03, 1), '#5CE0FF', 0, .33, .69, L);
    k.add('UpperTorso', cyl(.3, .34, .16, gest(14, 9)), C, 0, .92, 0, g);
    // kluczyk do nakręcania z tyłu
    { const m = { in: MX(0, .24, -.62) }; k.add('UpperTorso', cyl(.08, .08, .34, 8), '#FFC636', 0, 0, -.12, { rx: 90, ...m0, ...m }); for (const s of [1, -1]) k.add('UpperTorso', tor(.17, .07, gest(16, 9), 6), '#FFC636', s * .2, 0, -.34, { ry: 0, ...m0, ...m }); }
    k.add('LowerTorso', lathe([[.3, -.32], [.58, -.26], [.66, -.14], [.66, .16], [.5, .26]], kor), S, 0, 0, 0, { ...m0, s: [1, 1, .88] }).add('LowerTorso', rbox(.32, .24, .12, .05, 1), '#FFC636', 0, .02, .58, m0);
    // ręce i nogi z harmonijki, kleszcze i buty
    for (const [n, s] of STRONY) { const har = (b, y0, y1, r, i0) => { const j = gest(4, 2); for (let i = 0; i < j; i++) k.add(b, tor(r, r * .42, gest(12, 8), 5), i % 2 ? S2 : S, 0, mix(y0, y1, i / (j - 1)), 0, { rx: 90, ...m0 }); k.add(b, cyl(r * .9, r * .9, abs(y0 - y1), gest(9, 6)), C, 0, (y0 + y1) / 2, 0, g); };
      k.add(n + 'UpperArm', ball(.52, .52, .52, gest(12, 8)), T, 0, .06, 0, g); har(n + 'UpperArm', -.1, -.3, .15); k.add(n + 'LowerArm', cyl(.21, .25, .4, gest(14, 8)), S2, 0, -.14, 0, m0); if (!malo()) k.add(n + 'LowerArm', tor(.235, .05, 14, 5), T, 0, -.3, 0, { rx: 90, ...g });
      k.add(n + 'Hand', ball(.42, .3, .42, gest(10, 7)), C, 0, -.04, 0, g); for (const [x, z] of [[-.15, .08], [.15, .08], [0, -.15]]) k.add(n + 'Hand', cap(.095, .16, 7), S2, x, -.24, z, m0);
      har(n + 'UpperLeg', .02, -.26, .17); k.add(n + 'LowerLeg', cyl(.21, .25, .34, gest(14, 8)), S2, 0, -.06, 0, m0).add(n + 'Foot', rbox(.56, .32, .74, .13), T, 0, -.02, .08, g).add(n + 'Foot', rbox(.6, .1, .78, .04, 1), C, 0, -.14, .08, g); }
    // ogon: przewód z wtyczką
    k.add('Tail', waz([[0, 0, .12], [.04, -.03, -.1], [.3, -.05, -.3], [.65, -.06, -.55]], .085, gest(10, 6), 6), C, 0, 0, 0, g).add('TailTip', waz([[0, 0, 0], [.12, .06, -.08], [.12, .42, -.04], [0, .74, 0]], .085, gest(10, 6), 6), C, 0, 0, 0, g).add('TailTip', loft([[0, .12, .12], [.08, .2, .17], [.34, .2, .17], [.42, .14, .12]], gest(12, 8), { e: 3 }), '#FFC636', -.02, .74, 0, g); for (const s of [1, -1]) k.add('TailTip', rbox(.07, .24, .1, .02, 1), S2, -.02 + s * .09, 1.26, 0, m0);
  } },

  // wampir: peleryna ze stojącym kołnierzem i czerwonym podbiciem, kły, medalion
  vampire: { futro: 'wampir', ubierz(k, c) {
    const N = '#1E1720', R = '#C22640', q = gest(22, 12), g = { ...G, g: 0 }, w = { g: 0 }; k.drop(...TULOW, ...RAMIONA, ...UDA, ...LYDKI, 'Tail', 'TailTip'); barki(c, .94); c.rest.Tail.set(.06, -.42, -.5); c.rest.TailTip.set(.3, .02, -.96);
    // zaczes w ząb na czole, brwi, kły
    const SG = [[1.0, .875, .775], [1.36, .875, .775], [1.5, .84, .74]]; k.add('Head', loft([[1.3, .885, .785], [1.46, .87, .77], [1.55, .78, .68]], gest(26, 14), { e: 5, d: 0 }), N, 0, 0, 0, g);
    k.add('Head', pole((u, v) => { // grzywka owinięta po obrysie głowy, z bokobrodami
      const p = u * 2 - 1, a = abs(p), x0 = Math.min(1, a / .66) * .84, t = Math.max(0, (a - .66) / .34), lo = t ? (t < .4 ? mix(1.13, .96, t / .4) : mix(.96, 1.31, (t - .4) / .6)) : 1.25 - .36 * Math.max(0, 1 - x0 / .26) ** 1.25 - .13 * Math.max(0, (x0 - .3) / .54) ** 1.5;
      const y = v < .34 ? mix(1.45, 1.33, v / .34) : mix(1.33, lo, (v - .34) / .66), A = mix(.91, .85, Math.min(1, Math.max(0, (y - 1.33) / .1))), B = A - .1, zk = B * (1 - (.84 / A) ** 5) ** .2, z = t ? mix(zk, .1, t) : B * (1 - (x0 / A) ** 5) ** .2, x = t ? A * (1 - (z / B) ** 5) ** .2 : x0;
      return [Math.sign(p) * x, y, z]; }, gest(34, 18), gest(3, 2), { gr: .05, odw: 1 }), N, 0, 0, 0, g).add('Head', ball(.5, .26, .12, gest(12, 7)), '#2A0713', 0, .285, .91, g); for (const s of [1, -1]) { k.add('Head', cap(.05, .24, 7), N, s * .43, 1.15, .79, { rz: 90 + s * 16, ...g }); k.add('Head', lathe([[.085, 0], [.066, -.13], [0, -.27]].reverse(), gest(8, 6)), '#FFFFFF', s * .15, .36, .97, { rx: 4, ...g }); }
    // biała koszula, czerwona kamizelka, czarne spodnie
    const ST = [[-.42, .5, .42], [-.14, .63, .55], [.14, .68, .57], [.44, .68, .54], [.8, .58, .44], [.94, .44, .32]], SD = [[-.34, .52, .48], [-.26, .7, .62], [.1, .73, .65], [.4, .72, .63], [.52, .66, .56]], pt = plat(ST, 2.5), pd = plat(SD, 2.6);
    k.add('UpperTorso', loft(ST, q, { e: 2.5 }), R, 0, 0, 0, g).add('LowerTorso', loft(SD, q, { e: 2.6 }), N, 0, 0, 0, g).add('UpperTorso', pole((u, v) => pt(mix(.16, .92, v), (u * 2 - 1) * mix(.06, .6, v), .03), gest(6, 4), gest(3, 2)), '#FFFFFF', 0, 0, 0, w); for (const s of [1, -1]) k.add('UpperTorso', klin(.3, .34, .14, .06, .04), '#FFFFFF', s * .06, .7, .53, { rz: -s * 76, ...w }); k.add('LowerTorso', rbox(.3, .22, .1, .05, 1), Y, ...pd(.36, 0, .03), M);
    // medalion
    k.add('UpperTorso', waz([[-.4, .84, .3], [-.24, .6, .52], [0, .44, .62], [.24, .6, .52], [.4, .84, .3]], .04, gest(14, 8), 5), Y, 0, 0, 0, M).add('UpperTorso', cyl(.2, .2, .1, gest(16, 9)), Y, 0, .3, .66, { rx: 90, ...M }).add('UpperTorso', ball(.24, .24, .16, gest(9, 6)), '#E2344A', 0, .3, .71, g);
    // peleryna: zewnętrzna czarna, podbicie czerwone
    const pel = (d, C, odw) => k.add('UpperTorso', pole((u, v) => { const f = mix(-1.05, 1.05, u), fal = .07 * v * cos(f * 10) + d; return [sin(f) * (.64 + .82 * v + fal), .84 - 1.32 * v + .12 * v * abs(cos(f * 5)), -(.46 + .74 * v ** .7 + fal) * cos(f) ** .4]; }, gest(30, 16), gest(6, 4), { odw }), C, 0, 0, 0, g);
    pel(.07, N, 0); pel(0, R, 1);
    // stojący kołnierz: dwa skrzydła za głową, poza zasięgiem uniesionych łap
    for (const [d, C, odw] of [[.08, N, 1], [0, R, 0]]) k.add('UpperTorso', pole((u, v) => { const f = mix(-1.22, 1.22, u), z = v < .3 ? v / .3 : 1, t = Math.max(0, (v - .3) / .7), h = .74 + .66 * abs(f / 1.22) ** 2; return [sin(f) * (mix(.6, 1.06, z) + .26 * t + d), mix(.74, .88, z) + h * t, -cos(f) * (mix(.46, .96, z) + .2 * t + d) - .02]; }, gest(24, 13), gest(6, 4), { odw }), C, 0, 0, 0, g);
    for (const s of [1, -1]) k.add('UpperTorso', ball(.26, .26, .2, 9), Y, s * .52, .8, .3, M); k.add('UpperTorso', waz([[.54, .8, .24], [.66, .84, 0], [.6, .84, -.3], [0, .84, -.54], [-.6, .84, -.3], [-.66, .84, 0], [-.54, .8, .24]], .07, gest(18, 10), 5), Y, 0, 0, 0, M);
    for (const [n, s] of STRONY) k.add(n + 'UpperArm', cap(.235, .26, 10), '#FFFFFF', 0, -.08, 0, w).add(n + 'LowerArm', cap(.225, .22, 10), '#FFFFFF', 0, -.1, 0, w).add(n + 'LowerArm', cyl(.255, .265, .16, gest(14, 8)), N, 0, -.26, 0, g).add(n + 'LowerArm', ball(.1, .1, .1, 6), Y, s * .24, -.26, .06, M).add(n + 'UpperLeg', cap(.27, .18, 10), N, 0, -.1, 0, g).add(n + 'LowerLeg', cyl(.26, .27, .34, 12), N, 0, -.08, 0, g);
    // ogon z grotem jak skrzydło nietoperza
    k.add('Tail', waz([[0, .1, .1], [0, .0, -.2], [.08, -.02, -.6], [.3, .02, -.96]], [.14, .14, .14, .13], gest(10, 6), gest(9, 6)), '#867D92', 0, 0, 0, w).add('TailTip', waz([[0, 0, 0], [.12, .06, -.08], [.12, .5, -.04], [.02, .86, 0]], [.13, .13, .12, .1], gest(10, 6), gest(9, 6)), '#867D92', 0, 0, 0, w).add('TailTip', ball(.3, .4, .3, gest(9, 6)), '#3A3745', .01, .92, 0, w);
  } },

  // faraon: nemes w pasy, złoty kołnierz i bransolety, berło w prawej łapie
  pharaoh: { futro: 'piasek', ubierz(k, c) {
    const N = '#2F6FE0', Z = '#FFC636', q = gest(24, 13), g = { ...G, g: 0 }, w = { g: 0 }, mt = { ...M, g: 0 }; k.drop(...TULOW, ...UDA, 'LeftEar', 'RightEar'); barki(c, 1);
    // nemes: czepiec, skrzydła po bokach, pasy
    const nu = gest(48, 20), nv = gest(8, 5), pas = f => Math.floor((f % (nu * nv)) / nu) % 2;
    dziel(k, 'Head', loft([[1.12, .93, .83], [1.3, .95, .85], [1.44, .93, .83], [1.56, .84, .75, 0, -.02], [1.66, .64, .57, 0, -.03], [1.72, .36, .32, 0, -.03]], gest(28, 16), { e: 4.4, d: 0 }), [N, Z], f => Math.floor(f / gest(28, 16)) % 2, 0, 0, 0, g);
    // chusta spływa z tyłu i po bokach do ramion
    dziel(k, 'Head', pole((u, v) => { const f = mix(-1, 1, u) * 2.18, b = Math.max(0, abs(f) - 1.1) / 1.08, r = 1 + .3 * sin(PI * Math.min(1, v * .8 + .1)) * (.45 + .55 * b), e = 2 / 4.4, s = sin(f), cc = -cos(f); const t = Math.min(1, Math.max(0, (abs(f) - .85) / .3)) * Math.min(1, Math.max(0, (2.12 - abs(f)) / .2)); return [potega(s, e) * .94 * r, mix(1.22, -.24 + .42 * t * t * (3 - 2 * t), v), potega(cc, e) * .84 * (1 + .1 * v) - .02]; }, nu, nv, { gr: .1 }), [N, Z], f => { const n = nu * nv; return f < n * 2 ? pas(f) : 1; }, 0, 0, 0, g);
    // złota opaska i ozdoba na czole: mała kocia głowa
    { const S0 = [[1.04, .885, .785], [1.3, .9, .8]], p = plat(S0, 5); k.add('Head', pole((u, v) => p(mix(1.08, 1.26, v), mix(-1.7, 1.7, u), .07), gest(24, 13), 1, { gr: .07 }), Z, 0, 0, 0, mt); k.add('Head', waz([[0, 1.16, .9], [0, 1.4, 1.0], [0, 1.62, .98], [0, 1.72, 1.1]], [.13, .13, .11, .1], gest(9, 5), gest(8, 5)), Z, 0, 0, 0, mt).add('Head', ball(.34, .28, .3, gest(11, 7)), Z, 0, 1.78, 1.14, mt); for (const s of [1, -1]) k.add('Head', klin(.15, .2, .1, .03, .02), Z, s * .1, 1.88, 1.12, { rz: -s * 14, ...mt }).add('Head', ball(.07, .08, .05, 5), '#E2344A', s * .07, 1.8, 1.28, g); }
    // uszy wystają z chusty
    for (const s of [1, -1]) k.add('Head', tri(.62, .62, .34, .12, .1), '#D79A5C', s * .58, 1.6, .02, { rz: -s * 16, ...w }).add('Head', tri(.34, .36, .08, .07, .02), '#F0908A', s * .6, 1.68, .19, { rz: -s * 16, ...w });
    // kreski przy oczach
    if (!malo()) for (const s of [1, -1]) k.add('Head', waz([[s * .62, .84, .77], [s * .74, .8, .79], [s * .82, .72, .74]], [.05, .045, .02], gest(6, 4), 5), I, 0, 0, 0, g);
    // tułów i spódniczka
    const ST = [[-.42, .5, .42], [-.14, .62, .54], [.14, .67, .57], [.44, .67, .54], [.8, .58, .44], [.94, .42, .3]], SD = malo() ? [[-.22, .8, .92, 0, -.02], [-.18, .81, .92, 0, -.02], [.04, .76, .74, 0, -.02], [.24, .72, .64], [.44, .68, .6]] : [[-.4, .78, .82, 0, -.13], [-.36, .8, .84, 0, -.13], [-.06, .76, .75, 0, -.08], [.24, .72, .64], [.44, .68, .6]], pd = plat(SD, 2.4), fd = gest(-.42, -.26);
    k.add('UpperTorso', loft(ST, q, { e: 2.5 }), '#D79A5C', 0, 0, 0, w).add('LowerTorso', loft(SD, q, { e: 2.4 }), '#FFFFFF', 0, 0, 0, w).add('LowerTorso', pole((u, v) => pd(mix(.24, .44, v), u * PI * 2, .05), gest(28, 14), 1, { zamk: 1, gr: .07 }), Z, 0, 0, 0, mt);
    k.add('LowerTorso', poly([[-.17, .3], [.17, .3], [.27, fd], [-.27, fd]], .1, .05, .03), N, ...pd(-.02, 0, .09), { rx: gest(-7, -24), ...g }).add('LowerTorso', ball(.26, .26, .14, 9), '#E2344A', ...pd(.32, 0, .1), g); for (const y of gest([.1, -.1, -.3], [.1, -.1])) k.add('LowerTorso', rbox(.36 + (.1 - y) * .16, .07, .05, .02, 1), Z, ...pd(y, 0, .155), { rx: gest(-7, -24), ...mt });
    // szeroki kołnierz w trzy pierścienie
    const kol = [[.84, Z], [.74, N], [.64, Z], [.54, '#E2344A']]; kol.forEach(([r, C], i) => { const r1 = i < 3 ? kol[i + 1][0] : .44; k.add('UpperTorso', lathe([[r, .5 + i * .1], [r, .57 + i * .1], [r1, .66 + i * .1]], gest(30, 16)), C, 0, .03, 0, { ...(C === Z ? mt : g), s: [1, 1, .86] }); }); if (!malo()) for (let i = 0; i < 16; i++) { const a = (i + .5) / 16 * PI * 2; if (abs(sin(a)) < .8) k.add('UpperTorso', ball(.14, .18, .12, 6), i % 2 ? '#E2344A' : Z, sin(a) * .83, .5, cos(a) * .73, i % 2 ? g : mt); }
    // bransolety
    for (const [n, s] of STRONY) k.add(n + 'LowerArm', cyl(.25, .27, .2, gest(16, 9)), Z, 0, -.22, 0, mt).add(n + 'UpperArm', tor(.23, .06, gest(16, 8), gest(5, 4)), Z, 0, -.12, 0, { rx: 90, ...mt }).add(n + 'LowerLeg', cyl(.265, .28, .16, gest(16, 9)), Z, 0, -.12, 0, mt);
    // berło z kocim okiem
    { const m = { in: MX(0, -.17, 0, 14, -34, 0) }; k.add('RightHand', cyl(.09, .09, 1.7, gest(10, 6)), Z, 0, 0, .42, { rx: 90, ...mt, ...m }); if (!malo()) for (const z of [.5, .74, .98]) k.add('RightHand', tor(.095, .035, 12, 5), N, 0, 0, z, { ...g, ...m }); k.add('RightHand', ball(.24, .24, .2, 8), N, 0, 0, -.44, { ...g, ...m }).add('RightHand', lathe([[.1, 0], [.26, .1], [.3, .2], [.18, .28]], gest(14, 8)), Z, 0, 0, 1.2, { rx: 90, ...mt, ...m }).add('RightHand', ball(.5, .5, .5, gest(13, 8)), '#46B4FF', 0, 0, 1.62, { ...L, mat: 'gloss', ...m }); for (const s of [1, -1]) k.add('RightHand', klin(.22, .62, .18, .05, .03), Z, s * .25, 0, 1.4, { rx: 90, ...mt, ...m }); }
    // złote piramidki krążą dookoła
    c.kosci = { Orbita: ['LowerTorso', 0, 1.1, 0] }; const n = gest(6, 4); for (let i = 0; i < n; i++) k.add('Orbita', lathe([[0, -.16], [.24, -.14], [0, .3]], 4), i % 2 ? '#FFE36B' : '#FFC636', 0, sin(i * 2.4) * .2, 2.4, { in: MX(0, 0, 0, 0, i * 360 / n), ry: i * 25, ...L });
  } },
});
for (const d of Object.values(KOTY4)) { const f = d.ubierz; d.ubierz = (k, c, q) => { f(k, c, q); lekko(k); }; }

/* ------------------------------------------------------------------ pudła */
const n4 = (fn, kosci = {}) => { const k = new Kit(); fn(k); lekko(k); return { k, kosci }; };
// punkty owalu o zaokrąglonych rogach od kąta a0 do a1 i kształt z punktów
const luk = (rx, ry, a0, a1, n, e = 4.4) => { const P = []; for (let i = 0; i <= n; i++) { const a = mix(a0, a1, i / n); P.push([potega(cos(a), 2 / e) * rx, potega(Math.round(sin(a) * 1e9) / 1e9, 2 / e) * ry]); } return P; };
const ksztalt = P => { const s = new THREE.Shape(); P.forEach(([x, y], i) => i ? s.lineTo(x, y) : s.moveTo(x, y)); s.closePath(); return s; };

export const PUDLA4 = {
  // donica: gliniana, z kocimi uszami i zadowoloną miną; kiełek osobno, obrót u podstawy łodygi
  donica: () => n4(k => {
    const T = '#E8743B', T2 = '#D8693A', o = { mat: 'matt', g: .12 }, g = { ...G, g: 0 }, r = y => y < 1.6 ? mix(2.6, 2.86, (y - .85) / .75) : 2.86 + (y - 1.6) * .11, na = (f, y, d = 0) => MX(0, 0, 0, 0, f).multiply(MX(0, y, r(y) + d, 6));
    k.add('Rzecz', lathe([[0, .04], [2.75, .04], [3.2, .22], [3.44, .62], [3.38, .84], [3.16, .86], [2.95, .66], [2, .6]], 38), T2, 0, 0, 0, { ...o, g: 0 });
    k.add('Rzecz', lathe([[2.2, .5], [2.46, .62], [2.68, 1], [2.86, 1.6], [2.98, 2.7], [3.08, 3.7], [3.1, 4.2]], 40), T, 0, 0, 0, o).add('Rzecz', lathe([[3.02, 3.92], [3.4, 3.96], [3.62, 4.14], [3.68, 4.52], [3.66, 4.92], [3.5, 5.2], [3.26, 5.28], [3.02, 5.16], [2.94, 4.5]], 40), T, 0, 0, 0, { ...o, g: .08 });
    // namalowana fala i kropki na rancie, łapka z przodu
    k.add('Rzecz', pole((u, v) => { const a = u * PI * 2, y = mix(.98 + .1 * cos(a * 9), 1.36 + .1 * cos(a * 9), v); return [sin(a) * (r(y) + .03), y, cos(a) * (r(y) + .03)]; }, 72, 1, { zamk: 1 }), '#FFF3C4', 0, 0, 0, { ...o, g: 0 });
    for (let i = 1; i < 14; i++) if (i !== 2 && i !== 12) k.add('Rzecz', ball(.46, .46, .16, 8), '#FFF3C4', 0, 4.54, 3.68, { ...o, g: 0, in: MX(0, 0, 0, 0, i * 360 / 14) }); lapka(k, 'Rzecz', MX(0, 4.56, 3.7), .5, '#FFF3C4', { mat: 'matt' });
    // uszy na rancie
    for (const s of [1, -1]) { const m = { in: MX(s * 2.3, 4.86, 1.95, -6, s * 30, -s * 15) }; k.add('Rzecz', tri(2.1, 2, .86, .36, .24), T, 0, 0, 0, { ...o, ...m }).add('Rzecz', tri(1.12, 1.08, .14, .2, .06), '#FF9CC6', 0, .42, .42, { ...m, g: 0 }); }
    // zadowolona mina
    for (const s of [1, -1]) { k.add('Rzecz', waz([[-.52, -.16, 0], [-.3, .16, .06], [0, .3, .08], [.3, .16, .06], [.52, -.16, 0]], .105, 12, 7), I, 0, 0, 0, { ...g, in: na(s * 21, 2.86, .04) }).add('Rzecz', ball(.86, .5, .16, 10), '#FF7A8C', 0, 0, 0, { g: 0, in: na(s * 34, 2.28, 0) }); for (const y of [0, 1]) k.add('Rzecz', cap(.05, .74, 6), I, 0, 0, 0, { rz: 90 + s * (y ? 9 : -9), ...g, in: na(s * 50, 2.52 - y * .34, .05) }); }
    k.add('Rzecz', poly([[-.24, .15], [.24, .15], [0, -.16]], .16, .1, .05), '#F2728C', 0, 0, 0, { ...g, in: na(0, 2.52, .06) }); for (const s of [1, -1]) k.add('Rzecz', waz([[0, .1, .02], [s * .06, -.1, .04], [s * .24, -.18, .04], [s * .4, -.04, 0]], .07, 8, 6), I, 0, 0, 0, { ...g, in: na(0, 2.28, .04) });
    // ziemia: kopczyk, grudki, kamyki
    k.add('Rzecz', lathe([[3, 4.7], [2.5, 4.92], [1.7, 5.12], [.9, 5.32], [.36, 5.44], [0, 5.46]], 30), '#5B3320', 0, 0, 0, { ...G, g: 0 }); for (let i = 0; i < 17; i++) { const a = i * 2.39996, d = 2.62 * Math.sqrt((i + 2) / 19), w = .34 + (i * .37) % .3; k.add('Rzecz', i % 5 === 3 ? ball(w * 1.1, w * .7, w, 7) : dwudz(w * 1.3, w, w * 1.2), i % 5 === 3 ? '#D7E3EE' : i % 2 ? '#5B3320' : '#7A4A2A', sin(a) * d, 5.44 - d * d * .092, cos(a) * d, { ry: i * 50, rx: i * 30, ...g }); }
    // kiełek
    const V = '#4FB35A', V2 = '#8FC94A'; k.add('Kielek', waz([[0, -.5, 0], [.05, .3, .06], [-.12, 1.1, .1], [.02, 1.95, 0]], [.4, .3, .25, .26], 14, 10), V2, 0, 0, 0, g).add('Kielek', ball(.62, .56, .62, 11), V2, .02, 1.96, 0, g);
    for (const s of [1, -1]) { const m = { in: MX(s * .06, 1.9, 0, -48, -s * 76) }; k.add('Kielek', loft([[0, .16, .15], [.24, .5, .2], [.7, .98, .25], [1.2, 1.18, .27], [1.7, 1.06, .25], [2.15, .74, .2], [2.5, .36, .14], [2.72, .05, .05]].map(([y, a, b]) => [y, a, b, 0, y * y * .06]), 16), V, 0, 0, 0, { ...g, g: .1, ...m }).add('Kielek', waz([[0, .2, .16], [0, 1.1, .32], [0, 1.9, .4], [0, 2.44, .46]], [.09, .09, .07, .03], 9, 6), V2, 0, 0, 0, { ...g, ...m }); for (const [y, x] of [[.72, 1], [.72, -1], [1.4, 1], [1.4, -1]]) k.add('Kielek', waz([[0, y, .29 + y * .03], [x * .4, y + .34, .27 + y * .07], [x * .68, y + .5, .13 + y * .1]], [.055, .05, .03], 5, 5), V2, 0, 0, 0, { ...g, ...m }); }
    k.add('Kielek', waz([[0, 2.1, 0], [.02, 2.56, .04], [.22, 2.86, .08], [.46, 2.74, .1], [.42, 2.52, .1]], [.13, .11, .1, .1, .06], 14, 7), V2, 0, 0, 0, g);
    // biedronka na liściu
    { const m = { in: MX(.06, 1.9, 0, -48, -76).multiply(MX(-.42, 1.5, .42, 82, 16)) }; k.add('Kielek', ball(.62, .44, .7, 10), '#F2384C', 0, 0, 0, { ...g, ...m }).add('Kielek', ball(.4, .32, .34, 8), I, 0, .02, .36, { ...g, ...m }).add('Kielek', ball(.06, .4, .72, 7), I, 0, .03, -.01, { ...g, ...m }); for (const [x, z] of [[.18, .08], [-.18, .08], [.17, -.18], [-.17, -.18]]) k.add('Kielek', ball(.16, .1, .16, 6), I, x, .17, z, { ...g, ...m }); }
  }, { Rzecz: ['', 0, 0, 0], Kielek: ['', 0, 5.34, 0] }),

  // transporterek: dwie plastikowe połówki, kratka na zawiasie z lewej, w środku ciemno i oczy
  transporterek: () => n4(k => {
    const R = '#FF7AC8', B = '#46B4FF', C = '#08060C', o = { ...G, g: .06 }, g = { ...G, g: 0 }, cy = 3.75, q = 20;
    for (const [c, c2, a0, a1] of [[B, '#2F8FD0', PI, PI * 2], [R, '#FF6FAE', 0, PI]]) {
      const zw = z => ksztalt([...luk(3.7, 3.3, a0, a1, 15), ...luk(3.3, 2.9, a0, a1, 9).reverse()]), zew = luk(3.5, 3.1, a0, a1, q), wew = luk(2.62, 2.3, a0, a1, q).reverse();
      k.add('Rzecz', slab(ksztalt([...zew, ...wew]), 5.6, .22), c, 0, cy, .6, o).add('Rzecz', slab(ksztalt(zew), 1.5, .5), c, 0, cy, -2.65, o);
      for (const z of [-2.2, 2.3]) k.add('Rzecz', slab(zw(z), .56, .1), c2, 0, cy, z, g);
    }
    // ciemne wnętrze
    const wn = luk(2.62, 2.3, 0, PI * 2, 32); k.add('Rzecz', pole((u, v) => { const [x, y] = wn[Math.round(u * 32)], s = v < .3 ? 1.03 : .965; return [x * s, y * s, [2.92, 2.8, -1.72][Math.round(v * 2)]]; }, 32, 2, { zamk: 1 }), C, 0, cy, 0, { g: 0 }).add('Rzecz', slab(ksztalt(wn.slice(0, 32)), .12, 0), C, 0, cy, -1.72, { g: 0 });
    // listwa między połówkami i zatrzaski
    for (const s of [1, -1]) { k.add('Rzecz', rbox(.5, .4, 5.9, .14, 1), W, s * 3.44, cy, .1, g).add('Rzecz', rbox(.84, .4, .34, .12, 1), W, s * 3.1, cy, 3.32, g); for (const z of [-1.1, 1.2]) k.add('Rzecz', rbox(.42, 1.5, .96, .16, 1), Y, s * 3.66, cy, z, M).add('Rzecz', rbox(.3, .34, .7, .1, 1), '#E09A1E', s * 3.88, cy - .5, z, M);
      // szczeliny na boku, łapka
      for (let i = 0; i < 5; i++) k.add('Rzecz', rbox(.16, 1.5, .4, .07, 1), I, s * 3.46, cy + 1.42, -1.42 + i * .76, g); lapka(k, 'Rzecz', MX(s * 3.5, cy - 1.52, .05, 0, s * 90), .86, W); }
    k.add('Rzecz', rbox(6.6, .4, .5, .14, 1), W, 0, cy, -3.3, g); k.add('Rzecz', serce(1.05, .34), W, 0, cy + 1.36, -3.42, { ...g }).add('Rzecz', serce(.72, .3), '#F2384C', 0, cy + 1.38, -3.52, g);
    // tabliczka z serduszkiem nad kratką
    k.add('Rzecz', rbox(1.9, .72, .3, .14, 1), W, 0, cy + 2.72, 3.36, g).add('Rzecz', serce(.27, .2), '#F2384C', 0, cy + 2.73, 3.52, g); for (const s of [1, -1]) k.add('Rzecz', ball(.2, .2, .1, 7), Y, s * .7, cy + 2.72, 3.5, M);
    // uchwyt, uszy, nóżki
    k.add('Rzecz', waz([[-1.6, 2.9, 0], [-1.56, 3.8, 0], [-.98, 4.42, 0], [0, 4.56, 0], [.98, 4.42, 0], [1.56, 3.8, 0], [1.6, 2.9, 0]], .38, 20, 9), B, 0, cy, -.3, o); for (const s of [1, -1]) { k.add('Rzecz', tor(.52, .19, 15, 6), Y, s * 1.6, cy + 3.12, -.3, { rx: 90, ...M });
      const m = { in: MX(s * 2.32, cy + 2.72, 2.05, -4, s * 8, -s * 15) }; k.add('Rzecz', tri(2.1, 1.96, .9, .36, .24), R, 0, 0, 0, { ...o, ...m }).add('Rzecz', tri(1.12, 1.06, .14, .2, .06), '#FFD3E1', 0, .4, .44, { ...m, g: 0 }); for (const z of [2.1, -2.2]) k.add('Rzecz', rbox(1.2, .8, 1.3, .24, 1), '#2F6FE0', s * 2.2, .42, z, g); }
    // kratka: zawias w x = 0
    const f = ksztalt(luk(2.5, 2.18, 0, PI * 2, 32).slice(0, 32)); f.holes.push(ksztalt(luk(2.02, 1.7, 0, PI * 2, 32).slice(0, 32))); const x0 = 2.55, z0 = -.32;
    k.add('Kratka', slab(f, .34, .1), W, x0, 0, z0, g); for (const x of [-1.24, -.4, .4, 1.24]) k.add('Kratka', cyl(.13, .13, 3.7, 9), '#D7E3EE', x0 + x, 0, z0, M); for (const y of [-.72, .72]) k.add('Kratka', cyl(.1, .1, 4.3, 8), '#D7E3EE', x0, y, z0 - .06, { rz: 90, ...M });
    for (const y of [-1.15, 1.15]) k.add('Kratka', cyl(.17, .17, .76, 10), '#9FB0C2', 0, y, 0, M).add('Kratka', rbox(.62, .5, .14, .06, 1), '#9FB0C2', .3, y, z0 + .2, M);
    k.add('Kratka', rbox(.66, 1.3, .3, .12, 1), Y, x0 + 2.12, 0, z0 + .24, M).add('Kratka', ball(.46, .46, .4, 10), '#F2384C', x0 + 2.12, .2, z0 + .42, g);
    // oczy w ciemności
    for (const s of [1, -1]) k.add('Oczy', ball(1.06, 1.22, .5, 12), '#FFE36B', s * .8, 0, 0, L).add('Oczy', ball(.32, .94, .3, 7), I, s * .8, 0, .16, g).add('Oczy', ball(.2, .24, .12, 5), '#FFFFFF', s * .8 + .22, .3, .26, L);
  }, { Rzecz: ['', 0, 0, 0], Kratka: ['', -2.55, 3.75, 3.62], Oczy: ['', 0, 3.7, .9] }),
};
