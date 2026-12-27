// Koty z dwóch nowych pudeł (kula do kąpieli, nocna lodówka) i same pudła. Zapis jak w koty.js i rzeczy.js, przód = +Z.
import { THREE, mix, sin, cos, PI, abs, Kit, malo, rnd, box, rbox, ball, cyl, cap, tor, lathe, slab, tri, poly, star, roundPoly, belka, G, M, L } from './bryly.js';
const LR = ['Left', 'Right'], NOGI = ['LeftUpperLeg', 'LeftLowerLeg', 'LeftFoot', 'RightUpperLeg', 'RightLowerLeg', 'RightFoot'];
const W = '#FFFDF6', I = '#1E1720', R = '#F2384C', Y = '#FFC636', RAD = PI / 180;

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

/* ------------------------------------------------------------------ koty */
export const KOTY2 = {
  /* ---------------------------------------------------------------- kula do kąpieli */
  // prosto spod prysznica: turban, ręcznik i mokry ręcznik zamiast bicza
  towel: { futro: 'cream', ubierz(k, c) {
    const A = '#FF4F93', B = '#FFD23A', K = '#69D2F2'; k.drop(...TULOW, ...UDA, ...LYDKI); bez(k, (p, x, y, z) => p.bone === 'Head' && y > 1.05 && (z < .6 || abs(x) < .36)); for (const s of [1, -1]) c.rest[s > 0 ? 'LeftEar' : 'RightEar'].set(s * .94, 1, -.02);
    k.add('Head', tor(.88, .17, 28, 8), A, 0, 1.48, -.06, { rx: 96, s: [1.08, .98, 1], ...G, g: 0 });
    lina(k, 'Head', [[0, 1.46, -.18], [0, 1.88, -.12], [0, 2.3, .02], [.04, 2.68, 0], [.06, 2.74, -.5], [0, 2.2, -1.06], [-.02, 1.6, -1.28], [0, .98, -1.3]], [1, 1.08, .98, .66, .46, .38, .34, .28], [A, B, A, W], 5, gest(24, 13), gest(16, 8));
    for (let i = 0; i < gest(6, 3); i++) { const a = i * 1.05 * gest(1, 2); k.add('Head', cyl(.05, .075, .36, 5), W, cos(a) * .17, .78, -1.31 + sin(a) * .17, { g: 0 }); }
    for (const s of [1, -1]) k.add('Head', rbox(.54, .17, .18, .07, 1), '#8C5A33', s * .44, 1.19, .79, { rz: s * 21, g: 0 });
    // ręcznik na tułowiu
    const q = gest(24, 12); k.add('UpperTorso', loft([[-.34, .8, .68], [.1, .79, .67], [.46, .77, .64]], q, { e: 2.8, d: 0, g: 0 }), A, 0, 0, 0, { ...G, g: 0 }).add('UpperTorso', ball(1.4, .7, 1.2, 8), '#F4CF98', 0, .34, 0).add('UpperTorso', tor(.72, .14, 26, 8), B, 0, .5, 0, { rx: 90, s: [1, .85, 1], ...G });
    dziel(k, 'LowerTorso', loft([[-.5, 1.02, .92], [-.38, 1, .9], [-.18, .95, .84], [.12, .87, .76], [.5, .79, .67]], q, { e: 2.8, d: 0, g: 0 }), [A, B], f => Math.floor(f / q) === 1 ? 1 : 0, 0, 0, 0, { ...G, g: 0 });
    for (let i = 0; i < gest(20, 9); i++) { const a = i / gest(20, 9) * PI * 2; k.add('LowerTorso', cyl(.055, .075, .2, 5), W, cos(a) * .97, -.58, sin(a) * .87, { g: 0 }); }
    k.add('LowerTorso', poly([[-.3, .62], [.34, .62], [.24, -.5], [-.42, -.5]], .1, .1, .03), A, .34, 0, .8, { rx: -13, ry: 14, ...G }).add('UpperTorso', ball(.42, .34, .3, 9), B, .3, .46, .66, { rz: -20, ...G });
    // bicz z ręcznika
    lina(k, 'RightHand', [[0, -.17, -.62], [0, -.17, .2], [.04, -.08, 1], [.02, .3, 1.75], [-.06, .86, 2.2], [-.02, 1.4, 2.7], [.1, 1.5, 3.4]], [.2, .17, .24, .27, .25, .21, .15], [B, W], 13, gest(26, 13), 8);
    for (let i = 0; i < 3; i++) k.add('RightHand', cap(.05, .26, 5), W, .1 + (i - 1) * .1, 1.5, 3.56, { rx: 80, ry: (i - 1) * 24, g: 0 });
    for (const [b, x, y, z, r] of [['RightHand', .1, 1.2, 3.62, .13], ['RightHand', -.1, .5, 2.4, .11], ['Head', .84, .78, .5, .1], ['Head', -.62, .28, .78, .09]].slice(0, gest(4, 1))) k.add(b, kropla(r), K, x, y, z, { ...G, g: 0 });
  } },

  // nurek: maska na czole, rurka, płetwy i dmuchana kaczka w pasie
  snorkel: { futro: 'orange', ubierz(k, c) {
    const B = '#2F6FE0', Z = '#FFD23A', D = '#FF7A2A'; c.rest.UpperTorso.y += .3; c.rest.Tail.set(.1, -.14, -1.24); k.drop('LowerTorso', ...UDA); c.rest.LeftUpperLeg.x = .46; c.rest.RightUpperLeg.x = -.46; c.rest.LeftUpperArm.x = .94; c.rest.RightUpperArm.x = -.94;
    // kaczka
    k.add('LowerTorso', tor(1.14, .4, 40, 14), Z, 0, .06, 0, { rx: 90, s: [1, .96, 1], ...G, g: .1 }).add('LowerTorso', rbox(1.3, .7, 1, .3, 1), '#F28A2E', 0, .5, 0);
    k.add('LowerTorso', waz([[0, 0, 1.1], [0, .42, 1.34], [0, .8, 1.4]], [.4, .34, .3], gest(6, 4), gest(12, 7)), Z, 0, 0, 0, { ...G, g: 0 }).add('LowerTorso', ball(.98, .92, .94, 13), Z, 0, .98, 1.44, G).add('LowerTorso', ball(.66, .2, .5, 9), D, 0, .9, 1.9, { rx: -6, ...G }).add('LowerTorso', ball(.52, .16, .4, 7), '#FF6B35', 0, .78, 1.86, { rx: 14, ...G });
    for (const s of [1, -1]) k.add('LowerTorso', ball(.17, .22, .12, 7), I, s * .25, 1.14, 1.81, { ry: s * 26, ...G, g: 0 }).add('LowerTorso', box(.06, .07, .03), '#ffffff', s * .24, 1.19, 1.87, L).add('LowerTorso', ball(.34, .6, 1.05, 9), '#FFC21A', s * 1.42, .22, -.1, { rx: 20, rz: s * -28, ...G });
    k.add('LowerTorso', lathe([[0, -.5], [.42, -.4], [.4, .1], [.2, .55], [0, .72]], 12), Z, 0, .42, -1.42, { rx: -52, s: [1.1, 1, .8], ...G });
    // maska
    const f = roundPoly([[-.72, -.3], [-.16, -.3], [0, -.2], [.16, -.3], [.72, -.3], [.76, .32], [-.76, .32]], .16); f.holes.push(roundPoly([[-.56, -.17], [-.14, -.17], [0, -.06], [.14, -.17], [.56, -.17], [.6, .2], [-.6, .2]], .1)); const m = { in: MX(0, 1.6, .68, -30) };
    k.add('Head', slab(f, .36, .07, 2), B, 0, 0, 0, { ...G, ...m }).add('Head', poly([[-.6, -.2], [.6, -.2], [.64, .24], [-.64, .24]], .1, .2, .02), '#8FE3FF', 0, 0, -.02, { ...G, ...m, g: 0 }); for (const [x, w] of [[-.34, .1], [-.18, .05]]) k.add('Head', box(w, .3, .03), '#ffffff', x, .03, .1, { rz: -24, ...L, ...m });
    k.add('Head', waz([[.72, 1.62, .62], [.95, 1.48, .1], [.84, 1.34, -.62], [0, 1.28, -.86], [-.84, 1.34, -.62], [-.95, 1.48, .1], [-.72, 1.62, .62]], .085, gest(16, 9), gest(7, 5)), '#33307A', 0, 0, 0, { ...G, g: 0 });
    // rurka
    k.add('Head', waz([[.98, .62, .72], [1.02, .3, .64], [1.12, .24, .36], [1.17, .7, .16], [1.17, 1.6, .06], [1.19, 2.72, -.06]], .115, gest(18, 9), gest(9, 6)), B, 0, 0, 0, { ...G, g: 0 }).add('Head', cyl(.17, .17, .5, 14), R, 1.19, 2.62, -.05, { ...G, g: 0 }).add('Head', cyl(.17, .17, .16, 14), W, 1.18, 2.24, -.01, { ...G, g: 0 }).add('Head', rbox(.28, .2, .24, .06), '#33307A', 1.06, 1.46, .06, G);
    // płetwy
    for (const [n, s] of [['Left', 1], ['Right', -1]]) { const q = { in: MX(0, -.1, .1, 0, s * 13) }; k.add(n + 'Foot', poly([[-.32, -.42], [.32, -.42], [.66, 1.5], [.34, 1.72], [0, 1.58], [-.34, 1.72], [-.66, 1.5]], .16, .14, .05), B, 0, 0, 0, { rx: 90, ...G, ...q, g: 0 }); if (!malo()) k.add(n + 'Foot', rbox(.7, .4, .72, .18, 1), B, 0, .1, .02, { ...G, ...q }); if (!malo()) for (const x of [-.36, 0, .36]) k.add(n + 'Foot', rbox(.09, .1, 1.05, .04, 1), '#4FB4FF', x * .86, .09, .92, { ry: x * 24, ...G, ...q, g: 0 }); }
  } },

  // syrena we własnej wannie: ogon steruje, kółka jadą
  mermaid: { futro: 'white', ubierz(k, c) {
    const T = '#FF7AC8', O = '#2E9E8F', O2 = '#46C8D8', P = '#C06BFF', q = gest(30, 14); k.drop('UpperTorso', 'LowerTorso', 'Tail', 'TailTip', ...NOGI);
    c.rest.UpperTorso.y += .3; c.rest.Head.y = .98; for (const s of [1, -1]) c.rest[(s > 0 ? 'Left' : 'Right') + 'UpperArm'].set(s * 1.66, .8, .1);
    k.add('LowerTorso', loft([[-.4, .74, .86], [-.34, .98, 1.12], [-.1, 1.16, 1.32], [.4, 1.3, 1.48], [.9, 1.38, 1.56], [1.04, 1.5, 1.68], [1, 1.34, 1.52], [.7, 1.2, 1.38]], q, { e: 2.3, g: 0 }), T, 0, 0, 0, { ...G, g: .12 }).add('LowerTorso', tor(1.48, .12, 40, 8), Y, 0, 1.04, 0, { rx: 90, s: [1, 1.12, 1], ...M });
    k.add('LowerTorso', ball(2.8, .7, 3.1, 12), '#FFFFFF', 0, .9, 0, { ...G, g: 0 }); const B = [[-1.02, 1.12, .95, 1.1], [-.4, 1.2, 1.3, .96], [.34, 1.14, 1.36, 1.1], [1, 1.16, .92, .96], [1.18, 1.1, -.3, 1.1], [-1.2, 1.1, -.3, 1.06], [-.72, 1.16, -1.08, 1.1], [.92, 1.12, -1.02, .8], [.62, .74, 1.66, .7], [-.98, .66, 1.36, .6], [.3, .36, 1.62, .42]]; B.slice(0, gest(11, 8)).forEach(([x, y, z, r], i) => k.add('LowerTorso', ball(r, r * .92, r, gest(9, 7)), i % 3 === 1 ? '#EAF7FF' : '#FFFFFF', x, y, z, { ...G, g: .1 }));
    for (const x of [1, -1]) for (const z of [1, -1]) k.add('LowerTorso', ball(.5, .52, .5, 8), Y, x * .84, -.28, z * .92, M).add('LowerTorso', cyl(.25, .25, .18, 14), '#8A4FD0', x * .98, -.5, z * 1.02, { rz: 90, ...G, g: 0 }).add('LowerTorso', ball(.26, .2, .2, 6), Y, x * 1.02, -.5, z * 1.02, M);
    muszla(k, 'LowerTorso', MX(0, .02, 1.44, -14), .62, ['#FFFDF6', '#FFD97A']);
    // ogon: łuski w dwóch kolorach, na końcu płetwa
    c.rest.Tail.set(.56, .9, -1.16); const m = gest(12, 8), n = gest(13, 8); dziel(k, 'Tail', waz([[-.1, -.5, .3], [0, .16, -.24], [.12, .56, -.8], [.38, .98, -1.26], [.68, 1.48, -1.5]], [.64, .62, .48, .31, .19], n, m, null, n * PI / m), [O, O2], f => { const i = Math.floor(f / m), s = f % m; return i < n && (i + s) % 2 ? 1 : 0; }, 0, 0, 0, { ...G, g: 0 });
    c.rest.TailTip.set(.68, 1.48, -1.5); k.add('TailTip', ball(.5, .44, .44, 9), P, 0, 0, 0, { ...G, g: 0 });
    for (const s of [1, -1]) { const p = { in: MX(0, .02, 0, -12, 0, -s * 54 - 4) }; k.add('TailTip', loft([[0, .16, .15], [.35, .42, .15], [.85, .6, .12], [1.3, .5, .09, s * .06], [1.62, .26, .06, s * .16], [1.78, .05, .03, s * .24]], gest(14, 8)), P, 0, 0, 0, { ...G, ...p, g: .1 }); if (!malo()) for (const x of [-.26, 0, .26]) k.add('TailTip', cap(.045, .86, 5), '#FF9AD6', x * .9, .8, -.13, { rz: -x * 30, ...L, ...p }).add('TailTip', cap(.045, .86, 5), '#FF9AD6', x * .9, .8, .13, { rz: -x * 30, ...L, ...p }); }
    // rozgwiazda, muszla, berło
    k.add('Head', star(5, .46, .22, .2, .1, .07), '#FF7A2A', .56, 1.5, .6, { rz: 14, rx: -28, ...G }); muszla(k, 'Head', MX(-.52, 1.4, .56, -30, -8, 16), .46, [T, '#FFFDF6']); if (!malo()) k.add('Head', ball(.18, .18, .1, 7), '#FFE1A0', .56, 1.53, .72, { ...G, g: 0 });
    belka(k, 'RightHand', [0, -.95, .06], [0, .95, .14], .08, .08, Y, M, 9); muszla(k, 'RightHand', MX(0, 1, .14), .66, ['#FFFDF6', T]); k.add('RightHand', ball(.36, .36, .36, 9), '#EAF7FF', 0, 1.02, .3, { ...G, g: 0 }).add('RightHand', ball(.26, .26, .26, 7), Y, 0, -.98, .06, M);
  } },

  // rekin: twarz w paszczy, wielka płetwa na grzbiecie
  shark: { futro: 'grey', ubierz(k, c) {
    const S = '#2F8FD0', D = '#1F6FA8', B = '#F6F9FC'; k.drop('LeftEar', 'RightEar', 'Tail', 'TailTip', ...TULOW, ...RAMIONA, ...UDA, ...LYDKI); bez(k, (p, x, y, z) => p.bone === 'Head' && z < .5 && p.c.getHexString() === '6e6a7b');
    wasy(k); const zo = kaptur(k, S, '#C22640', B, { r: 1.46, ot: 1.2, y: .84, z: -.12 });
    for (let i = 0, n = gest(14, 10); i < n; i++) { const a = i / n * 360 + 90, g = (sin(a * RAD) > .3 ? 1.25 : 1) * gest(1, 1.25); k.add('Head', zab(.34 * g, .4 * g, gest(6, 4)), '#FFFDF6', 1.14, 0, 0, { rz: 90, ry: 34, in: MX(0, .84, zo + (sin(a * RAD) > .3 ? .14 : .04), 0, 0, a), ...G, g: 0 }); }
    k.add('Head', loft([[-1.25, .5, .16, 0, .34], [-.95, .86, .4, 0, .2], [-.55, 1.06, .58, 0, .06], [.1, 1.02, .56], [.7, .8, .45, 0, -.02], [1.2, .52, .32, 0, -.05], [1.52, .22, .16, 0, -.08]], gest(22, 12)), S, 0, 2.3, .28, { rx: 80, ...G, g: 0 });
    for (const s of [1, -1]) k.add('Head', ball(.44, .48, .3, 10), I, s * 1, 2.12, .72, { ry: s * 58, ...G, g: 0 }).add('Head', box(.1, .1, .06), '#ffffff', s * 1.1, 2.22, .84, { ry: s * 58, ...L }).add('Head', rbox(.56, .16, .24, .07), D, s * .97, 2.36, .74, { ry: s * 54, rz: s * 14, ...G });
    const pl = [[-.1, .56, 1.2], [.42, .5, 1.02, 0, -.08], [1, .4, .78, 0, -.32], [1.5, .28, .52, 0, -.7], [1.86, .16, .29, 0, -1.08], [2, .04, .08, 0, -1.28]]; k.add('Head', loft(pl, gest(18, 10), { e: 1.7 }), D, 0, 2.04, -.62, { rx: -10, ...G, g: 0 });
    // tułów, łapy z płetwami, ogon
    k.add('UpperTorso', rbox(1.66, 1.4, 1.36, .5, 3), S, 0, .22, 0, G).add('UpperTorso', ball(1.24, 1.5, .5, 12), B, 0, .14, .5, { ...G, g: 0 }).add('LowerTorso', rbox(1.7, .92, 1.4, .42, 3), S, 0, .12, 0, G).add('LowerTorso', ball(1.16, .8, .4, 10), B, 0, .16, .56, { ...G, g: 0 });
    for (const [n, s] of [['Left', 1], ['Right', -1]]) { k.add(n + 'UpperArm', cap(.3, .24, 12), S, 0, -.08, 0, G).add(n + 'LowerArm', cap(.28, .2, 12), S, 0, -.12, 0, G).add(n + 'LowerArm', loft([[-.36, .5, .13, 0], [0, .42, .12, s * .1], [.4, .27, .09, s * .3], [.72, .1, .05, s * .5], [.84, .02, .02, s * .58]], gest(12, 8), { e: 1.8 }), D, s * .2, -.2, -.1, { rz: -s * 78, ry: s * 20, ...G, g: 0 }); k.add(n + 'UpperLeg', rbox(.7, .5, .74, .22, 2), S, 0, -.12, 0, G).add(n + 'LowerLeg', rbox(.62, .4, .64, .18, 2), S, 0, -.1, 0, G).add(n + 'Foot', rbox(.72, .38, .92, .18, 2), S, 0, 0, .06, G); }
    c.rest.Tail.set(0, -.2, -.6); k.add('Tail', waz([[0, .1, .35], [0, .02, -.3], [.1, .16, -.95], [.24, .44, -1.45]], [.56, .5, .32, .2], gest(9, 5), gest(13, 8)), S, 0, 0, 0, { ...G, g: 0 }); c.rest.TailTip.set(.24, .44, -1.45);
    for (const [rx, l] of [[-22, 1], [-138, .74]]) k.add('TailTip', loft([[-.1, .16, .3], [.4, .13, .3, 0, -.08], [.9, .09, .2, 0, -.26], [1.25, .04, .09, 0, -.46], [1.36, .01, .02, 0, -.54]].map(([y, a, b, x, z = 0]) => [y * l, a, b, 0, z * l * (rx < -90 ? -1 : 1)]), gest(12, 8), { e: 1.8 }), D, 0, 0, 0, { rx, ...G, in: MX(0, 0, -.05, 0, 38), g: 0 });
  } },

  // król wanny: korona z muszli, broda z piany, peleryna jak fala i trójząb
  triton: { futro: 'tux', ubierz(k, c) {
    const Z = '#FFC636', N = '#2F6FE0', F1 = '#FFFFFF', F2 = '#EAF7FF', S = '#46C8D8'; k.drop('Tail', 'TailTip');
    // korona między uszami
    k.drop('LowerTorso', ...UDA); if (malo()) k.drop('UpperTorso').add('UpperTorso', cyl(.6, .74, .96, 8), '#3A3745', 0, .3, 0); for (const s of [1, -1]) c.rest[s > 0 ? 'LeftEar' : 'RightEar'].set(s * .84, 1.2, -.05);
    k.add('Head', lathe([[.66, 0], [.8, .02], [.9, .44], [.82, .46], [.66, .1]], 26), Z, 0, 1.46, 0, M).add('Head', tor(.78, .09, 26, 7), Z, 0, 1.5, 0, { rx: 90, ...M }).add('Head', ball(1.62, .84, 1.62, 10), '#2F6FE0', 0, 1.6, 0, { ...G, g: 0 });
    for (let i = 0; i < 8; i++) { const a = i * 45, h = { in: MX(0, 1.5, 0, 0, a) }; if (!i) muszla(k, 'Head', MX(0, 1.84, .86, 4), .8, ['#FFF1B8', Z], M); else if (i % 2) { k.add('Head', lathe([[.18, 0], [.14, .36], [0, .84]], gest(9, 5)), Z, 0, .3, .82, { ...h, rx: 8, ...M }).add('Head', ball(.3, .3, .3, gest(7, 5)), '#FFFDF6', 0, 1.14, .94, { ...G, ...h, g: 0 }); if (!malo()) k.add('Head', kam(.13, .16), i % 4 === 1 ? S : R, 0, .2, .88, { ...G, ...h, g: 0 }); } else k.add('Head', lathe(malo() ? [[.22, 0], [.2, .3], [0, .66]] : [[.2, 0], [.24, .12], [.16, .2], [.19, .32], [.11, .4], [.13, .5], [0, .74]], gest(9, 5)), '#FFF1B8', 0, .3, .82, { ...h, ...M }); }
    k.add('Head', ball(.32, .32, .26, 9), '#EAF7FF', 0, 1.86, 1.02, { ...G, g: 0 });
    // broda z piany
    const br = [[-.8, .5, .56, .42], [.8, .5, .56, .42], [-.68, .16, .76, .5], [.68, .16, .76, .5], [-.36, .04, .9, .5], [.36, .04, .9, .5], [0, .06, .94, .5], [-.44, -.28, .88, .52], [.44, -.28, .88, .52], [0, -.28, .98, .56], [-.2, -.6, .94, .46], [.22, -.62, .92, .46], [.02, -.9, .96, .38]]; br.forEach(([x, y, z, r], i) => { if (malo() && [4, 5, 7, 8, 11].includes(i)) return; k.add('Head', ball(r * 1.1, r, r, 6), i % 3 === 2 ? F2 : F1, x, y, z, { ...G, g: .08 }); });
    if (!malo()) for (const [x, d] of [[-.58, 1], [.6, .84]]) k.add('Head', waz([[x, .1, .92], [x * 1.1, -.24, 1.1], [x * .84, -.58, 1.08], [x * 1.1, -.92 * d, 1.1]], [.12, .11, .09, .01], gest(8, 5), gest(6, 5)), '#46C878', 0, 0, 0, { ...G, g: 0 });
    // peleryna: fala z pianą na brzegu
    const nu = gest(16, 10), nv = gest(8, 6), fala = (u, v) => { const x = u * 2 - 1, w = mix(.78, 1.75, v ** .8), z = -.62 - .62 * v ** 1.5 + .42 * x * x * (1 - v * .3) - (v > .72 ? (v - .72) * 1.5 : 0) + .1 * v * cos(x * PI * 3); return [x * w, .78 - v * 1.78 + (v > .8 ? (v - .8) * .9 : 0), z]; };
    dziel(k, 'UpperTorso', pole(fala, nu, nv, { gr: .09 }), [N, '#46B4FF', '#8FE3FF'], f => { if (f >= nu * nv * 2) return 0; const v = (Math.floor((f % (nu * nv)) / nu) + .5) / nv; return v < .58 ? 0 : v < .8 ? 1 : 2; }, 0, 0, 0, { ...G, g: 0 });
    for (let i = 0; i < gest(9, 6); i++) { const u = (i + .5) / gest(9, 6), [x, y, z] = fala(u, 1), r = [.5, .38, .46][i % 3]; k.add('UpperTorso', ball(r * 1.2, r, r, gest(8, 6)), i % 2 ? F2 : F1, x, y + .04, z, { ...G, g: .1 }); }
    k.add('UpperTorso', tor(.7, .17, 26, 8), Z, 0, .82, -.04, { rx: 84, s: [1, .84, 1], ...M }); for (const s of [1, -1]) muszla(k, 'UpperTorso', MX(s * .78, .72, .12, -20, s * 46, -s * 30), .46, ['#FFFDF6', '#FFD97A'], { ile: gest(5, 3) });
    // naszyjnik i spódnica z łusek
    if (!malo()) for (const x of [-.52, -.28, .28, .52]) k.add('UpperTorso', ball(.2, .2, .2, 6), '#FFFDF6', x, .34 - (.6 - abs(x)) * .5, .64, { ...G, g: 0 });
    const q = gest(20, 12); dziel(k, 'LowerTorso', loft([[-.26, 1, .82], [-.06, .95, .78], [.15, .88, .73], [.36, .8, .66]], q, { e: 2.6, d: 0, g: 0 }), ['#2E9E8F', '#46C8D8'], f => (Math.floor(f / q) + Math.floor((f % q) / 2)) % 2, 0, 0, 0, { ...G, g: 0 }); if (!malo()) k.add('LowerTorso', loft([[.24, .86, .72], [.3, .9, .76], [.44, .88, .74], [.5, .8, .68]], q, { e: 2.6, d: 0, g: 0 }), Z, 0, 0, 0, M);
    for (const n of LR) k.add(n + 'LowerArm', cyl(.27, .27, .24, 14), Z, 0, -.2, 0, M);
    // trójząb
    belka(k, 'RightHand', [0, -1.15, .02], [0, 2.3, .1], .1, .1, Z, M, 10); k.add('RightHand', ball(.36, .36, .36, 8), '#5CE0E6', 0, 2.2, .1, { ...G, g: 0 }).add('RightHand', tor(.24, .07, 14, 5), Z, 0, 2.02, .1, { rx: 90, ...M }).add('RightHand', ball(.28, .28, .28, 7), Z, 0, -1.2, .02, M);
    k.add('RightHand', waz([[-.66, 3.1, .1], [-.68, 2.72, .1], [-.42, 2.42, .1], [0, 2.34, .1], [.42, 2.42, .1], [.68, 2.72, .1], [.66, 3.1, .1]], .1, gest(16, 10), gest(8, 5)), Z, 0, 0, 0, M); belka(k, 'RightHand', [0, 2.3, .1], [0, 3.3, .1], .1, .09, Z, M, 9);
    for (const [x, y] of [[-.66, 3.06], [0, 3.28], [.66, 3.06]]) k.add('RightHand', loft([[.1, .06, .06], [0, .29, .11], [.78, .012, .012]], 8, { e: 1 }), '#FFF1B8', x, y, .1, M);
    // bańki dookoła
    c.kosci = { Orbita: ['LowerTorso', 0, 1.2, 0] }; for (const [a, y, r] of [[0, -.3, .5], [1.2, .05, .34], [2.3, -.7, .42], [3.5, -.1, .56], [4.7, -.6, .32], [5.5, .1, .4]].slice(0, gest(6, 4))) k.add('Orbita', ball(r, r, r, gest(8, 5)), '#8FE3FF', cos(a) * 2.5, y, sin(a) * 2.5, { ...G, g: 0 }); if (!malo()) for (const [a, y, r] of [[0, -.3, .5], [1.2, .05, .34], [2.3, -.7, .42], [3.5, -.1, .56], [4.7, -.6, .32], [5.5, .1, .4]]) k.add('Orbita', dwudz(r * .3, r * .22, r * .3), '#FFFFFF', cos(a) * 2.5 + r * .16, y + r * .42, sin(a) * 2.5 + r * .16, L);
  } },

  /* ---------------------------------------------------------------- nocna lodówka */
  // taco: półksiężyc muszli, w środku sałata, pomidor, ser i kot
  taco: { futro: 'orange', ubierz(k, c) {
    const T = '#FFC21A', A = 1.62, H = 2.1, r0 = .64; k.drop(...TULOW, ...UDA, ...LYDKI); c.rest.Head.y = 1.16; for (const s of [1, -1]) c.rest[(s > 0 ? 'Left' : 'Right') + 'UpperArm'].set(s * 1.5, .78, 0); c.rest.Tail.set(.1, -.2, -.62);
    const prof = s => { const a = abs(s), m = r0 * PI / 2; return a < m ? [r0 * (1 - cos(a / r0)), r0 * sin(a / r0)] : [r0 + (a - m) * .975, r0 + (a - m) * .2]; };
    const mu = (u, v) => { const t = PI * mix(.03, .97, u), S = H * sin(t) ** .82, s = (v * 2 - 1) * S, [y, z] = prof(s); return [cos(t) * A * (1 + .06 * y), -.66 + y, Math.sign(s) * z]; };
    k.add('UpperTorso', pole(mu, gest(24, 12), gest(16, 10), { gr: .13 }), T, 0, 0, 0, { ...G, g: .16 });
    for (const [u, v] of [[.3, .86], [.52, .74], [.68, .9], [.42, .6], [.62, .62], [.24, .7], [.3, .14], [.52, .26], [.7, .12], [.42, .4], [.66, .36], [.8, .28]].filter((_, i) => !malo() || i % 2 || i > 5)) { const p = mu(u, v), d = [mu(u + .02, v), mu(u, v + .02)].map(q => new THREE.Vector3(...q.map((x, i) => x - p[i]))), nn = d[0].cross(d[1]).normalize(); if (nn.z * p[2] < 0) nn.negate(); const w = MX(...p); w.multiply(new THREE.Matrix4().makeRotationFromQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), nn))); k.add('UpperTorso', ball(.2 + (u * 37 % 1) * .14, .2 + (v * 23 % 1) * .1, .08, 6), '#E5A800', 0, 0, .045, { ...G, in: w, g: 0 }); }
    k.add('UpperTorso', ball(2.5, 1.3, 1.24, 10), '#8C5A33', 0, .42, 0, G);
    // nadzienie na łuku
    for (const s of [1, -1]) { const sal = (u, v) => { const t = PI * mix(.1, .9, u), S = H * sin(t) ** .82, [y, z] = prof(S); return [cos(t) * (A * (1 + .06 * y) + v * .16), -.7 + y + v * .44, s * (z - .16 + v * (.12 + .15 * cos(u * PI * gest(15, 9))))]; }; k.add('UpperTorso', pole(sal, gest(44, 20), gest(2, 1), { gr: .07 }), s > 0 ? '#8FC94A' : '#8FC94A', 0, 0, 0, { ...G, g: .2 }); }
    for (const [u, s, r] of [[.24, 1, .62], [.76, 1, .66], [.2, -1, .6], [.5, -1, .72], [.8, -1, .62]]) { const t = PI * u, [y, z] = prof(H * sin(t) ** .82); k.add('UpperTorso', cyl(r / 2, r / 2, .16, 14), R, cos(t) * A * 1.02, -.42 + y, s * (z - .3), { rx: 90 - s * 10, rz: 0, ...G, g: 0 }); if (!malo()) k.add('UpperTorso', cyl(r / 2 - .08, r / 2 - .08, .2, 12), '#FF6B5E', cos(t) * A * 1.02, -.42 + y, s * (z - .3), { rx: 90 - s * 10, ...G, g: 0 }); }
    for (let i = 0; i < gest(20, 10); i++) { const a = i / gest(20, 10) * PI * 2; k.add('UpperTorso', malo() ? box(.12, .1, .66) : rbox(.12, .11, .66, .04, 1), i % 3 ? '#FFD93B' : '#FFB81F', cos(a) * .92, .92 + (i % 3) * .08, sin(a) * .66, { ry: 90 - a / RAD + (i % 5 - 2) * 14, rx: (i % 4) * 9 + 6, ...G, g: 0 }); }
  } },

  // pączek jako koło ratunkowe, na głowie krem z wisienką
  donut: { futro: 'calico', ubierz(k, c) {
    const Rd = 1.14, r = .54, P = '#FF7AC8'; c.rest.UpperTorso.y += .56; c.rest.Tail.set(.1, -.16, -1.6); k.drop('LowerTorso', ...UDA); for (const s of [1, -1]) c.rest[(s > 0 ? 'Left' : 'Right') + 'UpperArm'].x = s * .92;
    k.add('LowerTorso', tor(Rd, r, 40, 16), '#DDA05E', 0, .14, 0, { rx: 90, ...G, g: .12 }).add('LowerTorso', rbox(1.34, 1.3, 1.04, .38, 2), '#FFF6EA', 0, .5, 0);
    const kr = (u, v) => { const f = -u * PI * 2, a = mix(-.02 + .24 * sin(f * 6) + .16 * sin(f * 11 + 1), PI + .5, v), d = r * (v < .01 || v > .99 ? .96 : 1.09); return [cos(f) * (Rd + cos(a) * d), .14 + sin(a) * d, sin(f) * (Rd + cos(a) * d)]; };
    k.add('LowerTorso', pole(kr, gest(44, 20), gest(9, 5), { zamk: 1 }), P, 0, 0, 0, { ...G, g: 0 });
    const n = gest(34, 16), C = ['#FFFDF6', '#FFD23A', '#46B4FF', '#46E07A', '#F2384C', '#8A4FD0']; for (let i = 0; i < n; i++) { const f = i * 2.39996, a = mix(.12, 2.2, (i * .75488) % 1), nn = new THREE.Vector3(cos(f) * cos(a), sin(a), sin(f) * cos(a)), t = new THREE.Vector3(-sin(f), 0, cos(f)).applyAxisAngle(nn, i * 1.9), m = new THREE.Matrix4().makeBasis(t, nn, t.clone().cross(nn)).setPosition(cos(f) * Rd + nn.x * r * 1.1, .14 + nn.y * r * 1.1, sin(f) * Rd + nn.z * r * 1.1); k.add('LowerTorso', malo() ? box(.26, .1, .1) : cap(.052, .17, 5), C[i % 6], 0, .02, 0, { rz: malo() ? 0 : 90, ...G, in: m, g: 0 }); }
    // czapeczka
    const h = { in: MX(0, 1.5, .18, 4, 0, 0) }; k.add('Head', lathe([[0, -.06], [.36, -.06], [.46, .24], [0, .24]], 16), '#46C8D8', 0, 0, 0, { ...G, ...h }); for (const [y, w] of [[.32, 1.06], [.56, .8], [.78, .54]]) k.add('Head', ball(w, w * .46, w, gest(10, 7)), '#FFFDF6', 0, y, 0, { ...G, ...h, g: .1 }); k.add('Head', ball(.32, .32, .32, 9), R, 0, 1.06, 0, { ...G, ...h, g: 0 }); if (!malo()) k.add('Head', waz([[0, 1.18, 0], [.04, 1.36, 0], [.16, 1.5, 0]], .025, 5, 5), '#2F8743', 0, 0, 0, { ...G, ...h, g: 0 });
  } },

  // kawałek pizzy: szpic w dół, brzeg z ciasta jak kaptur
  pizza: { futro: 'cream', ubierz(k, c) {
    const S = '#FFCB1F', B = '#DDA05E', p = '#C22640', dp = '#8E1F2E'; for (const s of [1, -1]) c.rest[(s > 0 ? 'Left' : 'Right') + 'UpperArm'].x = s * 1; c.rest.Tail.set(.22, -.34, -.7);
    const wycinek = (r, a, o = 0) => { const P = [[0, o]], n = 2; for (let i = 0; i <= n; i++) { const t = mix(-a, a, i / n) * RAD; P.push([sin(t) * r, cos(t) * r]); } return P; }, luk = (r, a, n = 6) => [...Array(n + 1).keys()].map(i => { const t = mix(-a, a, i / n) * RAD; return [sin(t) * r, cos(t) * r, 0]; });
    const kawal = (m, r, a, gr, pe, w, bas, ser) => {
      if (!malo() || r > 2) k.add('UpperTorso', poly(wycinek(r - .06, a - 1.6, .16), gr + .08, .12, .03), '#E2344A', 0, 0, 0, { ...G, in: m, g: 0 });
      k.add('UpperTorso', poly(wycinek(r, a), gr, .12, .05), B, 0, 0, 0, { ...G, in: m, g: 0 }).add('UpperTorso', poly(wycinek(r - .12, a - 3.2, .34), gr + .18, .12, .05), S, 0, 0, 0, { ...G, in: m, g: 0 });
      k.add('UpperTorso', waz(luk(r + .06, a + 1.5), [w * .8, w * 1.04, w, w * 1.08, w * .96, w * 1.05, w * .8], gest(16, 9), gest(11, 7), (t, u) => 1 + .06 * cos(u * 31)), '#C98A4B', 0, 0, 0, { ...G, in: m, g: 0 });
      for (const [d, t, q] of pe) { const x = sin(t * RAD) * d, y = cos(t * RAD) * d; if (!malo() || r > 2) k.add('UpperTorso', cyl(q, q, gr + .26, 16), dp, x, y, 0, { rx: 90, ...G, in: m, g: 0 }); k.add('UpperTorso', cyl(q * .8, q * .8, gr + .31, 14), p, x, y, 0, { rx: 90, ...G, in: m, g: 0 }); }
      for (const [d, t, o] of bas) k.add('UpperTorso', ball(.2, .42, gr + .3, 7), '#3C9A4C', sin(t * RAD) * d, cos(t * RAD) * d, 0, { rz: o, ...G, in: m, g: 0 });
      // ciągnący się ser
      for (const [u, l, s] of ser.slice(0, malo() ? r > 2 ? 3 : 0 : 9)) { const t = (a - 3.4) * RAD * s, x = sin(t) * r * u, y = cos(t) * r * u; k.add('UpperTorso', waz([[x - s * .14, y + .14, 0], [x + s * .04, y - .04, 0], [x + s * .08, y - l * .6, 0], [x + s * .08, y - l, 0]], [.2, .15, .1, .13, .02], gest(7, 5), gest(8, 5)), S, 0, 0, 0, { ...G, in: m, g: 0 }); }
    };
    kawal(MX(0, -.8, -1.04), 3.46, 25, .2, [[2.86, -13, .38], [2.8, 11, .4], [2.05, -2, .4], [1.3, 6, .27]], .27, [[2.42, -14, 40], [2.36, 9, -30], [1.62, -9, 20]], [[.78, .62, 1], [.5, .46, 1], [.66, .7, -1], [.36, .4, -1]]);
    kawal(MX(0, -.78, .82, -4), 1.58, 35, .16, [[1.18, -20, .22], [1.14, 17, .23], [.72, -3, .2]], .15, malo() ? [] : [[.98, 0, 60]], [[.74, .4, 1], [.62, .46, -1]]);
    // ser przerzucony przez ramiona
    for (const s of [1, -1]) k.add('UpperTorso', waz([[s * .62, .5, .86], [s * .7, .86, .5], [s * .72, .94, 0], [s * .72, .84, -.5], [s * .7, .6, -.98]], [.14, .1, .085, .1, .14], gest(10, 6), gest(7, 5)), S, 0, 0, 0, { ...G, g: 0 });
  } },

  // kot wyskakuje z urodzinowego tortu
  cake: { futro: 'white', ubierz(k, c) {
    const P = '#FF6FAE', K = '#8C5A33'; k.drop(...TULOW, ...UDA); c.rest.UpperTorso.y += .35; c.rest.Head.y = 1.06; c.rest.Tail.set(.1, -.02, -1.42); for (const s of [1, -1]) { c.rest[(s > 0 ? 'Left' : 'Right') + 'UpperArm'].set(s * 1.36, 1.02, 0); c.rest[(s > 0 ? 'Left' : 'Right') + 'UpperLeg'].x = s * .5; }
    const polewa = (r, y, d, n, f0, c1) => k.add('UpperTorso', pole((u, v) => { const f = -u * PI * 2, w = d * (.5 + .34 * sin(f * n + f0) + .24 * sin(f * (n * 2 - 1) + 2)), q = [[r * .55, y + .07], [r * .93, y + .08], [r + .06, y - .04], [r + .08, y - w * .6], [r + .07, y - w - .02], [r - .04, y - w - .1]][Math.round(v * 5)]; return [cos(f) * q[0], q[1], sin(f) * q[0]]; }, gest(44, 20), 5, { zamk: 1, odw: 1 }), c1, 0, 0, 0, { ...G, g: 0 });
    k.add('UpperTorso', cyl(1.78, 1.62, .12, 30), '#FFD97A', 0, -.86, 0, { ...G, g: 0 }).add('UpperTorso', lathe([[0, -.82], [1.5, -.82], [1.56, -.72], [1.56, .02], [1.46, .14], [0, .14]], 30), K, 0, 0, 0, { ...G, g: .06 }).add('UpperTorso', tor(1.55, .1, 34, 6), W, 0, -.76, 0, { rx: 90, ...G, g: 0 }).add('UpperTorso', cyl(1.575, 1.575, .13, 30, true), '#FFD93B', 0, -.36, 0, { ...G, g: 0 }).add('UpperTorso', lathe([[0, .1], [1.1, .1], [1.12, .96], [1.02, 1.08], [0, 1.08]], 28), P, 0, 0, 0, { ...G, g: .06 }).add('UpperTorso', tor(1.12, .09, 30, 6), W, 0, .2, 0, { rx: 90, ...G, g: 0 });
    polewa(1.56, .14, .62, 7, 0, W); polewa(1.12, 1.08, .44, 6, 1, W);
    const C = ['#46B4FF', '#FFD23A', '#46E07A', '#8A4FD0', '#FF8A3D']; [58, 122, 218, 270, 322].forEach((a, i) => swieca(k, 'UpperTorso', cos(a * RAD) * 1.34, .2, sin(a * RAD) * 1.34, C[i], .7));
    for (const a of [90, 30, 150, 244, 296]) { const x = cos(a * RAD) * 1.34, z = sin(a * RAD) * 1.34; k.add('UpperTorso', ball(.5, .3, .5, 8), '#FFFFFF', x, .26, z, { ...G, g: .1 }).add('UpperTorso', ball(.34, .34, .34, 8), R, x, .46, z, { ...G, g: 0 }); }
    if (!malo()) for (let i = 0; i < 10; i++) { const a = i * .628 + .3; k.add('UpperTorso', ball(.15, .15, .1, 6), C[i % 5], cos(a) * 1.13, .42 + (i % 3) * .13, sin(a) * 1.13, { ry: 90 - a / RAD, ...G, g: 0 }); }
    // czapeczka imprezowa
    const h = { in: MX(-.06, 1.48, .1, 0, 0, 9) }, q = gest(18, 10); dziel(k, 'Head', loft([[0, .52, .52], [.32, .4, .4], [.64, .27, .27], [.96, .15, .15], [1.24, .03, .03]], q), ['#46B4FF', '#FFD23A'], f => Math.floor(f / q) % 2, 0, 0, 0, { ...G, ...h, g: 0 }); k.add('Head', ball(.36, .36, .36, 8), P, 0, 1.28, 0, { ...h, g: 0 }).add('Head', tor(.5, .08, 20, 6), W, 0, .03, 0, { rx: 90, ...G, ...h, g: 0 });
  } },

  // złoty tuńczyk: najrzadszy kot gry
  tuna: { futro: 'white', ubierz(k, c) {
    const Z = '#FFC636', D = '#F2A21E', J = '#FFF1B8'; k.drop('LeftEar', 'RightEar', 'Tail', 'TailTip', ...TULOW, ...RAMIONA, ...UDA);
    wasy(k); const zo = kaptur(k, '#FFD23A', '#8E1F2E', J, { r: 1.44, ot: 1.18, y: .84, z: -.12, s: [1, 1.12, 1], mat: M, luski: D });
    // pysk ryby nad twarzą, oczy, skrzela
    k.add('Head', loft([[-1.1, .84, .46, 0, .06], [-.5, 1.06, .56], [.1, .98, .5], [.7, .7, .38, 0, -.04], [1.1, .4, .26, 0, -.1], [1.32, .16, .14, 0, -.14]], gest(22, 12)), Z, 0, 1.98, .34, { rx: 74, ...M, g: 0 });
    for (const s of [1, -1]) { k.add('Head', ball(.66, .66, .3, 12), '#FFFDF6', s * 1.04, 1.86, .56, { ry: s * 60, rx: -8, ...G, g: 0 }).add('Head', ball(.36, .4, .2, 9), I, s * 1.17, 1.86, .66, { ry: s * 60, ...G, g: 0 }); if (!malo()) k.add('Head', tor(.34, .07, 18, 6), J, s * 1.08, 1.86, .58, { ry: s * 60, ...M }); if (!malo()) k.add('Head', tor(.62, .07, 14, 6, 2.2), D, s * 1.28, .8, -.3, { ry: s * 78, rz: s > 0 ? 116 : -64, ...M, g: 0 }); }
    // grzebień i żółte płetewki na plecach
    k.add('Head', loft([[-.1, .3, 1], [.42, .26, .84, 0, -.1], [.9, .19, .58, 0, -.36], [1.28, .11, .28, 0, -.68], [1.44, .03, .06, 0, -.88]], gest(14, 9), { e: 1.8 }), D, 0, 2.06, -.44, { rx: -12, ...M, g: 0 });
    for (let i = 0; i < gest(4, 3); i++) k.add(i < 2 ? 'UpperTorso' : 'LowerTorso', lathe([[.2, 0], [.13, .3], [0, .6]], 7), J, 0, [.5, .08, .16, -.2][i], [-.66, -.74, -.72, -.8][i], { rx: -112, s: [.5, 1, 1], ...M });
    // tułów w łuskach
    const q = gest(22, 12), lu = f => (Math.floor(f / q) + Math.floor((f % q) / 2)) % 2; dziel(k, 'UpperTorso', loft([[-.42, .86, .74], [-.14, .88, .76], [.14, .87, .75], [.42, .83, .71], [.7, .76, .64], [.96, .6, .5]], q, { e: 2.4 }), [Z, D], lu, 0, 0, 0, { ...M, g: 0 }); dziel(k, 'LowerTorso', loft([[-.3, .66, .56], [-.12, .82, .7], [.14, .87, .75], [.42, .86, .74]], q, { e: 2.4 }), [Z, D], lu, 0, 0, 0, { ...M, g: 0 });
    k.add('UpperTorso', ball(1.14, 1.5, .46, 11), J, 0, .16, .56, { ...M, g: 0 }).add('LowerTorso', ball(1.02, .74, .4, 9), J, 0, .12, .55, { ...M, g: 0 });
    // płetwy zamiast rękawów
    for (const [n, s] of [['Left', 1], ['Right', -1]]) { k.add(n + 'UpperArm', cap(.29, .24, 12), Z, 0, -.08, 0, M).add(n + 'LowerArm', cap(.26, .12, 11), Z, 0, -.06, 0, M).add(n + 'LowerArm', loft([[-.34, .42, .12, 0], [.1, .4, .12, s * .1], [.6, .28, .09, s * .34], [1.02, .13, .05, s * .62], [1.2, .02, .02, s * .78]], gest(12, 8), { e: 1.8 }), D, s * .18, -.04, -.06, { rz: -s * 68, ry: s * 18, ...M, g: 0 }).add(n + 'LowerLeg', cyl(.3, .36, .24, 14), Z, 0, -.02, 0, M); }
    // ogon: półksiężyc widoczny z przodu i z tyłu
    c.rest.Tail.set(0, -.1, -.5); k.add('Tail', waz([[0, .15, .3], [0, .02, -.3], [0, .2, -.86], [0, .66, -1.3]], [.54, .46, .28, .17], gest(9, 6), gest(12, 8)), Z, 0, 0, 0, { ...M, g: 0 }); c.rest.TailTip.set(0, .66, -1.3);
    for (const s of [1, -1]) { k.add('TailTip', loft([[-.2, .3, .16], [.25, .36, .15], [.8, .33, .13, s * .08], [1.35, .25, .1, s * .26], [1.8, .13, .06, s * .52], [2.05, .02, .02, s * .74]].map(([y, a, b, x = 0]) => [y, a, b, -x]), gest(14, 9), { e: 1.8 }), D, 0, -.04, 0, { rz: -s * 62, ...M, g: 0 }); if (!malo()) for (const x of [.5, .95, 1.4]) k.add('TailTip', ball(.12, .36, .34 - x * .06, 6), J, s * x * .84, .1 + x * .42, 0, { rz: -s * 40, ...M, g: 0 }); }
    // korona
    const h = { in: MX(0, 2.36, .42, 10, 0, 0) }; k.add('Head', lathe([[.36, 0], [.44, .02], [.52, .3], [.46, .32], [.36, .08]], 16), J, 0, 0, 0, { ...M, ...h }).add('Head', ball(.78, .42, .78, 9), '#E2344A', 0, .16, 0, { ...G, ...h, g: 0 }); for (let i = 0; i < 6; i++) k.add('Head', cyl(.02, .15, .42, 4), J, sin(i * 1.047) * .48, .46, cos(i * 1.047) * .48, { ry: i * 60 + 45, ...M, ...h }).add('Head', ball(.17, .17, .17, 6), i % 2 ? '#5CE0E6' : R, sin(i * 1.047) * .5, .7, cos(i * 1.047) * .5, { ...G, ...h, g: 0 });
    // rybki na orbicie i światło za plecami
    c.kosci = { Orbita: ['LowerTorso', 0, 1.3, 0], Dysk: ['LowerTorso', 0, -.1, 0] }; const n = 6; for (let i = 0; i < n; i++) { const m = MX(0, sin(i * 2.1) * .14, 0, 0, i * 360 / n).multiply(MX(0, 0, 2.7)); k.add('Orbita', malo() ? dwudz(.86, .5, .26) : ball(.86, .5, .26, 9), Z, 0, 0, 0, { ...M, in: m, g: 0 }).add('Orbita', malo() ? lathe([[.28, 0], [.05, .44]], 4) : loft([[0, .27, .08], [.3, .14, .06], [.44, .05, .04]], 8, { e: 1.6 }), D, -.74, 0, 0, { rz: -90, s: malo() ? [1, 1, .4] : 1, ...M, in: m, g: 0 }).add('Orbita', box(.1, .12, .3), I, .24, .06, 0, { in: m, g: 0 }); }
    k.add('Orbita', lathe([[2.66, 0], [2.7, .04], [2.74, 0], [2.7, -.04], [2.66, 0]].reverse(), gest(44, 24)), '#FFE9A8', 0, 0, 0, L); if (!POZA.ikona) for (const [r, w, q2] of [[1.72, .16, '#FFF6D8'], [1.96, .1, '#FFD66B'], [2.12, .06, '#FFB45C']]) k.add('Dysk', lathe([[r, 0], [r + w / 2, -.03], [r + w, 0], [r + w / 2, .03], [r, 0]], gest(44, 36)), q2, 0, 0, 0, L); if (!POZA.ikona) for (let i = 0; i < gest(12, 8); i++) { const a = i / gest(12, 8) * PI * 2; k.add('Dysk', osmio(1), i % 2 ? '#FFE9A8' : '#FFB45C', cos(a) * 2.42, 0, sin(a) * 2.42, { ry: -a / RAD, s: [i % 2 ? .2 : .3, .05, .08], ...L }); }
  } },
};

