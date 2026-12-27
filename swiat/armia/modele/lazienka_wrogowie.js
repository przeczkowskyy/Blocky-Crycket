// Drugi świat: ŁAZIENKA. Wrogowie, bossowie, potwory i pociski. Każda rzecz to { k: bryły, kosci: ruchome części z osią obrotu }. Przód = +Z.
import { THREE, mix, sin, cos, PI, abs, Kit, box, rbox, ball, cyl, tor, lathe, slab, poly, belka, G, M, L } from './bryly.js';
const W = '#FFFDF6', I = '#2B1A24', R = '#F2384C', Y = '#FFC636';
const n = (fn, kosci = {}) => { const k = new Kit(); fn(k); return { k, kosci }; };
// cały model mniejszy albo większy (od podłogi)
const skala = (k, q) => { const m = new THREE.Matrix4().makeScale(q, q, q); for (const p of k.parts) p.m = m.clone().multiply(p.m); };

/* ------------------------------------------------------------------ narzędzia tego świata */
// miejsce i obrót (stopnie) dla całej grupy brył: { in: MX(...) }
const MX = (x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => new THREE.Matrix4().makeTranslation(x, y, z).multiply(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(rx * PI / 180, ry * PI / 180, rz * PI / 180, 'YXZ')));
// bryła z owalnych przekrojów wzdłuż Y: [wysokość, promień x, promień z, środek x, środek z]; e > 2 = zaokrąglony prostokąt; o.d / o.g = 0 zostawia otwarty dół / górę
const loft = (S, q = 20, o = {}) => {
  const P = [], F = [], e = 2 / (o.e || 2), m = S.length, pkt = ([y, rx, rz, x = 0, z = 0]) => { for (let i = 0; i < q; i++) { const a = i / q * PI * 2, c = cos(a), s = sin(a); P.push(x + Math.sign(c) * abs(c) ** e * rx, y, z + Math.sign(s) * abs(s) ** e * rz); } };
  S.forEach(pkt); for (let j = 0; j < m - 1; j++) for (let i = 0; i < q; i++) { const a = j * q + i, b = j * q + (i + 1) % q; F.push(a, a + q, b + q, a, b + q, b); }
  for (const [t, gora] of [[S[0], 0], [S[m - 1], 1]]) if ((gora ? o.g : o.d) !== 0 && t[1] > .02) { const v = P.length / 3; pkt(t); P.push(t[3] || 0, t[0], t[4] || 0); for (let i = 0; i < q; i++) gora ? F.push(v + q, v + (i + 1) % q, v + i) : F.push(v + q, v + i, v + (i + 1) % q); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(F); g.computeVertexNormals(); return g;
};
// gładka rurka przez punkty (kable, węże, spirale)
const rurka = (P, r, q = 16, m = 7) => { const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P.map(p => new THREE.Vector3(...p))), q, r, m, false); g.deleteAttribute('uv'); return g; };
// wstęga papieru: ścieżka [z, y], szerokość, grubość
const wstega = (P, w, gr = .12, q = 16) => {
  const C = new THREE.CatmullRomCurve3(P.map(([z, y]) => new THREE.Vector3(0, y, z))).getPoints(q), V = [], N = [], F = [];
  const nor = C.map((p, i) => { const a = C[Math.max(0, i - 1)], b = C[Math.min(q, i + 1)], dy = b.y - a.y, dz = b.z - a.z, l = Math.hypot(dy, dz) || 1; return [0, dz / l, -dy / l]; }), pt = (i, x, s) => [x, C[i].y + nor[i][1] * s, C[i].z + nor[i][2] * s];
  const pas = (a, b, nn) => { const v = V.length / 3; C.forEach((_, i) => { V.push(...a(i), ...b(i)); N.push(...nn(i), ...nn(i)); }); for (let i = 0; i < q; i++) { const a = v + i * 2; F.push(a, a + 1, a + 3, a, a + 3, a + 2); } }, h = gr / 2, x = w / 2;
  pas(i => pt(i, x, h), i => pt(i, -x, h), i => nor[i]); pas(i => pt(i, -x, -h), i => pt(i, x, -h), i => nor[i].map(v => -v)); pas(i => pt(i, x, -h), i => pt(i, x, h), () => [1, 0, 0]); pas(i => pt(i, -x, h), i => pt(i, -x, -h), () => [-1, 0, 0]);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(V, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setIndex(F); return g;
};
// ramię wiru: spiralna smuga piany leżąca na wodzie (promień zewnętrzny i wewnętrzny, kąt, szerokość, wysokość)
const ramie = (R1, R0, kat, w, h, q = 16) => {
  const V = [], F = []; for (let i = 0; i <= q; i++) { const t = i / q, a = t * kat, r = mix(R1, R0, t ** .85), z = Math.max(0, sin(PI * t)) ** .6, b = w * z * mix(1, .5, t) + .01, H = h * Math.min(1, z * 1.7); for (const [d, y] of [[b, 0], [b * .7, H * .8], [0, H], [-b * .7, H * .8], [-b, 0]]) V.push(cos(a) * (r + d), y, sin(a) * (r + d)); }
  for (let i = 0; i < q; i++) for (let j = 0; j < 4; j++) { const a = i * 5 + j, b = a + 1, c = a + 5, d = c + 1; F.push(a, b, d, a, d, c); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(V, 3)); g.setIndex(F); g.computeVertexNormals(); return g;
};
// skarpetka w paski: noga z krążków, pięta i palce; s = strona, w którą patrzy stopa
const skarpeta = (k, b, x, y, z, s, C, pal, q = 1) => {
  const m = { in: MX(x, y, z, 0, 0, 0).multiply(new THREE.Matrix4().makeScale(q, q, q)) };
  for (let i = 0; i < 5; i++) k.add(b, cyl(.98 - i * .02, 1, .72, 13), C[i % 2], 0, 2 - i * .72, 0, { s: [1, 1, .72], ...m, g: .05 });
  k.add(b, cyl(1.14, 1.14, .6, 13), pal, 0, 2.55, 0, { s: [1, 1, .74], ...m, g: 0 }).add(b, ball(2, 2, 1.44, 7), C[0], -s * .02, -1.42, 0, { ...m, g: 0 }).add(b, ball(1.15, 1.3, 1.3, 6), pal, -s * .62, -1.85, 0, { ...m, g: 0 }).add(b, lathe([[.8, 0], [.84, 1.5]], 15), C[0], 0, -1.62, 0, { rz: -s * 90, s: [1, 1, .84], ...m, g: 0 }).add(b, lathe([[.7, 1.4], [.93, 1.5], [.9, 2.1], [.55, 2.55], [0, 2.7]], 15), pal, 0, -1.62, 0, { rz: -s * 90, s: [1, 1, .84], ...m, g: 0 });
};
// zwężający się róg po krzywej: punkty, promienie w punktach; B = kierunek prostopadły do płaszczyzny krzywej
const rog = (P, r, q = 6, m = 7, B = [0, 0, 1]) => {
  const C = new THREE.CatmullRomCurve3(P.map(p => new THREE.Vector3(...p))), V = [], F = [], b = new THREE.Vector3(...B), w = new THREE.Vector3(), v = new THREE.Vector3();
  for (let i = 0; i <= q; i++) { const u = i / q, c = C.getPoint(u), t = C.getTangent(u), f = u * (r.length - 1), j = Math.min(r.length - 2, Math.floor(f)), R = mix(r[j], r[j + 1], f - j); w.crossVectors(b, t).normalize(); v.crossVectors(t, w).normalize(); for (let a = 0; a < m; a++) { const x = a / m * PI * 2; V.push(c.x + (w.x * cos(x) + v.x * sin(x)) * R, c.y + (w.y * cos(x) + v.y * sin(x)) * R, c.z + (w.z * cos(x) + v.z * sin(x)) * R); } }
  for (let i = 0; i < q; i++) for (let a = 0; a < m; a++) { const x = i * m + a, y = i * m + (a + 1) % m; F.push(x, y, y + m, x, y + m, x + m); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(V, 3)); g.setIndex(F); g.computeVertexNormals(); return g;
};
// ząb: gładki stożek o zaokrąglonym czubku, czubek w górę; kam = mały klejnot
const zab = (w, h, q = 7) => lathe([[w * .5, 0], [w * .43, h * .42], [w * .2, h * .84], [0, h]], q);
const kam = (r, h = r, q = 6) => lathe([[0, -h], [r * .86, -h * .5], [r * .86, h * .5], [0, h]], q);
// zawijas pasty do zębów: trzy skręcone pasy, czubek w górę
const krem = (k, b, m, C) => { for (let i = 0; i < 3; i++) { const P = [], r = [.5, .7, .72, .62, .46, .26, .04]; for (let j = 0; j < 7; j++) { const t = j / 6, a = i * 2.0944 + t * 4.4, q = [.42, .56, .52, .4, .26, .12, .02][j]; P.push([cos(a) * q + (j > 4 ? (j - 4) * .1 : 0), -1.35 + t * 2.95, sin(a) * q]); } k.add(b, rog(P, r, 11, 7, [0, 1, 0]), C[i], 0, 0, 0, { ...G, in: m, g: 0 }).add(b, ball(.98, .9, .98, 6), C[i], ...P[0], { ...G, in: m, g: 0 }); } };
// oczy na krzywiźnie: każde ma własne miejsce i obrót na boki (ry) oraz w górę (rx); z błyskiem, żeby patrzyły żywo
const slepia = (k, b, { x, y, z, ry = 0, rx = 0, r = 1, brew = I, c = '#FFFFFF', zl = 20, by = .5, zr = '#1E1720', teczowka, nz = 10, no = 14, oczodol }) => {
  for (const s of [1, -1]) {
    const m = { in: MX(s * x, y, z, rx, s * ry), g: 0 };
    if (oczodol) k.add(b, ball(1.2 * r, 1.32 * r, .42 * r, 11), oczodol, 0, 0, -.06 * r, { ...G, ...m });
    k.add(b, ball(.92 * r, 1.04 * r, .5 * r, no), c, 0, 0, 0, { ...G, ...m }); if (teczowka) k.add(b, ball(.6 * r, .7 * r, .22 * r, 12), teczowka, -s * .1 * r, -.06 * r, .17 * r, { ...G, ...m });
    k.add(b, ball(.4 * r, .52 * r, .24 * r, nz), zr, -s * .11 * r, -.07 * r, .19 * r, { ...G, ...m }).add(b, ball(.15 * r, .18 * r, .1 * r, 7), '#FFFFFF', -s * .11 * r + .08 * r, .08 * r, .3 * r, { ...L, ...m });
    k.add(b, rbox(1.2 * r, .34 * r, .5 * r, .15 * r, 1), brew, -s * .03 * r, by * r, .14 * r, { rz: s * zl, ...G, ...m });
  }
};

export const WROGOWIE2 = {
  /* ---------------------------------------------------------------- wieże */
  // gumowa kaczka w pianie na kostce mydła: strzela wodą z dzioba
  kaczka: () => n(k => {
    const Z = '#FFD23A', D = '#FFC21A', P = '#FF8A3D';
    k.add('Podstawa', rbox(7, 2, 5.5, .85, 2), '#FF7AC8', 0, -.3, 0, { ry: 7, ...G });
    for (let i = 0; i < 9; i++) { const a = i * .698 + .2, r = [2, 1.5, 1.8][i % 3]; k.add('Podstawa', ball(r * 1.1, r, r * 1.1, 8), i % 3 === 1 ? '#EAF7FF' : '#FFFFFF', sin(a) * 2.75, .85 + (i % 2) * .15, cos(a) * 2.35, { ...G, g: .1 }); }
    k.add('Butla', ball(7, 5, 7.8, 18), Z, 0, -.1, -.5, G).add('Butla', ball(5.4, 4.4, 4.2, 12), Z, 0, .55, 1.5, { ...G, g: 0 }).add('Butla', lathe([[1.9, -1.6], [1.75, -.5], [1.25, .7], [.6, 1.7], [0, 2.05]], 14), Z, 0, 1.2, -3.35, { rx: -38, ...G });
    for (const s of [1, -1]) k.add('Butla', lathe([[0, -1.9], [1.1, -1.55], [1.6, -.5], [1.35, .8], [.7, 1.9], [0, 2.5]], 14), D, s * 3.42, .35, -.6, { rx: -62, rz: s * 6, s: [.42, 1, 1], ...G, g: .05 });
    k.add('Glowka', ball(5, 4.8, 4.9, 18), Z, 0, .35, .05, G);
    k.add('Glowka', ball(3, .95, 2.7, 13), P, 0, -.12, 2.15, G).add('Glowka', ball(2.4, .8, 2, 12), '#FF7A2A', 0, -.92, 1.85, { rx: 12, ...G }).add('Glowka', ball(2, .5, 1.6, 8), '#8E1F2E', 0, -.52, 2.05, { ...G, g: 0 });
    slepia(k, 'Glowka', { x: 1.06, y: 1.12, z: 1.98, ry: 24, rx: -10, r: 1.9, brew: '#5B3320', zl: 24 });
    const h = { in: MX(.35, 2.5, -.35, -10, 0, -13) }; k.add('Glowka', cyl(1.5, 1.42, .62, 20), '#2F8FD0', 0, .1, 0, { ...G, ...h }).add('Glowka', loft([[.4, 1.5, 1.5], [.75, 2, 2], [1.1, 1.95, 1.95], [1.35, 1.2, 1.2]], 18), W, 0, 0, 0, { ...G, ...h }).add('Glowka', ball(.85, .8, .85, 8), R, 0, 1.55, 0, { ...G, ...h });
  }, { Podstawa: ['', 0, 1.3, 0], Butla: ['', 0, 5, 0], Glowka: ['', 0, 9, 0] }),

  // maszyna do baniek na butelce płynu: koło z obręczami i bańka w wylocie
  banki: () => n(k => {
    const T = '#46C8D8', V = '#8A4FD0', P = '#FF7AC8', S = '#D7E3EE';
    k.add('Podstawa', lathe([[0, 0], [2.8, 0], [3.2, .45], [3.25, 1.8], [2.72, 2.8], [1.7, 3.5], [1.12, 4.3]], 30), V, 0, 0, 0, { ...G, g: .2 }).add('Podstawa', cyl(.95, 1.28, .95, 18), Y, 0, 4.6, 0, M).add('Podstawa', ball(2, 1.5, 2, 8), S, 0, 5.3, 0, M);
    k.add('Podstawa', lathe([[3.18, .8], [3.38, .92], [3.32, 2.2], [2.9, 2.5]], 30), W, 0, 0, 0, { ...G, g: 0 }); for (const [x, y, r] of [[-.75, 1.62, 1.25], [.6, 1.85, .9], [1.35, 1.3, .62], [-1.75, 1.2, .55]]) k.add('Podstawa', ball(r, r, .34, 6), '#46B4FF', x, y, Math.sqrt(11.2 - x * x), { ry: x * 17, ...G, g: 0 }); k.add('Podstawa', ball(.36, .42, .1, 5), '#FFFFFF', -.98, 1.9, 3.38, { ry: -16, ...L });
    k.add('Glowka', lathe([[0, -3.1], [1.1, -3], [1.6, -2.3], [1.65, .3], [1.45, 1.1], [1.9, 1.9], [2.35, 2.5], [2.35, 2.8], [2, 2.8]], 26), T, 0, 0, 0, { rx: 90, ...G, g: .05 }).add('Glowka', cyl(2.12, 2.12, .2, 22), '#3E2A92', 0, 0, 2.66, { rx: 90, ...G, g: 0 }).add('Glowka', cyl(1.76, 1.76, .5, 24), Y, 0, 0, -1.5, { rx: 90, ...M });
    k.add('Glowka', ball(.95, .95, .7, 7), Y, 0, 0, 2.95, M); for (let i = 0; i < 5; i++) { const a = i * 1.2566 + .3; k.add('Glowka', tor(.6, .17, 15, 6), i % 2 ? '#FFD23A' : P, cos(a) * 1.28, sin(a) * 1.28, 2.95, G); }
    k.add('Glowka', ball(2, 2, 2, 14), '#D9FBFF', 0, .1, 3.95, { mat: 'szklo', g: 0 }).add('Glowka', ball(.42, .56, .2, 7), '#FFFFFF', -.4, .62, 4.68, { ...L, rz: -30 }).add('Glowka', ball(.2, .24, .12, 6), '#FFFFFF', .42, -.36, 4.78, L);
    k.add('Glowka', ball(2.5, 2.2, 2.5, 11), P, 0, 1.95, -1.75, G).add('Glowka', cyl(.6, .75, .6, 13), Y, 0, 3.05, -1.75, M).add('Glowka', rbox(.95, 2, 1.2, .35, 1), P, 0, -1.8, -2.5, { rx: 16, ...G });
    slepia(k, 'Glowka', { x: 1.02, y: 1.95, z: .7, ry: 16, rx: -20, r: 1.95, brew: '#33307A', zl: 24, nz: 7 });
  }, { Podstawa: ['', 0, 0, 0], Glowka: ['', 0, 6.7, 0] }),

  // podajnik papieru: dwie rolki wyskakują górą, długi język z papieru
  rolka: () => n(k => {
    const C = '#3AA0DC', J = '#69D2F2';
    k.add('Korpus', rbox(8, 5.6, 5, 1.7, 2), C, 0, 3.8, 0, G).add('Korpus', rbox(8.4, 1.1, 5.5, .5, 2), W, 0, 1.3, 0, G); for (const q of [1, -1]) for (const z of [1, -1]) k.add('Korpus', ball(1.2, 1, 1.2, 7), Y, q * 3, .45, z * 1.7, M);
    for (const x of [1.95, -1.95]) { k.add('Korpus', cyl(1.85, 2, .9, 30), J, x, 6.75, 0, G).add('Korpus', tor(1.7, .22, 30, 7), Y, x, 7.18, 0, { rx: 90, ...M }).add('Korpus', cyl(1.55, 1.55, .1, 24), I, x, 7.24, 0, { g: 0 }); for (const y of [.75, -.55]) k.add('Tosty', cyl(1.485, 1.485, .16, 30, true), '#A9DCF2', x, y, 0, { mat: 'fur', g: 0 });
      k.add('Tosty', cyl(1.46, 1.46, 3.5, 30), '#FFFFFF', x, .2, 0, { mat: 'matt', g: .1 }).add('Tosty', cyl(.68, .68, 3.56, 14), '#C98A4B', x, .2, 0, { g: 0 }).add('Tosty', cyl(.46, .46, 3.6, 12), '#5A2A18', x, .2, 0, { g: 0 }); }
    slepia(k, 'Korpus', { x: 1.32, y: 4.95, z: 2.42, r: 2.3, brew: I, zl: 24, no: 18, nz: 13 });
    k.add('Korpus', rbox(4.6, 1.15, .4, .2, 1), I, 0, 2.8, 2.42, { g: 0 }); for (let i = -2; i < 3; i++) k.add('Korpus', zab(.72, .75, 6), W, i * .82, 3.36, 2.66, { rx: 180, ...G });
    k.add('Korpus', wstega([[2.2, 2.5], [2.8, 2.62], [3.35, 2.3], [3.55, 1.3], [3.8, .42], [4.5, .12], [5.5, .12], [6.3, .34], [6.6, .85], [6.25, 1.25]], 2.5, .14, 18), '#FFFFFF', 0, 0, 0, { mat: 'matt', g: 0 }); for (const [y, z] of [[1.5, 3.62], [.21, 5]]) k.add('Korpus', box(2.3, y > 1 ? .1 : .03, y > 1 ? .03 : .1), '#A9DCF2', 0, y, z, { g: 0 });
    k.add('Korpus', rbox(.24, 2.4, 1, .1, 1), I, 4, 3.9, 0, { g: 0 }).add('Dzwignia', rbox(1.5, .55, .55, .2, 1), Y, .3, 0, 0, M).add('Dzwignia', ball(1.3, 1.3, 1.3, 10), R, 1.3, 0, 0, G);
    k.add('Korpus', cyl(1.5, 1.7, .4, 30), Y, -4.05, 4, 0, { rz: 90, ...M }).add('Korpus', ball(.8, 1.5, 1.5, 9), W, -4.25, 4, 0, G);
  }, { Korpus: ['', 0, 0, 0], Tosty: ['', 0, 5.6, 0], Dzwignia: ['', 4.3, 4, 0] }),

  // armatka z tubki pasty: zawinięty ogon sterczy nad brwiami, koła z zakrętek, szczoteczka jako zderzak
  pasta: () => n(k => {
    const T = '#46C8D8', P = '#F4F7FB', PA = [W, R, T];
    k.add('Podstawa', rbox(4.4, 1.3, 6.2, .6, 2), T, 0, 1.4, .1, G).add('Podstawa', cyl(1.75, 2.1, 1.1, 24), W, 0, 2.4, 0, G).add('Podstawa', tor(1.8, .2, 24, 6), Y, 0, 2.75, 0, { rx: 90, ...M });
    for (const s of [1, -1]) for (const z of [1, -1]) k.add('Podstawa', cyl(1.4, 1.4, 1, 24), P, s * 2.65, 1.4, z * 1.95 + .1, { rz: 90, ...G }).add('Podstawa', tor(1.19, .21, 24, 6), '#D7E3EE', s * 2.98, 1.4, z * 1.95 + .1, { ry: 90, ...G }).add('Podstawa', ball(.6, 1.3, 1.3, 9), Y, s * 3.12, 1.4, z * 1.95 + .1, M);
    k.add('Podstawa', rbox(7.6, .55, .95, .26, 2), '#FFD23A', 0, .95, 3.75, G).add('Podstawa', rbox(3, .5, 1.3, .22, 1), '#FFD23A', 2.4, 1, 3.75, G); for (const [x, c] of [[1.35, W], [2.05, '#4FB4FF'], [2.75, W], [3.45, '#4FB4FF']]) k.add('Podstawa', rbox(.66, 1.1, 1.1, .16, 1), c, x, 1.65, 3.75, G);
    for (const s of [1, -1]) belka(k, 'Podstawa', [s * 1.2, 1.3, 2.8], [s * 1.2, 1, 3.7], .24, .24, Y, M, 8);
    const S = [[-3.95, 3.1, .3, 0, -3.1], [-3.35, 3.1, .44, 0, -2.35], [-2.55, 2.85, .9, 0, -1.45], [-1.65, 2.6, 1.34, 0, -.74], [-.85, 2.42, 1.68, 0, -.3], [-.3, 2.32, 1.85, 0, -.12], [.15, 2.24, 1.94, 0, -.04], [.95, 2.16, 2.05], [1.95, 2.1, 2.1], [2.45, 1.8, 1.8], [2.7, 1.3, 1.3]], pas = (a, b, c) => k.add('Lufa', loft(S.slice(a, b + 1), 30, { d: a ? 0 : 1, g: b < 10 ? 0 : 1 }), c, 0, 0, 0, { rx: 90, ...G, g: 0 });
    pas(0, 1, W); pas(1, 2, R); pas(2, 3, W); pas(3, 4, T); pas(4, 5, W); pas(5, 9, R); pas(9, 10, W);
    k.add('Lufa', cyl(.8, .8, 6.4, 20), W, 0, 3.45, -4.1, { rz: 90, ...G }).add('Lufa', cyl(.46, .46, 6.6, 14), R, 0, 3.45, -4.1, { rz: 90, ...G });
    k.add('Lufa', cyl(1.2, 1.2, 1, 24), W, 0, 0, 3.1, { rx: 90, ...G, g: 0 }); for (const q of [2.95, 3.42]) k.add('Lufa', tor(1.24, .17, 24, 6), T, 0, 0, q, G);
    k.add('Lufa', cyl(1, 1, .1, 20), W, 0, 0, 3.62, { rx: 90, ...G, g: 0 }); krem(k, 'Lufa', MX(0, 0, 4.4, 90).multiply(new THREE.Matrix4().makeScale(1.05, .72, 1.05)), PA); k.add('Lufa', lathe([[0, -.8], [.3, -.72], [.47, -.5], [.5, -.15], [.36, .4], [.32, .9]], 16), R, .32, -1.5, 4.1, { ...G, g: 0 });
    for (const s of [1, -1]) k.add('Lufa', ball(.8, 1.4, 1.4, 11), Y, s * 2.32, 0, 0, M);
    slepia(k, 'Lufa', { x: 1.18, y: 1.98, z: 1.35, ry: 16, rx: -24, r: 2.35, brew: I, zl: 24, no: 18, nz: 13 });
  }, { Podstawa: ['', 0, 0, 0], Lufa: ['', 0, 4, 0] }),

  // suszarka retro z irokezem: w dyszy kręci się rozgrzana spirala, stoi w sprężynie, kabel jako ogon
  suszarka: () => n(k => {
    const P = '#FF6FAE', T = '#46C8D8', C = '#E9EFF5';
    k.add('Podstawa', lathe([[0, 0], [3.2, 0], [3.5, .35], [3.3, .85], [2.4, 1.15], [0, 1.2]], 36), W, 0, 0, 0, G).add('Podstawa', tor(3.42, .2, 36, 6), Y, 0, .55, 0, { rx: 90, ...M });
    { const S = []; for (let i = 0; i <= 26; i++) { const t = i / 26, a = t * 17; S.push([cos(a) * mix(2.1, 1.45, t), mix(1.2, 3.3, t), sin(a) * mix(2.1, 1.45, t)]); } k.add('Podstawa', rurka(S, .24, 40, 6), C, 0, 0, 0, M); }
    k.add('Podstawa', rurka([[0, .7, -2.8], [.3, .45, -4.3], [1.8, .4, -5.6], [3.6, .45, -5.2], [4.5, 1.2, -4.4], [4.9, 2.6, -4.2]], .26, 16, 6), I, 0, 0, 0, { ...G, g: 0 });
    { const m = { in: MX(4.95, 3.2, -4.2, 0, 20, -8) }; k.add('Podstawa', rbox(1.3, 1.3, 1, .34, 1), I, 0, 0, 0, { ...G, ...m, g: 0 }); for (const s of [1, -1]) k.add('Podstawa', cyl(.13, .13, .9, 6), Y, s * .32, 1, 0, { ...M, ...m }); }
    k.add('Glowka', lathe([[0, -4.4], [1.1, -4.25], [2.25, -3.6], [2.9, -2.5], [3, -1.3], [2.7, -.1], [2.15, .9], [1.95, 1.7]], 30), P, 0, 0, 0, { rx: 90, ...G, g: .1 });
    k.add('Glowka', lathe([[1.8, 1.05], [2.32, 1.1], [2.32, 1.55], [2.08, 1.95], [2.05, 2.45], [2.32, 2.75], [2.3, 3.05], [1.95, 3.05], [1.72, 2.5], [1.68, .4]], 30), C, 0, 0, 0, { rx: 90, ...M }).add('Glowka', cyl(1.7, 1.7, .1, 22), '#3A1712', 0, 0, .42, { rx: 90, ...G, g: 0 });
    for (const s of [1, -1]) k.add('Glowka', cyl(1.55, 1.9, .6, 20), C, s * 2.85, 0, -1.4, { rz: -s * 90, ...M }).add('Glowka', ball(.7, 2.1, 2.1, 10), T, s * 3.1, 0, -1.4, G);
    for (let i = 0; i < 4; i++) k.add('Glowka', lathe([[.62, -.4], [.6, .3], [.36, 1.2], [.12, 1.75], [0, 1.9]], 10), T, 0, 2.75 + sin(i * 1.05) * .25, -.35 - i * .95, { rx: -20 - i * 15, s: [.8, [1, 1.15, 1.05, .9][i], 1], ...G });
    slepia(k, 'Glowka', { x: 1.18, y: 2.3, z: .85, ry: 18, rx: -20, r: 2.05, brew: '#8E1F2E', zl: 22 });
    belka(k, 'Glowka', [0, -2.2, -1], [0, -5.6, 0], 1, 1, T, { kapsula: 1, ...G }, 14); k.add('Glowka', rbox(.7, 1, .5, .2, 1), '#FFD23A', 0, -3.3, .3, { rx: 16, ...G });
    for (const s of [0, 1]) { const S = []; for (let i = 0; i <= 9; i++) { const a = s * PI + i * .62, r = .22 + i * .135; S.push([cos(a) * r, sin(a) * r, 0]); } k.add('Smigla', rurka(S, .16, 16, 5), '#FF8A1E', 0, 0, 0, L); }
    k.add('Smigla', ball(.9, .9, .7, 9), '#FFE36B', 0, 0, .1, L);
  }, { Podstawa: ['', 0, 0, 0], Glowka: ['', 0, 7.4, 0], Smigla: ['Glowka', 0, 0, .95] }),

  // bateria prysznicowa: kurki jak uszy, kran jak nos, wielka złota słuchawka
  prysznic: () => n(k => {
    const B = '#F6F9FC', A = '#69D2F2';
    k.add('Korpus', loft([[0, 4.2, 4.2], [.3, 4.6, 4.6], [1.2, 4.7, 4.7], [1.5, 4.4, 4.4], [1.18, 4, 4]], 26, { e: 3.4, g: 0 }), B, 0, 0, 0, G).add('Korpus', loft([[1, 4.1, 4.1], [1.25, 4.1, 4.1]], 20, { e: 3.4 }), '#8FE3FF', 0, 0, 0, L); for (const [x, z, r] of [[-3.1, 2.7, 1.5], [3.1, 2.7, 1.2], [-3.2, -2.6, 1.3]]) k.add('Korpus', ball(r, r, r, 8), '#FFFFFF', x, 1.35, z, { ...G, g: .1 });
    k.add('Korpus', lathe([[2, 1.2], [2.05, 2], [2.8, 3], [3.15, 4.4], [2.95, 5.8], [2.1, 6.9], [1.1, 7.35], [0, 7.4]], 28), B, 0, 0, 0, { ...G, g: .16 }).add('Korpus', tor(2.05, .3, 24, 7), Y, 0, 1.75, 0, { rx: 90, ...M });
    for (const s of [1, -1]) { k.add('Korpus', cyl(.55, .75, 1.2, 12), Y, s * 3.35, 5.2, 0, { rz: -s * 90, ...M }); for (const a of [45, -45]) k.add('Korpus', lathe([[0, -1.4], [.36, -1.22], [.44, -.8], [.34, 0], [.44, .8], [.36, 1.22], [0, 1.4]], 7), Y, s * 4, 5.2, 0, { rx: a, ...M }); k.add('Korpus', ball(.7, 1.15, 1.15, 9), s > 0 ? '#2F8FD0' : R, s * 4.35, 5.2, 0, G); }
    slepia(k, 'Korpus', { x: 1.3, y: 5.15, z: 2.72, ry: 22, rx: -6, r: 2.25, brew: '#1F6FA8', zl: 24, nz: 7, oczodol: '#46B4FF' });
    k.add('Korpus', rurka([[0, 3.5, 2.6], [0, 3.75, 3.4], [0, 3.6, 4.05], [0, 2.95, 4.25]], .5, 8, 8), Y, 0, 0, 0, M).add('Korpus', tor(.5, .14, 14, 6), Y, 0, 2.9, 4.25, { rx: 78, ...M }).add('Korpus', lathe([[0, -.55], [.42, -.4], [.46, -.05], [.2, .5], [0, .8]], 10), A, 0, 2, 4.27, { ...G, g: 0 });
    k.add('Korpus', rurka([[-1.15, 2.35, 2.05], [-.6, 2.72, 2.4], [0, 2.82, 2.5], [.6, 2.72, 2.4], [1.15, 2.35, 2.05]], .17, 8, 5), I, 0, 0, 0, { g: 0 });
    k.add('Korpus', rurka([[0, 6.8, -.5], [0, 8.8, -1.8], [0, 10.9, -2.2], [0, 12.35, -1.1], [0, 12.1, .3]], .55, 14, 9), Y, 0, 0, 0, M).add('Korpus', tor(1.05, .28, 18, 6), Y, 0, 7.3, 0, { rx: 90, ...M });
    const H = { in: MX(0, 0, 0, -42) }; k.add('Pokrywka', loft([[-1.95, 3.35, 3.35], [-1.65, 3.55, 3.55], [-1.2, 3.35, 3.35], [-.7, 2.3, 2.3], [-.25, 1.2, 1.2], [0, .9, .9]], 28), Y, 0, 0, 0, { ...M, ...H }).add('Pokrywka', ball(2.4, 2.4, 2.4, 11), Y, 0, .55, -.45, M).add('Pokrywka', cyl(3.08, 3.08, .3, 28), '#EAF7FF', 0, -1.95, 0, { ...G, ...H, g: 0 });
    for (let i = 0; i < 9; i++) { const q = i ? 2.05 : 0, a = i * .7854; k.add('Pokrywka', cyl(.4, .4, .3, 7), '#2F8FD0', cos(a) * q, -2.07, sin(a) * q, { ...G, ...H, g: 0 }); }
  }, { Korpus: ['', 0, 0, 0], Pokrywka: ['', 0, 11.5, .8] }),

  /* ---------------------------------------------------------------- BOSS: pralki bliźniaczki */
  pralka: () => n(k => {
    const V = '#8A4FD0', D = '#33307A', B = '#F6F9FC', C = '#D7E3EE';
    k.add('Korpus', rbox(12, 10.8, 10, 1.7, 2), V, 0, 6.3, 0, G).add('Korpus', rbox(12.4, 1.6, 10.5, .7, 2), D, 0, 1.5, 0, G).add('Korpus', rbox(12.2, 3.4, 2.6, .9, 1), B, 0, 12.6, -3.7, { rx: -8, ...G }); for (const q of [1, -1]) for (const z of [1, -1]) k.add('Korpus', cyl(.9, .75, .9, 10), Y, q * 4.6, .45, z * 3.6, M);
    // drzwiczki: paszcza z wodą
    k.add('Korpus', tor(3.2, .7, 33, 8), B, 0, 4.75, 5.05, { ...G, g: .05 }).add('Korpus', tor(2.62, .28, 25, 5), Y, 0, 4.75, 5.35, M).add('Korpus', cyl(2.9, 2.9, .3, 28), '#1E2A3A', 0, 4.75, 5, { rx: 90, ...G, g: 0 });
    { const P = [[-2.5, .15]]; for (let i = 1; i < 8; i++) P.push([-2.5 + i * .625, i % 2 ? .5 : -.1]); for (let i = 0; i <= 10; i++) P.push([cos(-i * PI / 10) * 2.5, sin(-i * PI / 10) * 2.5]); const s = new THREE.Shape(); P.forEach((p, i) => i ? s.lineTo(...p) : s.moveTo(...p)); k.add('Korpus', slab(s, .3, 0), '#46B4FF', 0, 4.75, 5.2, { ...G, g: .2 }); }
    
    for (let i = 0; i < 6; i++) { const a = (i - 2.5) * .37; k.add('Korpus', zab(1.05, 1.45, 6), W, sin(a) * 2.62, 4.75 + cos(a) * 2.62, 5.5, { rz: 180 - a * 57.3, ...G }); } for (let i = 0; i < 5; i++) { const a = (i - 2) * .4; k.add('Korpus', zab(.95, 1.2, 6), W, sin(a) * 2.62, 4.75 - cos(a) * 2.62, 5.5, { rz: a * 57.3, ...G }); }
    slepia(k, 'Korpus', { x: 2.05, y: 9.85, z: 4.95, ry: 4, rx: -6, r: 2.85, brew: '#FFC636', zl: 22, nz: 9 });
    // panel
    k.add('Korpus', cyl(1, 1.1, .5, 15), Y, -3.9, 13.1, -2.35, { rx: 82, ...M }).add('Korpus', rbox(.3, 1, .3, .1, 1), D, -3.9, 13.15, -2.05, { rz: 30, ...G }); for (const [x, c] of [[-1, '#46E07A'], [.6, '#FFD23A'], [2.2, '#FF3B30']]) k.add('Korpus', cyl(.42, .56, .4, 11), c, x, 13.1, -2.35, { rx: 82, ...L });
    // szpary na skarpetki, korona, piana
    for (const x of [1.9, -1.9]) k.add('Korpus', rbox(3.2, .3, 2.6, .14, 1), I, x, 11.66, .6, { g: 0 });
    { const m = { in: MX(4.35, 11.45, 2.7, 9, 0, -14) }; k.add('Korpus', cyl(1.55, 1.4, 1, 14), Y, 0, .5, 0, { ...M, ...m }).add('Korpus', cyl(1.35, 1.35, .1, 11), '#C22640', 0, 1, 0, { ...G, ...m, g: 0 }); for (let i = 0; i < 6; i++) { const a = i * 1.047; k.add('Korpus', cyl(.05, .48, 1.3, 4), Y, sin(a) * 1.42, 1.55, cos(a) * 1.42, { ry: a * 57.3 + 45, ...M, ...m }).add('Korpus', kam(.25), i % 2 ? R : '#5CE0E6', sin(a) * 1.45, 2.25, cos(a) * 1.45, { ...G, ...m }); } }
    for (const [x, y, z, r] of [[0, 1.1, 5.6, 2.2], [1.7, .8, 5.7, 1.7], [-1.8, .85, 5.7, 1.9], [3.2, .6, 5.4, 1.4], [-3.4, .65, 5.4, 1.5], [-.2, .72, 6.5, 1.5]]) k.add('Korpus', ball(r * 1.1, r, r * 1.1, 7), '#FFFFFF', x, y, z, { ...G, g: .12 });
    skarpeta(k, 'Tosty', 1.9, 1.1, .6, 1, [R, W], '#FFC636'); skarpeta(k, 'Tosty', -1.9, 1.1, .6, -1, ['#4FB35A', W], '#FF4F93');
    k.add('Dzwignia', cyl(1.5, 1.7, .8, 18), Y, 0, 0, 0, { rz: -90, ...M }).add('Dzwignia', rbox(.8, 2.4, .6, .22, 1), W, .5, 0, 0, { rx: 30, ...G });
  }, { Korpus: ['', 0, 0, 0], Tosty: ['', 0, 8, 0], Dzwignia: ['', 6.1, 5.7, 0] }),

  /* ---------------------------------------------------------------- KRÓL SEDES */
  tron: () => n(k => {
    const B = '#F6F9FC', C = '#2F8FD0', A = '#7CE0FF', T = '#FFF3DC', Z = '#FFC636', GU = '#E2344A', GD = '#A31D38', o = { ...G, g: .1 };
    // muszla: stopa, misa, woda
    k.add('Korpus', loft([[1, 6.5, 7.1, 0, .6], [1.6, 6, 6.7, 0, .6], [2.8, 5.4, 6.2, 0, .8], [3.8, 6, 6.7, 0, 1.4], [5, 7.9, 7.9, 0, 2.6], [6.2, 9, 8.7, 0, 3.3], [7.2, 9.3, 8.9, 0, 3.4], [7.8, 9, 8.6, 0, 3.4], [7.9, 8.2, 7.8, 0, 3.4], [7.2, 7.5, 7.1, 0, 3.4], [6, 7.2, 6.8, 0, 3.4]], 36, { g: 0 }), B, 0, 0, 0, o).add('Korpus', loft([[6.3, 7.6, 7.2, 0, 3.4], [6.5, 7.6, 7.2, 0, 3.4]], 28), '#4FB4FF', 0, 0, 0, L);
    k.add('Korpus', loft([[0, 6.9, 7.5, 0, .6], [.35, 7.2, 7.8, 0, .6], [.9, 7.2, 7.8, 0, .6], [1.25, 6.8, 7.4, 0, .6]], 34), Z, 0, 0, 0, M);
    for (const s of [1, -1]) { k.add('Korpus', ball(3.6, 2.6, 4.4, 14), Z, s * 5.2, 1.28, 5.6, { ry: s * 24, ...M }); for (const a of [-1, 0, 1]) k.add('Korpus', ball(1.3, 1.5, 1.5, 9), Z, s * 5.2 + s * 1 + a * 1.1, .75, 7.6 - abs(a) * .2 - s * a * .5, M); }
    // dolne zęby i woda kapiąca z paszczy
    for (let i = 0; i < 9; i++) { const a = (i - 4) * .3; k.add('Korpus', zab(1.75, 2.2, 7), T, sin(a) * 8.45, 7.6, 3.4 + cos(a) * 8.05, { ry: a * 57.3, rx: 6, ...G }); }
    k.add('Korpus', ball(5.4, 1.3, 1.9, 14), '#69D2F2', .1, 7.55, 11.6, { ...G, g: 0 }); for (const [x, l, r] of [[-1.7, 1.6, .85], [.2, 2.7, 1.05], [1.85, 1.15, .78]]) k.add('Korpus', lathe([[0, -1], [.62, -.8], [.86, -.25], [.66, .55], [.48, 1.5], [.5, 2.4]], 14), '#69D2F2', x, 7.7 - l * 1.5, 11.95 - x * x * .06 - l * .1, { rx: 5, s: [r * 1.15, l * .62, r * .95], ...G, g: 0 });
    // górna szczęka: złota deska i klapa
    const J = { in: MX(0, 8.1, -1.4, -14) }; k.add('Korpus', tor(8, 1.15, 48, 12), Z, 0, .55, 4.8, { rx: 90, s: [1, .95, .8], ...M, ...J }).add('Korpus', cyl(7.8, 7.8, .5, 30), I, 0, .75, 4.8, { s: [1, 1, .95], ...J, g: 0 });
    k.add('Korpus', loft([[1.1, 8.4, 8], [1.5, 8.9, 8.5], [2.2, 8.9, 8.5], [2.9, 8, 7.6], [3.3, 6, 5.7], [3.45, 3, 2.9]], 34), C, 0, 0, 4.7, { ...G, ...J, g: .1 }); for (let i = 0; i < 8; i++) { const a = (i - 3.5) * .33; k.add('Korpus', zab(1.8, 2.3, 7), T, sin(a) * 7.95, .2, 4.8 + cos(a) * 7.5, { ry: a * 57.3, rx: 180, ...G, ...J }); }
    // spłuczka
    k.add('Korpus', loft([[5.4, 6.2, 4, 0, -2.8], [8, 6.8, 4, 0, -2.6], [11.4, 7.4, 4, 0, -2.4]], 24, { e: 4 }), B, 0, 0, 0, o).add('Korpus', poly([[-7.6, 0], [7.6, 0], [8.8, 15.8], [-8.8, 15.8]], 8.6, 2.2, 1), B, 0, 10.8, -2.4, o);
    k.add('Korpus', ball(5, 5, .8, 18), Z, 0, 18.6, 1.95, M).add('Korpus', ball(2.4, 2.6, .7, 12), A, 0, 18.1, 2.25, G).add('Korpus', cyl(.05, 1.02, 2, 12), A, 0, 19.7, 2.25, { s: [1, 1, .34], ...G });
    k.add('Korpus', cyl(.8, .8, .9, 14), Z, -6, 23.4, 2.2, { rx: 90, ...M }).add('Korpus', rbox(3.4, .9, .7, .34, 2), Z, -7.1, 23.1, 2.8, { rz: 14, ...M });
    // łańcuszek z kulą
    belka(k, 'Korpus', [8, 24.2, -2.4], [10.6, 24.2, -2.4], .42, .42, Z, M, 10); for (let i = 0; i < 9; i++) k.add('Korpus', ball(.8, .95, .8, 7), Z, 10.6 + sin(i * .5) * .16, 23.6 - i * 1.02, -2.4, M); k.add('Korpus', ball(2.9, 2.9, 2.9, 14), GU, 10.7, 13.4, -2.4, G).add('Korpus', cyl(.7, .9, .7, 12), Z, 10.7, 14.8, -2.4, M);
    // rolka papieru na uchwycie
    belka(k, 'Korpus', [-7.8, 18.4, -2.4], [-11.9, 18.4, -2.4], .36, .36, Z, M, 10); k.add('Korpus', ball(1.2, 1.2, 1.2, 10), Z, -12, 18.4, -2.4, M).add('Korpus', cyl(1.75, 1.75, 2.8, 26), '#FFFFFF', -10.1, 18.4, -2.4, { rz: 90, mat: 'matt', g: 0 }).add('Korpus', cyl(.72, .72, 2.9, 14), '#C98A4B', -10.1, 18.4, -2.4, { rz: 90, g: 0 }).add('Korpus', wstega([[-1.2, 1.35], [.4, 1.78], [1.62, .7], [1.75, -1.5], [1.7, -4], [2.2, -5.2]], 2.7, .12, 12), '#FFFFFF', -10.1, 18.4, -2.4, { mat: 'matt', g: 0 });
    // oczodoły
    for (const s of [1, -1]) k.add('Korpus', ball(6, 5.8, 4.6, 18), C, s * 4.3, 13.2, 7.9, G).add('Korpus', tor(2.62, .45, 28, 8), Z, s * 4.3, 13.6, 9.75, M);
    for (const s of [1, -1]) { const q = s > 0 ? 'L' : 'P'; k.add('Oko' + q, ball(4.7, 4.7, 2.1, 18), '#FFFFFF', 0, 0, 0, { ...G, g: 0 }).add('Oko' + q, ball(2.7, 2.8, .7, 14), '#FF7A2A', -s * .3, -.35, .8, { ...G, g: 0 }).add('Oko' + q, ball(1.35, 1.5, .5, 12), '#1E1720', -s * .3, -.35, 1.05, { ...G, g: 0 }).add('Oko' + q, ball(.62, .7, .22, 8), '#FFFFFF', -s * .3 + .4, .15, 1.24, L);
      const p = { in: MX(0, 0, 0, 0, 0, s * 10) }; k.add('Powieka' + q, lathe([[2.96, -.35], [2.95, .4], [2.74, 1.2], [2.29, 1.95], [1.62, 2.54], [.84, 2.88], [0, 2.99]], 26), C, 0, 0, 0, { s: [1, 1, .66], ...G, ...p }).add('Powieka' + q, tor(2.94, .36, 26, 7), '#1F6FA8', 0, -.35, 0, { rx: 90, s: [1, .66, 1], ...G, ...p }); }
    // wieko spłuczki i korona
    k.add('Pokrywa', rbox(19, 2.2, 10.4, 1, 3), B, 0, 0, -.8, o).add('Pokrywa', rbox(19.5, .7, 10.9, .34, 2), Z, 0, -.95, -.8, M);
    k.add('Pokrywa', lathe([[4.3, .9], [4.9, 1], [4.7, 1.6], [4.6, 3], [4.95, 3.4], [4.7, 3.7], [4.3, 3.4]], 34), Z, 0, 0, 0, M).add('Pokrywa', loft([[2.6, 4.4, 4.4], [3.6, 4.2, 4.2], [4.5, 3.4, 3.4], [5, 2, 2]], 24), '#C22640', 0, 0, 0, G).add('Pokrywa', cyl(1.4, 1.75, 3.4, 18), '#C4D0DE', 0, 6.1, -.05, { rx: -14, ...M });
    for (let i = 0; i < 8; i++) { const a = i / 8 * PI * 2; k.add('Pokrywa', cyl(.14, 1.35, 3.4, 4), Z, sin(a) * 4.45, 5.1, cos(a) * 4.45, { ry: a * 57.3 + 45, ...M }).add('Pokrywa', ball(1.15, 1.15, 1.15, 10), i % 2 ? '#5CE0E6' : '#FF4D6D', sin(a) * 4.5, 7, cos(a) * 4.5, G).add('Pokrywa', ball(1.1, 1.1, .7, 9), i % 2 ? '#FF4D6D' : '#5CE0E6', sin(a) * 4.62, 2.3, cos(a) * 4.62, { ry: a * 57.3, ...G }); }
    // głowa na wężu: przepychacz z zębami
    const H = { in: MX(0, -.5, 2.9, -13) }; k.add('Glowa', loft([[.4, 5.2, 5.2], [1.2, 4.9, 4.9], [2.4, 4.5, 4.5], [3.6, 3.6, 3.6], [4.4, 2.4, 2.4], [4.8, 1.2, 1.2]], 30, { d: 0 }), GU, 0, 0, 0, { ...G, ...H }).add('Glowa', tor(5.2, .82, 40, 12), GD, 0, .3, 0, { rx: 90, ...G, ...H }).add('Glowa', cyl(5, 5, .3, 28), I, 0, .35, 0, { ...H, g: 0 });
    belka(k, 'Glowa', [0, 1.6, .2], [0, 3.6, -1.45], 1.5, 1.35, '#C98A4B', G, 18); { const w = [[0, 3, -.98], [0, 3.9, -1.72]]; belka(k, 'Glowa', ...w, 1.75, 1.75, Z, M, 20); }
    for (let i = 0; i < 9; i++) { const a = (i - 4) * .33; k.add('Glowa', zab(1.5, 1.95, 7), T, sin(a) * 5.08, -.1, cos(a) * 5.08, { ry: a * 57.3, rx: 180, ...G, ...H }); }
    slepia(k, 'Glowa', { x: 2, y: 2.6, z: 6.5, ry: 22, rx: -22, r: 2.9, brew: '#8E1F2E', zl: 20 });
    const S = { in: MX(0, 0, .5, -13) }; k.add('Szczeka', loft([[-1.7, 2.6, 2.6], [-1.4, 3.8, 3.8], [-.7, 4.6, 4.6], [0, 4.8, 4.8]], 28), GD, 0, 0, 0, { ...G, ...S }).add('Szczeka', cyl(4.3, 4.3, .2, 24), '#8E1F2E', 0, .05, 0, { ...G, ...S, g: 0 }).add('Szczeka', ball(4.2, 1.2, 5, 12), '#FF7A8C', 0, .1, 1, { ...S, g: 0 }); for (let i = 0; i < 8; i++) { const a = (i - 3.5) * .34; k.add('Szczeka', zab(1.3, 1.5, 7), T, sin(a) * 4.3, 0, cos(a) * 4.3, { ry: a * 57.3, ...G, ...S }); }
    // jedno ogniwo węża; w spoczynku schowane w stopie, bo gra i tak układa z niego cały wąż
    k.add('Ogniwo', tor(1.1, .4, 16, 7), '#E9EFF5', 0, 0, 0, M).add('Ogniwo', lathe([[0, -1.18], [.96, -1.15], [1.13, -.35], [1.13, .35], [.96, 1.15], [0, 1.18]], 13), '#8FA2B5', 0, 0, 0, { rx: 90, ...M });
  }, { Korpus: ['', 0, 0, 0], Pokrywa: ['Korpus', 0, 27.4, -1.6], OkoL: ['Korpus', 4.3, 13.6, 9.9], OkoP: ['Korpus', -4.3, 13.6, 9.9], PowiekaL: ['Korpus', 4.3, 14.7, 9.8], PowiekaP: ['Korpus', -4.3, 14.7, 9.8], Glowa: ['', 0, 25, 19], Szczeka: ['Glowa', 0, -.6, 2.4], Ogniwo: ['', 0, 3.6, 1.4] }),
  /* ---------------------------------------------------------------- potwory */
  // zła kaczuszka w czepku kąpielowym
  kaczuszka: () => n(k => {
    const Z = '#FFD23A', P = '#FF8A3D';
    k.add('Cialo', ball(2.7, 2.2, 3, 14), Z, 0, 1.3, -.15, G).add('Cialo', lathe([[.7, -.5], [.6, .1], [.25, .8], [0, 1]], 10), Z, 0, 1.75, -1.35, { rx: -40, ...G }).add('Cialo', ball(2.35, 2.2, 2.25, 14), Z, 0, 2.5, .4, G);
    for (const s of [1, -1]) k.add('Cialo', lathe([[0, -.8], [.5, -.6], [.6, 0], [.3, .8], [0, 1.1]], 10), '#FFC21A', s * 1.4, 1.65, -.1, { rx: -30, rz: -s * 50, s: [.5, 1, 1], ...G }).add('Cialo', ball(.95, .4, 1.3, 8), P, s * .66, .2, .55, { ry: s * 16, ...G });
    k.add('Cialo', ball(1.35, .46, 1.15, 11), P, 0, 2.2, 1.5, G).add('Cialo', ball(1.05, .36, .85, 9), '#FF7A2A', 0, 1.88, 1.4, { rx: 14, ...G });
    slepia(k, 'Cialo', { x: .53, y: 2.68, z: 1.32, ry: 22, rx: -6, r: .95, brew: '#5B3320', zl: 26 });
    const h = { in: MX(0, 3, .25, -16) }; k.add('Cialo', loft([[0, 1.16, 1.16], [.2, 1.36, 1.36], [.6, 1.42, 1.42], [1, 1.12, 1.12], [1.25, .6, .6], [1.32, .2, .2]], 18), '#FF7AC8', 0, 0, 0, { ...G, ...h }); for (let i = 0; i < 12; i++) { const a = i * .5236; k.add('Cialo', ball(.62, .4, .62, 6), W, sin(a) * 1.16, .04, cos(a) * 1.16, { ...G, ...h, g: 0 }); }
    for (const [a, y, r] of [[.3, .6, 1.4], [-.5, .75, 1.32], [1.1, .7, 1.36], [-1.4, .55, 1.42], [2.2, .6, 1.4], [3.5, .7, 1.36]]) k.add('Cialo', ball(.42, .42, .16, 6), W, sin(a) * r, y, cos(a) * r, { ry: a * 57.3, ...G, ...h, g: 0 });
    skala(k, .86);
  }, { Cialo: ['', 0, 0, 0] }),

  // krab z mydelniczką na grzbiecie
  krab: () => n(k => {
    const C = '#FF5A4E', D = '#E4483F', T = '#46C8D8';
    k.add('Cialo', ball(4.9, 2.4, 3.8, 15), C, 0, 1.55, .1, G);
    k.add('Cialo', loft([[1.7, 2, 1.4, 0, -.35], [2.2, 2.7, 1.95, 0, -.35], [2.7, 2.95, 2.15, 0, -.35], [2.8, 2.7, 1.95, 0, -.35], [2.4, 2.3, 1.6, 0, -.35]], 30, { e: 2.7 }), T, 0, 0, 0, G).add('Cialo', rbox(3.7, 1.2, 2.5, .5, 2), '#FF7AC8', 0, 2.95, -.35, { ry: 5, ...G });
    for (const [x, y, z, r] of [[-.9, 3.7, -.5, 1], [-.1, 3.85, -.75, .75], [-1.5, 3.45, .1, .6], [1.2, 3.6, -.9, .55]]) k.add('Cialo', ball(r, r, r, 8), '#FFFFFF', x, y, z, { ...G, g: .1 });
    for (const s of [1, -1]) {
      belka(k, 'Cialo', [s * .75, 1.9, 1.5], [s * .85, 2.75, 1.85], .26, .22, C, G, 8);
      for (const [z, q] of [[1, 24], [0, 0], [-1, -24]]) { const m = { in: MX(s * 1.9, 1.3, z * .85, 0, -s * q) }; k.add('Cialo', rog([[0, 0, 0], [s * .8, .42, 0], [s * 1.38, .1, 0], [s * 1.5, -.62, 0], [s * 1.42, -1.27, 0]], [.26, .3, .3, .2, .05], 7, 7), D, 0, 0, 0, { ...G, ...m, g: .05 }); }
      k.add('Cialo', rog([[s * 1.7, 1.4, 1.1], [s * 2.4, 1.5, 1.6], [s * 2.6, 2.3, 1.85]], [.4, .38, .36], 4, 7, [0, 0, 1]), D, 0, 0, 0, G);
      const m = { in: MX(s * 2.6, 2.55, 1.85, 0, 0, -s * 6) }; k.add('Cialo', ball(1.3, 1.1, 1.05, 10), C, 0, .1, 0, { ...G, ...m, g: 0 });
      k.add('Cialo', rog([[s * .2, .1, 0], [s * .72, .62, 0], [s * .66, 1.35, 0], [s * .1, 1.92, 0]], [.46, .46, .34, .03], 6, 7), C, 0, 0, 0, { ...G, ...m, g: 0 }).add('Cialo', rog([[-s * .15, .1, 0], [-s * .62, .5, 0], [-s * .62, .98, 0], [-s * .28, 1.4, 0]], [.4, .36, .26, .03], 5, 7), C, 0, 0, 0, { ...G, ...m, g: 0 });
    }
    slepia(k, 'Cialo', { x: .88, y: 3.05, z: 1.95, ry: 8, r: 1.45, brew: '#8E1F2E', zl: 24, nz: 8 });
    k.add('Cialo', rbox(1.7, .5, .3, .15, 1), I, 0, 1.5, 1.95, { rx: 6, g: 0 }); for (const x of [-.5, 0, .5]) k.add('Cialo', zab(.4, .42, 6), W, x, 1.74, 2.1, { rx: 180, ...G });
    skala(k, .87);
  }, { Cialo: ['', 0, 0, 0] }),

  /* ---------------------------------------------------------------- pociski (środek w zerze) */
  // rolka toczy się w grze wokół osi X, więc leży na boku i jest symetryczna; niebieskie kreski pokazują obrót
  p_rolka: () => n(k => {
    const B = '#A9DCF2', x = { rz: 90, g: 0 };
    k.add('Rzecz', cyl(1.6, 1.6, 3.5, 36), '#FFFFFF', 0, 0, 0, { rz: 90, mat: 'matt', g: .08 }).add('Rzecz', cyl(.74, .74, 3.56, 15), '#C98A4B', 0, 0, 0, x).add('Rzecz', cyl(.52, .52, 3.6, 12), '#5A2A18', 0, 0, 0, x);
    for (const q of [1.2, -1.2]) k.add('Rzecz', cyl(1.625, 1.625, .2, 36, true), B, q, 0, 0, x);
    for (let i = 0; i < 4; i++) { const m = { in: MX(0, 0, 0, i * 90 + 30) }; for (const q of [-.66, 0, .66]) k.add('Rzecz', box(.4, .1, .13), B, q, 1.585, 0, { ...m, g: 0 }); }
  }, { Rzecz: ['', 0, 0, 0] }),
  p_pasta: () => n(k => krem(k, 'Rzecz', MX(), [W, R, '#46C8D8']), { Rzecz: ['', 0, 0, 0] }),
  p_skarpeta: () => n(k => skarpeta(k, 'Rzecz', -.45, .3, 0, 1, [R, W], '#FFC636', .72), { Rzecz: ['', 0, 0, 0] }),
  p_banka: () => n(k => k.add('Rzecz', ball(2, 2, 2, 16), '#D9FBFF', 0, 0, 0, { mat: 'szklo', g: 0 }).add('Rzecz', ball(.4, .6, .16, 7), '#FFFFFF', -.42, .48, .74, { rz: -32, rx: -26, ry: -26, ...L }).add('Rzecz', ball(.2, .26, .1, 6), '#FFFFFF', .44, -.38, .8, L), { Rzecz: ['', 0, 0, 0] }),
  p_kaczka: () => n(k => { const Z = '#FFD23A'; k.add('Rzecz', ball(2.3, 1.7, 2.7, 11), Z, 0, -.45, -.15, G).add('Rzecz', ball(1.6, 1.5, 1.5, 11), Z, 0, .75, .45, G).add('Rzecz', ball(1, .36, .9, 8), '#FF8A3D', 0, .58, 1.25, G).add('Rzecz', lathe([[.6, -.4], [.4, .3], [0, .8]], 9), Z, 0, -.05, -1.25, { rx: -42, ...G }); for (const s of [1, -1]) k.add('Rzecz', ball(.34, .42, .16, 6), I, s * .36, .98, 1.08, { ry: s * 22, ...G, g: 0 }).add('Rzecz', box(.5, .14, .16), '#5B3320', s * .36, 1.3, 1.05, { rz: s * 24, ...G }).add('Rzecz', ball(.5, .9, 1.5, 7), '#FFC21A', s * 1.08, -.4, -.25, { rx: 18, ...G }); }, { Rzecz: ['', 0, 0, 0] }),

  // wir wody do spłukiwania
  wir: () => n(k => {
    k.add('Rzecz', lathe([[12, 0], [11.85, .2], [11.3, .3], [7, .28], [3.4, .2], [0, .16]], 64), '#4FB4FF', 0, 0, 0, L).add('Rzecz', lathe([[3.3, .2], [3, .3], [1.2, .26], [0, .24]], 30), '#2F8FD0', 0, 0, 0, { ...G, g: 0 });
    for (let i = 0; i < 3; i++) k.add('Rzecz', ramie(11.1, 1.5, 3.9, 1.6, .4, 24), '#FFFFFF', 0, .33, 0, { ry: i * 120, ...L }).add('Rzecz', ramie(11.3, 2.6, 3.4, .62, .28, 18), '#BFE8FF', 0, .32, 0, { ry: i * 120 + 60, ...L });
  }, { Rzecz: ['', 0, 0, 0] }),
};