for (const d of Object.values(KOTY2)) { const f = d.ubierz; d.ubierz = (k, c, q) => { f(k, c, q); lekko(k); }; }

/* ------------------------------------------------------------------ pudła */
export const POZA = {};                                     // tylko do podglądu: kość → [obrót x, y, z, przesunięcie x, y, z]; ikona = 1: bez kręgu światła
const n = (fn, kosci = {}) => { const k = new Kit(); fn(k); lekko(k); for (const p of k.parts) if (POZA[p.bone]) { const [a, b, c, x, y, z] = POZA[p.bone]; p.m = MX(x, y, z, a, b, c).multiply(p.m); } return { k, kosci }; };
const lapka = (k, b, m, r, c, o = {}) => { k.add(b, ball(1.24 * r, 1 * r, .3 * r, 10), c, 0, -.24 * r, 0, { ...G, g: 0, ...o, in: m }); for (const [x, y] of [[-.74, .42], [-.28, .82], [.28, .82], [.74, .42]]) k.add(b, ball(.42 * r, .52 * r, .26 * r, 6), c, x * r, y * r, 0, { ...G, g: 0, ...o, in: m }); };

export const PUDLA2 = {
  // kula do kąpieli: dwie połówki w wir, w środku świecący rdzeń
  bomba: () => n(k => {
    const q = 3;
    for (const [b, s, C, lip] of [['Dol', -1, ['#46C8D8', '#46B4FF', '#8FE3FF'], '#2A8FA6'], ['Gora', 1, ['#FF6FAE', '#C06BFF', '#FF9F87'], '#FF4F93']]) {
      const nu = 48, nv = 9; dziel(k, b, pole((u, v) => { const e = v * PI / 2, f = -u * PI * 2 + s * v * 2.1; return [cos(f) * cos(e) * q, s * (sin(e) * q + .02), sin(f) * cos(e) * q]; }, nu, nv, { zamk: 1, odw: s < 0 ? 1 : 0 }), C, f => [0, 0, 1, 1, 0, 0, 2, 1][(f % nu) % 8], 0, 0, 0, { ...G, g: 0 });
      k.add(b, tor(2.96, .13, 44, 6), lip, 0, s * .13, 0, { rx: 90, ...G, g: 0 }).add(b, cyl(2.94, 2.94, .1, 40), '#8A4FD0', 0, s * .16, 0, { ...G, g: 0 }).add(b, cyl(2.4, 2.4, .1, 36), s > 0 ? '#FF7AC8' : '#5CE0E6', 0, s * .12, 0, { ...G, g: 0 }).add(b, cyl(1.75, 1.75, .1, 30), '#FFF3B0', 0, s * .08, 0, L);
      for (let i = 0; i < 26; i++) { const f = i * 2.39996 + (s > 0 ? .4 : 0), e = mix(.12, 1.35, (i * .75488) % 1), z = cos(f) * cos(e), x = sin(f) * cos(e); if (s > 0 && z > .55 && abs(x) < .55) continue; k.add(b, osmio([.09, .14, .11][i % 3]), ['#FFFFFF', '#FFE9A8', '#BFE8FF'][i % 3], x * 3.04, s * sin(e) * 3.04, z * 3.04, { rx: i * 40, ry: i * 70, ...L }); }
      for (const [f, e, r] of s > 0 ? [[2.2, .5, .5], [-2.4, .7, .42], [3.2, .35, .36]] : [[.6, .55, .46], [-.7, .4, .38], [2.6, .5, .46], [-2.4, .6, .36]]) k.add(b, gwiazda(4, r, r * .3, .1), '#FFF1B8', 0, 0, 3.03, { ...M, in: MX(0, 0, 0, -s * e / RAD, f / RAD), g: 0 });
    }
    // wytłoczona łapka
    const na = (x, y) => { const e = 32 + y / 3 / RAD; return MX(0, 0, 0, -e, x / 3 / RAD / cos(e * RAD)); }, w = W; k.add('Gora', ball(1.62, 1.24, .42, 11), w, 0, 0, 2.94, { in: na(0, -.38), ...G, g: 0 }); for (const [x, y] of [[-1.02, .5], [-.4, 1.04], [.4, 1.04], [1.02, .5]]) k.add('Gora', ball(.6, .74, .36, 7), w, 0, 0, 2.95, { in: na(x, y), rz: -x * 16, ...G, g: 0 });
    k.add('Rdzen', ball(2.3, 2.3, 2.3, 12), '#FFF6D8', 0, 0, 0, L); for (let i = 0; i < 5; i++) k.add('Rdzen', osmio(.26), '#FFD66B', cos(i * 1.257) * 1.32, sin(i * 2.2) * .4, sin(i * 1.257) * 1.32, { ry: i * 40, ...L });
    k.add('Podstawka', lathe([[0, 0], [1.9, 0], [2.15, .16], [2, .48], [1.4, .72], [1.36, .92], [1.8, 1.2], [1.98, 1.5], [1.86, 1.62], [1.6, 1.42], [0, 1.1]], 30), Y, 0, 0, 0, M).add('Podstawka', tor(1.42, .16, 26, 6), '#8A4FD0', 0, .82, 0, { rx: 90, ...G }); for (let i = 0; i < 8; i++) k.add('Podstawka', ball(.4, .4, .4, 6), i % 2 ? '#FF7AC8' : W, sin(i * .785) * 2.02, .32, cos(i * .785) * 2.02, { ...G, g: 0 });
  }, { Dol: ['', 0, 4.1, 0], Gora: ['', 0, 4.1, 0], Rdzen: ['', 0, 4.1, 0], Podstawka: ['', 0, 0, 0] }),

  // retro lodówka śpi w szlafmycy
  lodowka: () => n(k => {
    const C = '#5CC4A6', J = '#8FE3C8', S = '#E9EFF5', T = '#2A7A66', kol = [R, Y, '#46B4FF', '#FF7AC8'];
    const p = (x0, y0, x1, y1, r) => roundPoly([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], r), f = p(-2.6, 0, 2.6, 7.6, .95); f.holes.push(p(-2.12, .5, 2.12, 4.86, .3), p(-2.12, 5.36, 2.12, 7.1, .3));
    k.add('Korpus', slab(f, 4.1, .16, 4), C, 0, .45, 0, { ...G, g: .08 }).add('Korpus', rbox(4.7, 7.1, .3, .12, 1), C, 0, 4.25, -1.86, { ...G, g: 0 });
    // świecące wnętrze
    k.add('Korpus', box(4.3, 4.5, .06), '#FFF3B0', 0, 3.13, -1.66, L).add('Korpus', box(4.3, 1.9, .06), '#C9F0FF', 0, 6.68, -1.66, L); for (const s of [1, -1]) k.add('Korpus', box(.05, 4.3, 3.5), '#FFF6D8', s * 2.04, 3.13, .05, L).add('Korpus', box(.05, 1.7, 3.5), '#C9F0FF', s * 2.04, 6.68, .05, { ...L, mat: 'glow' }); for (const [y, c] of [[1.04, '#FFF6D8'], [5.22, '#FFE9A8'], [5.9, '#BFE8FF'], [7.46, '#BFE8FF']]) k.add('Korpus', box(4.24, .05, 3.5), c, 0, y, .05, L);
    for (const y of [2.42, 3.84]) k.add('Korpus', box(4.08, .13, 3), '#EAF7FF', 0, y, -.1, { ...G, g: 0 }).add('Korpus', box(4.09, .2, .14), S, 0, y, 1.42, M);
    // jedzenie: tort i kiełbasa na dole, ryba i ser w środku, mleko i słoik na górze
    k.add('Korpus', cyl(.86, .86, .72, 20), '#FF8FB4', -.95, 1.38, .3, { ...G, mat: 'fur', g: .05 }).add('Korpus', cyl(.9, .88, .26, 20), W, -.95, 1.74, .3, { ...G, g: 0 }); for (let i = 0; i < 5; i++) k.add('Korpus', ball(.26, .26, .26, 5), R, -.95 + sin(i * 1.257) * .58, 1.94, .3 + cos(i * 1.257) * .58, { ...G, g: 0 });
    for (const [x, y, z, r] of [[.75, 1.26, .7, 70], [1.4, 1.26, .1, 20], [.95, 1.58, .2, 55]]) k.add('Korpus', cap(.24, .8, 9), '#E4483F', x, y, z, { rz: 90, ry: r, ...G, g: 0 });
    { const m = { in: MX(-.95, 2.92, .3, 0, -18) }; k.add('Korpus', cyl(1, .8, .1, 20), W, 0, -.36, 0, { ...G, ...m, g: 0 }).add('Korpus', ball(1.5, .8, .56, 12), '#46B4FF', .05, .06, 0, { ...G, ...m }).add('Korpus', klin(.8, .56, .2, .1, .05), '#2F8FD0', -.66, .06, 0, { rz: -90, ...G, ...m }).add('Korpus', ball(.2, .22, .62, 7), I, .46, .16, 0, { ...G, ...m, g: 0 }).add('Korpus', klin(.5, .34, .14, .08, .03), '#2F8FD0', 0, .4, 0, { ...G, ...m }); }
    { const m = { in: MX(1.05, 2.5, .3, 0, 24) }; k.add('Korpus', poly([[-.8, 0], [.8, 0], [.8, .95]], .9, .1, .05), '#FFD23A', 0, 0, 0, { ...G, ...m }); for (const [x, y, r] of [[.42, .3, .28], [-.1, .2, .18], [.62, .62, .16]]) k.add('Korpus', ball(r, r, .1, 5), '#F2B91E', x, y, .44, { ...G, ...m, g: 0 }); }
    k.add('Korpus', rbox(.84, .8, .84, .06, 1), W, -1.2, 4.32, .3, { ...G, g: 0 }).add('Korpus', rbox(.87, .3, .87, .06, 1), '#2F8FD0', -1.2, 4.28, .3, { ...G, g: 0 }).add('Korpus', poly([[-.42, 0], [.42, 0], [.08, .36], [-.08, .36]], .82, .02, .02), W, -1.2, 4.72, .3, { ry: 90, ...G, g: 0 });
    k.add('Korpus', cyl(.46, .46, .8, 16), '#C22640', .1, 4.32, .2, { ...G, g: 0 }).add('Korpus', cyl(.5, .5, .22, 16), Y, .1, 4.82, .2, M).add('Korpus', cyl(.36, .44, .7, 14), '#8FC94A', 1.3, 4.26, .3, { ...G, g: 0 }).add('Korpus', ball(.74, .36, .74, 9), '#46C878', 1.3, 4.66, .3, G);
    for (const [x, y, z, c, r] of [[-1.3, 6.22, .5, '#8FE3FF', 14], [-.6, 6.2, .2, '#E8F6FF', -20], [-1, 6.82, .3, '#8FE3FF', 32]]) k.add('Korpus', rbox(.66, .64, .66, .14, 1), c, x, y, z, { ry: r, ...G }); k.add('Korpus', cap(.42, .5, 11), '#FF7AC8', 1, 6.62, .3, { rz: -16, ...G }).add('Korpus', cyl(.08, .08, .6, 7), '#DDA05E', 1.2, 6, .3, { rz: -16, ...G });
    // nóżki i listwa
    for (const x of [1, -1]) for (const z of [1, -1]) k.add('Korpus', cyl(.42, .3, .55, 12), S, x * 1.8, .27, z * 1.4, M); k.add('Korpus', rbox(4.4, .2, .2, .08, 1), S, 0, 5.56, 2.02, M);
    // drzwi: zawias przy prawej krawędzi patrzącego
    const w = 5.04, d = -2.52; k.add('Drzwi', slab(p(d - w / 2, -2.42, d + w / 2, 2.42, .7), .72, .24, 6), C, 0, 0, .4, { ...G, g: .08 }).add('Drzwi', slab(p(d - 2, -1.96, d + 2, 1.96, .3), .2, .06, 3), W, 0, 0, .02, { ...G, g: 0 });
    for (const y of [-1.5, -.14, 1.12]) k.add('Drzwi', box(3.7, .42, .1), J, d, y, -.58, { ...G, g: 0 }).add('Drzwi', box(3.7, .1, .56), J, d, y - .2, -.3, { ...G, g: 0 });
    for (const [x, y, c, c2, h] of [[-1.25, -1.6, R, W, .9], [-.5, -1.6, Y, R, .84], [.45, -1.6, '#46C878', W, 1], [1.2, -1.6, W, '#2F8FD0', .9], [-1.1, -.24, '#FF8A3D', W, .8], [.1, -.24, '#8A4FD0', Y, .74], [1.15, -.24, '#69D2F2', W, .8]]) k.add('Drzwi', cyl(.25, .27, h * .7, 11), c, d + x, y + h * .35, -.3, { ...G, g: 0 }).add('Drzwi', cyl(.11, .2, h * .22, 9), c, d + x, y + h * .8, -.3, { ...G, g: 0 }).add('Drzwi', cyl(.13, .13, .14, 9), c2, d + x, y + h * .96, -.3, { ...G, g: 0 }); for (let i = 0; i < 5; i++) k.add('Drzwi', ball(.44, .54, .44, 6), i % 2 ? '#FFE2B0' : W, d - 1.3 + i * .65, 1.2, -.3, { ...G, g: 0 });
    // magnesy i uchwyt
    lapka(k, 'Drzwi', MX(d - .5, .9, .78), .74, '#FF7AC8'); k.add('Drzwi', gwiazda(5, .56, .27, .2), '#FFD23A', d + 1.1, 1.25, .8, { rz: 12, ...G }); { const m = { in: MX(d + .7, -.5, .8, 0, 0, -12) }; k.add('Drzwi', ball(1.3, .74, .2, 11), '#FF8A3D', .1, 0, 0, { ...G, ...m, g: 0 }).add('Drzwi', klin(.64, .5, .16, .1, .04), '#FF8A3D', -.5, 0, 0, { rz: -90, ...G, ...m, g: 0 }).add('Drzwi', ball(.14, .14, .1, 6), I, .42, .1, .1, { ...m, g: 0 }); }
    k.add('Drzwi', waz([[d - 2.05, .2, .7], [d - 2.05, .3, 1.02], [d - 2.05, 1, 1.12], [d - 2.05, 1.7, 1.02], [d - 2.05, 1.8, .7]], .16, 11, 7), S, 0, 0, 0, M);
    // zamrażalnik: śpiąca twarz, uchwyt jak dziób
    k.add('Drzwiczki', slab(p(d - w / 2, -1.13, d + w / 2, 1.13, .7), .72, .24, 6), C, 0, 0, .4, { ...G, g: .08 }).add('Drzwiczki', slab(p(d - 2, -.78, d + 2, .78, .3), .2, .06, 3), W, 0, 0, .02, { ...G, g: 0 });
    for (const s of [1, -1]) { const m = { in: MX(d + s * 1.12, .16, .74) }; k.add('Drzwiczki', ball(1.24, .94, .4, 11), J, 0, 0, 0, { ...G, ...m, g: 0 }).add('Drzwiczki', waz([[-.56, .02, .14], [-.32, -.22, .21], [0, -.32, .24], [.32, -.22, .21], [.56, .02, .14]], .062, 10, 6), I, 0, 0, 0, { ...G, ...m, g: 0 }); for (const x of [-.34, 0, .34]) k.add('Drzwiczki', cyl(.04, .05, .24, 5), I, x * 1.1, -.42 + abs(x) * .22, .24, { rz: x * 80, ...G, ...m, g: 0 }); k.add('Drzwiczki', ball(.56, .34, .12, 7), '#FF7AC8', s * .52, -.62, .02, { ...G, ...m, g: 0 }); }
    k.add('Drzwiczki', loft([[-.44, .1, .1, 0, .34], [-.2, .34, .24, 0, .2], [.06, .42, .28, 0, .1], [.26, .3, .2]], 16), Y, d, -.2, .78, { ...M, g: 0 }).add('Drzwiczki', ball(.24, .2, .12, 7), I, d, -.86, .76, { ...G, g: 0 });
    // szlafmyca
    { const q = 21, m = 16, N = '#2F6FE0'; dziel(k, 'Czapka', waz([[0, 0, 0], [-.02, .62, 0], [.18, 1.22, .02], [.8, 1.6, .06], [1.6, 1.42, .12], [2.12, .8, .2], [2.3, .16, .3]], [1.42, 1.3, 1.02, .72, .46, .27, .14], q, m), [N, W], f => { const i = Math.floor(f / m); return i < q && Math.floor(i / 3) % 2 ? 1 : 0; }, 0, 0, 0, { ...G, g: 0 }); k.add('Czapka', tor(1.42, .3, 30, 9), W, 0, .1, 0, { rx: 90, g: .1 }).add('Czapka', ball(.86, .86, .86, 11), W, 2.34, -.1, .32, { g: .1 }); }
  }, { Korpus: ['', 0, 0, 0], Drzwi: ['', 2.52, 3.05, 2.06], Drzwiczki: ['', 2.52, 6.72, 2.06], Czapka: ['', -.7, 7.94, .1] }),

  // dekoracje sceny: okrągła wanna i kopiec piany
  wanienka: () => n(k => {
    k.add('Wanna', lathe([[0, .95], [4.4, .95], [5.5, 1.4], [6.3, 2.5], [6.6, 3.8], [6.75, 4.6], [7, 4.9]], 38), '#FF7AC8', 0, 0, 0, { ...G, g: .16 }).add('Wanna', lathe([[6.75, 5.06], [6.35, 4.6], [6.1, 3.4], [5, 2.6], [0, 2.4]], 38), W, 0, 0, 0, { ...G, g: 0 }).add('Wanna', tor(6.86, .34, 38, 7), Y, 0, 4.96, 0, { rx: 90, ...M });
    for (const a of [45, 135, 225, 315]) { const m = { in: MX(0, 0, 0, 0, a) }; k.add('Wanna', ball(1.7, 2.2, 1.5, 7), Y, 0, 1.35, 5, { rx: 24, ...M, ...m }).add('Wanna', ball(1.8, 1.1, 2, 7), Y, 0, .55, 5.7, { ...M, ...m }); for (const x of [-.55, 0, .55]) k.add('Wanna', ball(.62, .74, .8, 5), Y, x, .42, 6.55 - abs(x) * .3, { ...M, ...m }); }
    for (const a of [0, 90, 180, 270]) { const m = MX(0, 0, 0, 0, a).multiply(MX(0, 2.7, 6.42, 14)); for (let i = 0; i < 5; i++) { const t = (i / 4 - .5) * 2.4; k.add('Wanna', kulka4(.66, 1.6, .5), i % 2 ? '#FFD97A' : W, sin(t) * .72, cos(t) * .72, 0, { rz: -t / RAD, ...G, in: m, g: 0 }); } }
    k.add('Woda', cyl(6.3, 6.3, .14, 38), '#46B4FF', 0, 0, 0, { ...G, g: 0 }).add('Woda', lathe([[4.3, .08], [4.6, .08]].reverse(), 36), '#8FE3FF', 0, .03, 0, { ...G, g: 0 }).add('Woda', lathe([[2.2, .08], [2.4, .08]].reverse(), 28), '#8FE3FF', 0, .03, 0, { ...G, g: 0 });
  }, { Wanna: ['', 0, 0, 0], Woda: ['', 0, 4.3, 0] }),
  piana: () => n(k => { for (const [x, y, z, r, c] of [[0, 1.9, 0, 6.2, 0], [-2.9, 1.3, .5, 4.2, 0], [2.8, 1.2, .6, 4, 0], [.6, 1.1, 2.7, 3.8, 1], [-1.4, 1, 2.6, 3.2, 0], [-.6, 1.2, -2.7, 4, 0], [2, 1, -2.2, 3.2, 1], [-3.2, .9, -1.8, 3, 1], [4.4, .7, -.6, 2.2, 0], [-4.4, .7, 1.8, 2, 0], [1.6, 3.4, .9, 2.4, 0], [-1.3, 3.6, .3, 2.6, 1], [.3, 4.3, -.5, 1.8, 0], [2.9, .6, 2.6, 2, 0], [-2.9, 2.9, 1, 1.5, 0]]) k.add('Rzecz', ball(r, r * .9, r, r > 2.5 ? 9 : 7), c ? '#EAF7FF' : '#FFFFFF', x, y, z, { ...G, g: .14 }); }, { Rzecz: ['', 0, 0, 0] }),
};
