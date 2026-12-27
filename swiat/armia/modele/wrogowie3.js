// Trzeci i czwarty świat (OGRÓD, GABINET): bossowie, sprzęty, potwory, pociski i czapki małych bossów. Zapis jak w lazienka_wrogowie.js, przód = +Z.
import { THREE, clamp, mix, sin, cos, PI, abs, Kit, box, rbox, ball, cyl, cap, tor, lathe as lathe0, slab, tri, poly, star, roundPoly, belka, G, M, L } from './bryly.js';
const { min, max, hypot, sqrt, sign } = Math, RAD = PI / 180;
const W = '#FFFDF6', I = '#2B1A24', R = '#F2384C', Y = '#FFC636';
const n = (fn, kosci = {}) => { const k = new Kit(); fn(k); return { k, kosci }; };
// miejsce i obrót (stopnie) dla całej grupy brył: { in: MX(...) }
const MX = (x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => new THREE.Matrix4().makeTranslation(x, y, z).multiply(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(rx * RAD, ry * RAD, rz * RAD, 'YXZ')));
// bryła obrotowa bez pustych trójkątów na biegunach
const lathe = (P, n) => { const g = lathe0(P, n), p = g.attributes.position, I = g.index.array, F = [], v = i => [p.getX(i), p.getY(i), p.getZ(i)], t = (a, b) => abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2]) < 1e-5; for (let i = 0; i < I.length; i += 3) { const a = v(I[i]), b = v(I[i + 1]), c = v(I[i + 2]); if (!t(a, b) && !t(b, c) && !t(a, c)) F.push(I[i], I[i + 1], I[i + 2]); } g.setIndex(F); return g; };
const siatka = (P, F, N) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(F); N ? g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)) : g.computeVertexNormals(); return g; };

/* ------------------------------------------------------------------ bryły po krzywej i z przekrojów */
// bryła z owalnych przekrojów wzdłuż Y: [wysokość, promień x, promień z, środek x, środek z]; e > 2 = zaokrąglony prostokąt; o.d / o.g = 0 zostawia otwarty dół / górę
const loft = (S, q = 20, o = {}) => {
  const P = [], F = [], e = 2 / (o.e || 2), m = S.length, pkt = ([y, rx, rz, x = 0, z = 0]) => { for (let i = 0; i < q; i++) { const a = i / q * PI * 2, c = cos(a), s = sin(a); P.push(x + sign(c) * abs(c) ** e * rx, y, z + sign(s) * abs(s) ** e * rz); } };
  S.forEach(pkt); for (let j = 0; j < m - 1; j++) for (let i = 0; i < q; i++) { const a = j * q + i, b = j * q + (i + 1) % q; F.push(a, a + q, b + q, a, b + q, b); }
  for (const [t, gora] of [[S[0], 0], [S[m - 1], 1]]) if ((gora ? o.g : o.d) !== 0 && t[1] > .02) { const v = P.length / 3; pkt(t); P.push(t[3] || 0, t[0], t[4] || 0); for (let i = 0; i < q; i++) gora ? F.push(v + q, v + (i + 1) % q, v + i) : F.push(v + q, v + i, v + (i + 1) % q); }
  return siatka(P, F);
};
// gładki wąż po krzywej o zmiennej grubości, z zaokrąglonymi końcami. r[i] = promień przy punkcie P[i] albo [grubość, szerokość]; o.B = stały kierunek szerokości; o.k = [początek, koniec] zaokrąglić
const waz = (P, r, q = 14, m = 8, o = {}) => {
  // krzywa z three.js przez same dwa punkty ma odwrócony początek, więc dokładam punkt w środku
  if (P.length === 2) { const s = (a, b) => Array.isArray(a) ? a.map((v, i) => (v + b[i]) / 2) : (a + b) / 2, [u, v] = Array.isArray(r) ? [r[0], r[1] ?? r[0]] : [r, r]; P = [P[0], s(P[0], P[1]), P[1]]; r = [u, s(u, v), v]; }
  const C = new THREE.CatmullRomCurve3(P.map(p => new THREE.Vector3(...p)), false, 'catmullrom', o.t ?? .5), V = [], N = [], F = [], w = new THREE.Vector3(), v = new THREE.Vector3(), t = new THREE.Vector3(), pt = new THREE.Vector3(), B = new THREE.Vector3(...(o.B || [0, 0, 1])), kon = o.k || [1, 1], kr = o.kr || 3; if (!Array.isArray(r)) r = P.map(() => r);
  const pr = u => { const f = u * (P.length - 1), j = min(P.length - 2, Math.floor(f)), a = r[min(j, r.length - 1)], b = r[min(j + 1, r.length - 1)], x = i => mix(Array.isArray(a) ? a[i] : a, Array.isArray(b) ? b[i] : b, f - j); return [x(0), x(1)]; };
  let ile = 0; const pierscien = (c, t, [a, b], ts = 0) => { for (let i = 0; i < m; i++) { const x = i / m * PI * 2, cx = cos(x), sx = sin(x); V.push(c.x + (w.x * cx * a + v.x * sx * b), c.y + (w.y * cx * a + v.y * sx * b), c.z + (w.z * cx * a + v.z * sx * b)); pt.copy(w).multiplyScalar(cx * b).addScaledVector(v, sx * a).normalize().multiplyScalar(sqrt(1 - ts * ts)).addScaledVector(t, ts); N.push(pt.x, pt.y, pt.z); } ile++; };
  const rama = t => { if (o.B) w.crossVectors(B, t).normalize(); else { if (!ile) w.crossVectors(abs(t.y) < .9 ? new THREE.Vector3(0, 1, 0) : B, t); w.addScaledVector(t, -w.dot(t)).normalize(); } v.crossVectors(t, w).normalize(); };
  const czub = (u, z) => { C.getPoint(u, pt); const c = pt.clone(), g = C.getTangent(u).clone(), R = pr(u), h = min(R[0], R[1]); rama(g); const K = []; for (let i = 0; i < kr; i++) K.push((z > 0 ? i + 1 : kr - i) / kr * PI / 2 * .97); for (const a of K) pierscien(c.clone().addScaledVector(g, z * sin(a) * h), g, [R[0] * cos(a), R[1] * cos(a)], z * sin(a)); };
  if (kon[0]) czub(0, -1); for (let i = 0; i <= q; i++) { const u = i / q; t.copy(C.getTangent(u)); rama(t); pierscien(C.getPoint(u), t.clone(), pr(u)); } if (kon[1]) czub(1, 1);
  for (let i = 0; i < ile - 1; i++) for (let a = 0; a < m; a++) { const x = i * m + a, y = i * m + (a + 1) % m; F.push(x, y, y + m, x, y + m, x + m); }
  return siatka(V, F, N);
};
// powłoka z zaokrąglonych prostokątów: S = [[z, x0, y0, x1, y1, promień rogu], …] od tyłu do przodu; cofnięcie do środka robi komorę. o.d / o.g = 1 zamyka początek / koniec
const skrzynka = (S, m = 4, o = {}) => {
  const P = [], F = [], q = 4 * (m + 1); for (const [z, x0, y0, x1, y1, r0] of S) { const r = max(.01, min(r0, (x1 - x0) / 2, (y1 - y0) / 2)); for (const [x, y, a] of [[x1 - r, y1 - r, 0], [x0 + r, y1 - r, 1], [x0 + r, y0 + r, 2], [x1 - r, y0 + r, 3]]) for (let i = 0; i <= m; i++) { const t = (a + i / m) * PI / 2; P.push(x + cos(t) * r, y + sin(t) * r, z); } }
  for (let j = 0; j < S.length - 1; j++) for (let i = 0; i < q; i++) { const a = j * q + i, b = j * q + (i + 1) % q; F.push(a, b, b + q, a, b + q, a + q); }
  for (const [t, g] of [[0, 0], [S.length - 1, 1]]) if (g ? o.g : o.d) { const v = P.length / 3, [z, x0, y0, x1, y1] = S[t]; P.push(...P.slice(t * q * 3, (t + 1) * q * 3), (x0 + x1) / 2, (y0 + y1) / 2, z); for (let i = 0; i < q; i++) g ? F.push(v + q, v + i, v + (i + 1) % q) : F.push(v + q, v + (i + 1) % q, v + i); }
  return siatka(P, F);
};
// pierścienie zaokrąglonej krawędzi: prostokąt [x0, y0, x1, y1, r], z = głębokość lica, b = promień krawędzi, z1 = 1 lico z przodu, −1 z tyłu
const rog3 = ([x0, y0, x1, y1, r], z, b, s = 1, n = 3) => { const K = []; for (let i = 0; i <= n; i++) { const a = i / n * PI / 2, d = b * (1 - cos(a)); K.push([z - s * b * (1 - sin(a)), x0 + d, y0 + d, x1 - d, y1 - d, max(.05, r - d)]); } return s > 0 ? K : K.reverse(); };
// pudło o obłych krawędziach (promień b na froncie i tyle, r w narożach)
const pudlo = (x0, y0, x1, y1, z0, z1, r, b, m = 4, n = 3) => { const p = [x0, y0, x1, y1, r]; return skrzynka([...rog3(p, z0, b, -1, n), ...rog3(p, z1, b, 1, n)], m, { d: 1, g: 1 }); };
// ząb: gładki stożek o zaokrąglonym czubku, czubek w górę; kam = mały klejnot
const zab = (w, h, q = 7) => lathe([[0, 0], [w * .5, 0], [w * .43, h * .42], [w * .2, h * .84], [0, h]], q);
const kam = (r, h = r, q = 6) => lathe([[0, -h], [r * .86, -h * .5], [r * .86, h * .5], [0, h]], q);
// drobna kulka z małej liczby trójkątów (płatki, śruby, krople)
const kulka = (w, h = w, d = w, q = 7) => { const g = lathe([[0, -.5], [.36, -.36], [.5, 0], [.36, .36], [0, .5]], q); g.scale(w, h, d); g.computeVertexNormals(); return g; };
// wycinek kuli o promieniu r i połowie kąta a (stopnie), wypukły ku +Z: tęczówki, źrenice, łatki na kulach
const czasza = (r, a, q = 16, p = 4) => { const g = lathe(Array.from({ length: p + 1 }, (_, i) => { const t = (1 - i / p) * a * RAD; return [i === p ? 0 : sin(t) * r, cos(t) * r]; }), q); g.rotateX(PI / 2); return g; };

/* ------------------------------------------------------------------ gładkie bryły z pola odległości: f(x, y, z) < 0 w środku */
// zlej = miękkie połączenie dwóch brył (k = szerokość przejścia), wytnij = wcięcie o obłych brzegach
const zlej = (a, b, k) => { const h = max(k - abs(a - b), 0) / k; return min(a, b) - h * h * k / 4; }, wytnij = (a, b, k) => -zlej(-a, b, k), czesc = (a, b, k) => -zlej(-a, -b, k);
const elips = (x, y, z, a, b = a, c = a) => { const p = hypot(x / a, y / b, z / c), q = hypot(x / a / a, y / b / b, z / c / c); return q < 1e-9 ? -min(a, b, c) : p * (p - 1) / q; };
const kaps = (x, y, z, A, B, r, s = r) => { const a = B[0] - A[0], b = B[1] - A[1], c = B[2] - A[2], t = clamp(((x - A[0]) * a + (y - A[1]) * b + (z - A[2]) * c) / (a * a + b * b + c * c)); return hypot(x - A[0] - a * t, y - A[1] - b * t, z - A[2] - c * t) - mix(r, s, t); };
const kostka = (x, y, z, a, b, c, r) => { const p = abs(x) - a + r, q = abs(y) - b + r, s = abs(z) - c + r; return hypot(max(p, 0), max(q, 0), max(s, 0)) + min(max(p, q, s), 0) - r; };
// pole → siatka: jeden punkt na oczko siatki o boku c, dociągnięty do powierzchni; normalne z pola, więc cieniowanie jest gładkie nawet przy dużych oczkach
const bryla = (f, A, B, c) => {
  const n = A.map((a, i) => Math.ceil((B[i] - a) / c - 1e-6)), s = n.map((m, i) => (B[i] - A[i]) / m), [nx, ny] = [n[0] + 1, n[1] + 1], at = (i, j, k) => i + nx * (j + ny * k), D = new Float32Array(nx * ny * (n[2] + 1)), id = new Int32Array(D.length).fill(-1), P = [], N = [], F = [];
  for (let k = 0; k <= n[2]; k++) for (let j = 0; j <= n[1]; j++) for (let i = 0; i <= n[0]; i++) D[at(i, j, k)] = f(A[0] + i * s[0], A[1] + j * s[1], A[2] + k * s[2]);
  const e = c * .04, gr = (x, y, z) => { const a = f(x + e, y, z) - f(x - e, y, z), b = f(x, y + e, z) - f(x, y - e, z), d = f(x, y, z + e) - f(x, y, z - e); return [a / e / 2, b / e / 2, d / e / 2]; };
  for (let k = 0; k < n[2]; k++) for (let j = 0; j < n[1]; j++) for (let i = 0; i < n[0]; i++) {
    const d = []; let ile = 0; for (let q = 0; q < 8; q++) { d[q] = D[at(i + (q & 1), j + (q >> 1 & 1), k + (q >> 2))]; ile += d[q] < 0; } if (!ile || ile === 8) continue;
    let x = 0, y = 0, z = 0, m = 0; for (let q = 0; q < 8; q++) for (const b of [1, 2, 4]) if (!(q & b) && d[q] < 0 !== d[q | b] < 0) { const t = d[q] / (d[q] - d[q | b]); x += (q & 1) + (b === 1 ? t : 0); y += (q >> 1 & 1) + (b === 2 ? t : 0); z += (q >> 2) + (b === 4 ? t : 0); m++; }
    let p = [A[0] + (i + x / m) * s[0], A[1] + (j + y / m) * s[1], A[2] + (k + z / m) * s[2]]; for (let r = 0; r < 3; r++) { const v = f(...p), g = gr(...p), l = g[0] ** 2 + g[1] ** 2 + g[2] ** 2 || 1, h = clamp(v / l, -c * .4, c * .4); p = p.map((a, q) => a - g[q] * h); }
    const g = gr(...p), l = hypot(...g) || 1; id[at(i, j, k)] = P.length / 3; P.push(...p); N.push(g[0] / l, g[1] / l, g[2] / l);
  }
  const d2 = (a, b) => (P[a * 3] - P[b * 3]) ** 2 + (P[a * 3 + 1] - P[b * 3 + 1]) ** 2 + (P[a * 3 + 2] - P[b * 3 + 2]) ** 2;
  for (let k = 0; k <= n[2]; k++) for (let j = 0; j <= n[1]; j++) for (let i = 0; i <= n[0]; i++) for (let o = 0; o < 3; o++) {
    const q = [i, j, k]; if (q[o] >= n[o]) continue; const u = (o + 1) % 3, w = (o + 2) % 3; if (!q[u] || !q[w] || q[u] >= n[u] || q[w] >= n[w]) continue;
    const b = [...q]; b[o]++; const x = D[at(...q)] < 0, y = D[at(...b)] < 0; if (x === y) continue;
    const c = (du, dw) => { const r = [...q]; r[u] -= du; r[w] -= dw; return id[at(...r)]; }; let v = [c(1, 1), c(0, 1), c(0, 0), c(1, 0)]; if (v.some(a => a < 0)) continue; if (!x) v.reverse();
    d2(v[0], v[2]) < d2(v[1], v[3]) ? F.push(v[0], v[1], v[2], v[0], v[2], v[3]) : F.push(v[1], v[2], v[3], v[1], v[3], v[0]);
  }
  return siatka(P, F, N);
};
// dzieli siatkę wzdłuż linii g(x, y, z) = 0 → [część z g < 0, reszta]; dzięki temu łatki i wnętrza paszczy mają równy brzeg i nie nachodzą na resztę
const podziel = (geo, g) => {
  const p = geo.attributes.position, q = geo.attributes.normal, I = geo.index.array, m = p.count, d = Array.from({ length: m }, (_, i) => g(p.getX(i), p.getY(i), p.getZ(i))), O = [0, 1].map(() => ({ P: [], N: [], F: [], M: new Map() }));
  const nowy = (o, k, a, b, t) => { if (o.M.has(k)) return o.M.get(k); const i = o.P.length / 3, x = (s, f) => mix(s[f](a), s[f](b), t); o.P.push(x(p, 'getX'), x(p, 'getY'), x(p, 'getZ')); const u = x(q, 'getX'), v = x(q, 'getY'), w = x(q, 'getZ'), l = hypot(u, v, w) || 1; o.N.push(u / l, v / l, w / l); o.M.set(k, i); return i; };
  const wz = (o, a) => nowy(o, a, a, a, 0), kr = (o, a, b) => { if (a > b) [a, b] = [b, a]; return nowy(o, m + a * m + b, a, b, d[a] / (d[a] - d[b])); };
  for (let i = 0; i < I.length; i += 3) {
    let t = [I[i], I[i + 1], I[i + 2]]; const s = t.filter(v => d[v] < 0).length; if (!s || s === 3) { const o = O[s ? 0 : 1]; o.F.push(...t.map(v => wz(o, v))); continue; }
    while (t.filter(v => d[v] < 0 === d[t[0]] < 0).length !== 1) t = [t[1], t[2], t[0]]; const [a, b, c] = t, x = O[d[a] < 0 ? 0 : 1], y = O[d[a] < 0 ? 1 : 0];
    x.F.push(wz(x, a), kr(x, a, b), kr(x, a, c)); y.F.push(kr(y, a, b), wz(y, b), wz(y, c), kr(y, a, b), wz(y, c), kr(y, a, c));
  }
  return O.map(o => o.F.length ? siatka(o.P, o.F, o.N) : null);
};
// siatka bez części, której i tak nie widać (g < 0 = schowane w innej bryle)
const bez = (geo, g) => podziel(geo, g)[1];
// ostre krawędzie: lód, kryształy
const ostre = g => { g = g.toNonIndexed(); g.computeVertexNormals(); return g; };
// jedna bryła w kilku kolorach: S = [[obszar g < 0, kolor, opcje], …], reszta w kolorze c
const strefy = (k, b, geo, S, c, o = {}, x = 0, y = 0, z = 0) => { for (const [g, kol, op] of S) { if (!geo) return k; const [a, r] = podziel(geo, g); a && k.add(b, a, kol, x, y, z, { ...o, ...op }); geo = r; } geo && k.add(b, geo, c, x, y, z, o); return k; };

/* ------------------------------------------------------------------ oczy bossów */
// źrenica na kuli o promieniu r; pion > 1 zwęża ją w kocią szparkę, dalej leżącą na kuli (bez zapadania się w tęczówkę)
const zrenica = (r, a, pion = 1) => { const g = czasza(r, a, 16, 3); if (pion > 1) { const p = g.attributes.position, v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); v.x /= pion; v.normalize(); g.attributes.normal.setXYZ(i, v.x, v.y, v.z); p.setXYZ(i, v.x * r, v.y * r, v.z * r); } } return g; };
// pełna kula, więc obraca się w oczodole bez przenikania; tęczówka i źrenica to wypukłe krążki na jej powierzchni. s = strona, r = promień; patrzy lekko w górę, bo kamera gry jest wysoko
const oko = (k, s, r, o = {}) => {
  const b = o.b || (s > 0 ? 'OkoL' : 'OkoP'), { te = '#FF9A1E', zr = '#1E1720', bialko = '#FFFFFF', ta = 38, za = 21, pion = 1, zez = 6, wd = 10 } = o, m = { in: MX(0, 0, 0, -wd, -s * zez), g: 0 };
  k.add(b, ball(2 * r, 2 * r, 2 * r, 15), bialko, 0, 0, 0, { ...(o.sw ? L : G), g: 0 }); if (te) k.add(b, czasza(r * 1.012, ta, 20, 3), te, 0, 0, 0, { ...(o.tsw ? L : G), ...m });
  k.add(b, zrenica(r * 1.03, za, pion), zr, 0, 0, 0, { ...G, ...m }).add(b, czasza(r * 1.045, 10, 9, 2), '#FFFFFF', 0, 0, 0, { ...L, in: MX(0, 0, 0, -wd - 13, -s * zez + 13) });
  k.add(b, czasza(r * 1.04, 5, 7, 1), '#FFFFFF', 0, 0, 0, { ...L, in: MX(0, 0, 0, -wd + 11, -s * zez - 11) });
};
// powieka: czasza zsuwana w dół po oku (gra przesuwa ją od +0,6 do −1,5 względem spoczynku); brew siedzi na niej, więc mina zmienia się razem z powieką. Oś kości = środek oka + 1,1 w górę
const powieka = (k, s, r, c, o = {}) => {
  const b = o.b || (s > 0 ? 'PowiekaL' : 'PowiekaP'), { rant = c, d = -.9, tilt = 13, brew, bk = 16, bl = 1, bg = 1, gr = .36, mat = 'gloss' } = o, a0 = Math.asin(d / r), P = [], m = { in: MX(0, 0, 0, -tilt) }; for (let i = 0; i <= 6; i++) { const a = mix(a0, PI / 2, i / 6); P.push([i === 6 ? 0 : cos(a) * r, sin(a) * r]); }
  k.add(b, lathe(P, 23), c, 0, 0, 0, { mat, ...m, g: .1 }).add(b, tor(cos(a0) * r, gr, 23, 5), rant, 0, d, 0, { rx: 90, mat, ...m, g: 0 });
  if (brew) k.add(b, waz([[-r * .95 * bl, .1, -.25], [-r * .3, .5, .3], [r * .4, .35, .3], [r * 1.02 * bl, -.15, -.3]], [.42 * bg, .78 * bg, .85 * bg, .5 * bg], 7, 7, { kr: 2 }), brew, -s * r * .06, r * .5, r * .9, { rz: s * bk, ...G, g: 0 });
};
// dolna powieka: gruby łuk pod okiem w kolorze pyska
const worek = (k, b, x, y, z, r, c, gr = .6) => k.add(b, waz(Array.from({ length: 9 }, (_, i) => { const a = (180 + i * 22.5) * RAD; return [cos(a) * (r + .1), sin(a) * (r + .1), 0]; }), [.25, .66, .92, 1, 1, 1, .92, .66, .25].map(v => v * gr), 14, 6, { kr: 2 }), c, x, y, z, { rx: -18, ...G, g: 0 });
// usta z zębów wzdłuż krzywej: P(t) → [x, y, z, kąt w płaszczyźnie frontu]
const wzdluzKrzywej = (P, ile, fn, a = 0, b = 1) => { for (let i = 0; i < ile; i++) { const t = mix(a, b, ile > 1 ? i / (ile - 1) : .5); fn(P(t), i, t); } };
const bez2 = (a, b, c) => t => a.map((v, i) => v * (1 - t) ** 2 + 2 * b[i] * t * (1 - t) + c[i] * t * t), bez3 = (a, b, c, d) => t => a.map((v, i) => v * (1 - t) ** 3 + 3 * b[i] * t * (1 - t) ** 2 + 3 * c[i] * t * t * (1 - t) + d[i] * t ** 3);
const krzywa = (f, n = 12, a = 0, b = 1) => Array.from({ length: n + 1 }, (_, i) => f(mix(a, b, i / n)));

/* ------------------------------------------------------------------ drobiazgi wspólne */
// cyfra zegara z siedmiu kresek
const CYFRY = { 0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 9: 'abcdfg', 5: 'afgcd' };
const cyfra = (k, b, z, x, y, zz, h, c, o = {}) => { const g = h * .13, w = h * .5, u = { a: [0, h / 2, 1], d: [0, -h / 2, 1], g: [0, 0, 1], b: [w / 2, h / 4, 0], c: [w / 2, -h / 4, 0], f: [-w / 2, h / 4, 0], e: [-w / 2, -h / 4, 0] }; for (const q of CYFRY[z]) { const [dx, dy, p] = u[q]; k.add(b, box(p ? w * .86 : g, p ? g : h * .42, .1), c, x + dx, y + dy, zz, { ...L, ...o }); } };
// kocia łapa: noga z paskami, skarpetka, trzy palce i pazury; podeszwa na y = 0
const kociaLapa = (k, b, x, z, ry = 0, h = 6.4, C = ['#F28A2E', '#CF571A', '#FFDCAE']) => {
  const o = { in: MX(x, 0, z, 0, ry) }, f = (x, y, z) => czesc(zlej(kaps(x, y, z, [0, h, -.6], [0, 2.2, -.4], 2.5, 2.2), elips(x, y - 1.5, z - .6, 3.1, 1.9, 3.1), 1.5), .02 - y, .5);
  strefy(k, b, bryla(f, [-3.6, -.4, -4], [3.6, h + 1.6, 4.6], 1.1), [[(x, y, z) => y - 2.7 - z * .12, C[2]], [(x, y) => abs(y - h + 1.7) - .45, C[1]]], C[0], { g: .16, ...o });
  for (const a of [-1, 0, 1]) k.add(b, ball(2.2, 2.1, 2.7, 7), C[2], a * 1.95, 1.06, a ? 2.9 : 3.4, { ry: a * 14, g: .2, ...o }).add(b, zab(.6, 1, 5), '#FFFDF6', a * 2.15, .6, a ? 4 : 4.5, { rx: 100, ry: 0, ...G, ...o });
};
// koło z oponą na osi X: s = strona (piasta na zewnątrz), r = promień, w = szerokość; śruby i klocki bieżnika pokazują obrót
const kolo = (k, b, s, x, r, w, c = '#FFD23A', ile = 11) => {
  k.add(b, lathe([...(s < 0 ? [[0, -w * .3]] : []), [r * .5, -w * .4], [r * .8, -w * .5], [r * .95, -w * .3], [r * .95, w * .3], [r * .8, w * .5], [r * .5, w * .4], ...(s > 0 ? [[0, w * .3]] : [])], 24), '#2A2430', x, 0, 0, { rz: 90, mat: 'fur', g: 0 });
  for (let i = 0; i < ile; i++) for (const q of [1, -1]) k.add(b, box(w * .5, r * .16, r * .28), '#241A2C', 0, r * .95, 0, { ry: q * 22, g: 0, in: MX(x + q * w * .21, 0, 0, (i + (q > 0 ? .5 : 0)) / ile * 360) });
  k.add(b, lathe([[r * .62, w * .36], [r * .6, w * .5], [r * .5, w * .52], [r * .42, w * .32], [r * .22, w * .3], [r * .18, w * .56], [0, w * .6]], 18), c, x, 0, 0, { rz: -s * 90, ...M }); for (let i = 0; i < 5; i++) k.add(b, cyl(r * .07, r * .09, w * .16, 5), '#FFFDF6', x + s * w * .36, cos(i * 1.2566) * r * .32, sin(i * 1.2566) * r * .32, { rz: 90, ...M });
};
// kępka trawy: zakrzywione źdźbła z jednego miejsca
const trawa = (k, b, m, ile = 7, h = 3, c = ['#46C878', '#3C9A4C', '#7BD07C'], q = 5) => { for (let i = 0; i < ile; i++) { const a = i * 2.4, r = ile > 1 ? .25 + i / ile * .5 : 0, l = h * (.72 + (i * 37 % 10) / 28), x = cos(a), z = sin(a); k.add(b, waz([[x * r * .5, -.2, z * r * .5], [x * r * 1.1, l * .5, z * r * 1.1], [x * (r * 1.5 + l * .32), l, z * (r * 1.5 + l * .32)]], [h * .1, h * .115, .03], 4, q, { k: [0, 0], B: [-z, 0, x] }), c[i % c.length], 0, 0, 0, { ...G, in: m, g: .3 }); } };
// stokrotka: płatki dookoła środka, twarzą ku +Y
const stokrotka = (k, b, m, q = 1, c = '#FFFFFF') => { const o = { in: m.clone().multiply(new THREE.Matrix4().makeScale(q, q, q)), ...G, g: 0 }; for (let i = 0; i < 7; i++) k.add(b, kulka(1.02, .36, .68, 6), c, cos(i * .8976) * .78, 0, sin(i * .8976) * .78, { ry: -i * 51.43, ...o }); k.add(b, ball(.95, .6, .95, 8), '#FFD23A', 0, .14, 0, o); };
// wtyczka na końcu kabla
const wtyczka = (k, b, m, c, q = 1) => { const o = { in: m.clone().multiply(new THREE.Matrix4().makeScale(q, q, q)) }; k.add(b, lathe([[0, -1.1], [.5, -1.1], [.62, -.4], [1.05, .1], [1.1, 1.3], [.85, 1.6], [0, 1.6]], 14), c, 0, 0, 0, { ...G, ...o }); for (const s of [1, -1]) k.add(b, rbox(.2, 1.5, .5, .08, 1), '#FFC636', s * .45, 2.2, 0, { ...M, ...o }); };
// punkty na obwodzie zaokrąglonego prostokąta (pół szerokości hx, pół głębokości hz, róg r) na wysokości y: t = 0 to środek frontu, dalej przez +X w tył
const obwod = (hx, hz, r, y = 0) => { const a = hx - r, b = hz - r, l = r * PI / 2, S = [a, l, 2 * b, l, 2 * a, l, 2 * b, l, a], sum = S.reduce((x, y) => x + y); return t => {
  let s = t * sum, i = 0; while (i < 8 && s > S[i]) s -= S[i++]; const k = s / r, c = cos(k) * r, d = sin(k) * r;
  const [x, z] = [() => [s, hz], () => [a + d, b + c], () => [hx, b - s], () => [a + c, -b - d], () => [a - s, -hz], () => [-a - d, -b - c], () => [-hx, -b + s], () => [-a - c, b + d], () => [-a + s, hz]][i](); return [x, y, z]; }; };
// ciemna szczelina (otwór wentylacyjny) o okrągłych końcach: w × h, twarzą ku +Z, wystaje o d
const szpara = (w, h, d = .3, n = 4) => { const P = [], F = [], O = [], r = w / 2; for (const s of [1, -1]) for (let i = 0; i <= n; i++) { const a = (s > 0 ? 0 : PI) + i / n * PI; O.push([cos(a) * r, sin(a) * r + s * (h / 2 - r)]); } const m = O.length; for (const [x, y] of O) P.push(x, y, d); P.push(0, 0, d); for (const [x, y] of O) P.push(x, y, d); for (const [x, y] of O) P.push(x, y, -d); for (let i = 0; i < m; i++) { const j = (i + 1) % m; F.push(m, i, j, m + 1 + i, 2 * m + 1 + i, 2 * m + 1 + j, m + 1 + i, 2 * m + 1 + j, m + 1 + j); } return siatka(P, F); };
// kłąb futra: kilka zlanych kulek
const klab = (k, b, m, r, c, ziarno = 1) => { const P = Array.from({ length: 6 }, (_, i) => { const a = i * 2.4 + ziarno; return [cos(a) * .55, sin(i * 1.7 + ziarno) * .35, sin(a) * .55, .55 + (i * 31 % 7) * .035]; }), f = (x, y, z) => P.reduce((d, [a, b, c, q]) => zlej(d, hypot(x - a, y - b, z - c) - q, .16), 9); k.add(b, bryla(f, [-1.4, -1.2, -1.4], [1.4, 1.2, 1.4], .42), c, 0, 0, 0, { in: m.clone().multiply(new THREE.Matrix4().makeScale(r, r, r)), mat: 'fur', g: .3 }); };
// prażona kukurydza: kilka zlanych pęcherzy i żółta łuska
const popcorn = (k, b, m, q = 1, c = .5) => { const B = [[0, .1, 0, 1], [.95, .35, .2, .8], [-.8, .5, .3, .85], [.1, .95, -.3, .85], [.25, .2, .95, .75], [-.3, -.2, -.85, .8], [-.15, -.6, .35, .65]], f = (x, y, z) => B.reduce((d, [a, b, c, r]) => zlej(d, hypot(x - a, y - b, z - c) - r, .1), 9); k.add(b, bryla(f, [-1.9, -1.5, -1.9], [2, 2.1, 1.9], c), '#FFF3DC', 0, 0, 0, { in: m.clone().multiply(new THREE.Matrix4().makeScale(q, q, q)), g: .2, ...G }).add(b, ball(.9, .7, .9, 6), '#FFD23A', .45, -.75, .35, { in: m.clone().multiply(new THREE.Matrix4().makeScale(q, q, q)), ...G }); };

/* ------------------------------------------------------------------ twarze sprzętów i potworów */
// oko w jednym kawałku: kula, tęczówka, źrenica, błysk, powieka i brew. m = środek oka i kierunek patrzenia (+Z), s = strona (1 = prawa dla widza); wd = o ile stopni patrzy w górę, ot = jak wysoko z przodu kończy się powieka (kamera gry patrzy z góry, więc oko musi być otwarte ku górze)
const galka = (k, b, m, s, r, o = {}) => {
  const { te = '#FFB81F', zr = '#1E1720', bialko = '#FFFFFF', ta = 47, za = 28, zez = 8, wd = 14, lid, ot = 34, lt = 14, brew, bk = 18, bl = 1, bg = 1, by = .98, bz = .56, sw, n = 20, pion = 1, tyl } = o, w = a => m.clone().multiply(a), p = w(MX(0, 0, 0, -wd, -s * zez)), bs = min(wd + za * .55, lid ? ot - za * .42 - 3 - (s < 0 ? lt * .35 : 0) : 90); // bs = wysokość błysku, zawsze pod powieką
  k.add(b, tyl ? czasza(r, 180, n, 7) : czasza(r, 120, n, 5), bialko, 0, 0, 0, { ...(sw ? L : G), in: m, g: 0 }); if (te) k.add(b, czasza(r * 1.045, ta, 18, 2), te, 0, 0, 0, { ...G, in: p, g: 0 });
  k.add(b, pion > 1 ? zrenica(r * 1.066, za, pion) : czasza(r * 1.066, za, 15, 2), zr, 0, 0, 0, { ...G, in: p, g: 0 }).add(b, czasza(r * 1.09, za * .42, 9, 1), '#FFFFFF', 0, 0, 0, { ...L, in: w(MX(0, 0, 0, -bs, -s * zez + za * .5)), g: 0 });
  if (lid) k.add(b, czasza(r * 1.14, 90, 17, 4), lid, 0, 0, 0, { ...G, in: w(MX(0, 0, 0, 0, 0, s * lt)), rx: -90 - ot, g: .1 });
  if (brew) k.add(b, waz([[-r * bl, -.06 * r, -.2 * r], [-r * .3, .2 * r, .12 * r], [r * .35, .16 * r, .12 * r], [r * bl, -.1 * r, -.22 * r]], [.15 * r * bg, .27 * r * bg, .27 * r * bg, .15 * r * bg], 5, 6, { kr: 1 }), brew, 0, r * by, r * bz, { in: w(MX(0, 0, 0, 0, 0, s * bk)), ...G, g: 0 });
};
// tanie drobiazgi: kropka (płaska kopułka ku +Y), ziarno, kwiatek, źdźbła
const kropka = (r, h = r * .3, q = 7) => { const P = [0, h, 0], F = []; for (let i = 0; i < q; i++) { const a = i / q * PI * 2; P.push(sin(a) * r, 0, cos(a) * r); F.push(0, 1 + i, 1 + (i + 1) % q); } return siatka(P, F); };
const ziarno = (w, h, d, q = 5) => { const g = lathe([[0, -.5], [.42, -.26], [.42, .26], [0, .5]], q); g.scale(w, h, d); g.computeVertexNormals(); return g; };
const kwiatek = (k, b, m, q = 1, c = '#FFFFFF') => { const o = { in: m.clone().multiply(new THREE.Matrix4().makeScale(q, q, q)), ...G, g: 0 }; for (let i = 0; i < 7; i++) k.add(b, ziarno(1.1, .34, .74), c, cos(i * .8976) * .8, 0, sin(i * .8976) * .8, { ry: -i * 51.43, ...o }); k.add(b, kulka(.95, .6, .95, 7), '#FFD23A', 0, .12, 0, o); };
const zdzbla = (k, b, m, ile = 5, h = 2, c) => trawa(k, b, m, ile, h, c, 4);
// naklejka na krzywej powierzchni: obrys widoczny ze środka c, f(x, y) = z powierzchni, d = ile wystaje
const latka = (P, f, d = .05, p = 2, c) => { const m = P.length, V = [], F = [], [cx, cy] = c || P.reduce((a, q) => [a[0] + q[0] / m, a[1] + q[1] / m], [0, 0]); for (let j = 1; j <= p; j++) for (const [x, y] of P) { const a = mix(cx, x, j / p), b = mix(cy, y, j / p); V.push(a, b, f(a, b) + d); } V.push(cx, cy, f(cx, cy) + d); const s = P.reduce((a, [x, y], i) => { const [u, v] = P[(i + 1) % m]; return a + x * v - u * y; }, 0) > 0; const t = (a, b, c) => s ? F.push(a, b, c) : F.push(a, c, b); for (let i = 0; i < m; i++) { const j = (i + 1) % m; t(p * m, i, j); for (let q = 0; q < p - 1; q++) { const a = q * m; t(a + i, a + i + m, a + j + m); t(a + i, a + j + m, a + j); } } return siatka(V, F); };
const elipsa = (x, y, a, b = a, q = 16, kat = 0) => Array.from({ length: q }, (_, i) => { const t = i / q * PI * 2, u = cos(t) * a, v = sin(t) * b, c = cos(kat * RAD), s = sin(kat * RAD); return [x + u * c - v * s, y + u * s + v * c]; });
const gladko = (P, q = 24, t = .5) => new THREE.CatmullRomCurve3(P.map(([x, y]) => new THREE.Vector3(x, y, 0)), true, 'catmullrom', t).getSpacedPoints(q).slice(0, q).map(v => [v.x, v.y]);
// dynia: żebrowana, spłaszczona kula; z = liczba żeber, q = punkty na żebro, p = pierścienie. dyniaZ(x, y) = przód tej samej powierzchni (na wycięte oczy i zęby)
const zebro = (a, z, gl, s) => 1 - gl * (1 - abs(sin(a * z / 2)) ** .55) * s;
const dynia = (w, h, d, z = 10, q = 3, p = 9, gl = .13) => { const V = [], F = [], m = z * q; for (let j = 1; j < p; j++) { const u = j / p * PI, s = sin(u) ** .8, y = -cos(u) * h / 2 * (1 - .22 * (1 - s) ** 2); for (let i = 0; i < m; i++) { const a = i / m * PI * 2, r = s * zebro(a, z, gl, s); V.push(sin(a) * r * w / 2, y, cos(a) * r * d / 2); } } V.push(0, -h * .36, 0, 0, h * .36, 0); const b = m * (p - 1); for (let i = 0; i < m; i++) { const j = (i + 1) % m; F.push(b, j, i, b + 1, b - m + i, b - m + j); for (let t = 0; t < p - 2; t++) { const a = t * m; F.push(a + i, a + j, a + j + m, a + i, a + j + m, a + i + m); } } return siatka(V, F); };
const dyniaZ = (w, h, d, z = 10, gl = .13) => (x, y) => { const s = sqrt(max(.02, 1 - (2 * y / h) ** 2)) ** .8; let a = 0, b = d / 2; for (let i = 0; i < 16; i++) { const c = (a + b) / 2, r = hypot(2 * x / w, 2 * c / d); r < s * zebro(Math.atan2(2 * x / w, 2 * c / d), z, gl, s) ? a = c : b = c; } return a; };
// sprężyna wzdłuż +Z: promień, długość, zwoje, grubość drutu
const sprezyna = (r, l, ile, gr, q = 9) => waz(krzywa(t => [cos(t * ile * PI * 2) * r, sin(t * ile * PI * 2) * r, t * l], ile * 8), gr, ile * q, 5, { kr: 1 });
// jesienny liść zgięty wzdłuż żyłki, z obu stron pełny; leży w płaszczyźnie XZ, ogonek ku −Z
const LISC = [[0, -.9], [.3, -.5], [.85, -.55], [.6, -.05], [.95, .35], [.42, .4], [0, 1.15], [-.42, .4], [-.95, .35], [-.6, -.05], [-.85, -.55], [-.3, -.5]];
const lisc = (q = 1, zg = .35) => { const V = [], F = [], N = LISC.length, P = [[0, 0], ...LISC]; for (const s of [1, -1]) for (const [x, z] of P) V.push(x * q, abs(x) * zg * q + s * .004, z * q); for (let i = 1; i <= N; i++) { const j = i % N + 1; F.push(0, j, i, N + 1, N + 1 + i, N + 1 + j); } return siatka(V, F); };
// drewniane koło wozu na osi X
const koloWozu = (k, b, x, y, z, r, c = '#8C5A33', c2 = '#5B3320', s = 1) => { k.add(b, tor(r * .84, r * .17, 22, 6), c, x, y, z, { ry: 90, g: .05 }).add(b, tor(r * .97, r * .07, 22, 4), '#3A3745', x, y, z, { ry: 90, ...M }); for (let i = 0; i < 3; i++) k.add(b, cyl(r * .085, r * .085, r * 1.6, 5), c2, x, y, z, { rx: i * 60 + 12, ...G, g: 0 }); k.add(b, lathe([[0, -.42], [.3, -.42], [.34, .2], [.2, .46], [0, .5]].map(([a, q]) => [a * r, q * r]), 11), '#FFC636', x, y, z, { rz: -s * 90, ...M }); };
// etykieta na walcu o promieniu R: połowa kąta a (stopnie), od y0 do y1, rogi r
const etykieta = (R, a, y0, y1, r = .5, q = 14) => { const V = [], N = [], F = [], L0 = a * RAD * R; for (let i = 0; i <= q; i++) { const u = (i / q * 2 - 1), l = u * L0, t = max(0, abs(l) - (L0 - r)), c = r - sqrt(max(0, r * r - t * t)), b = l / R; for (const y of [y0 + c, y1 - c]) { V.push(sin(b) * R, y, cos(b) * R); N.push(sin(b), 0, cos(b)); } } for (let i = 0; i < q; i++) { const j = i * 2; F.push(j, j + 2, j + 3, j, j + 3, j + 1); } return siatka(V, F, N); };
// pigułka w dwóch kolorach wzdłuż Y: promień, długość
const pigulka = (k, b, r, l, c1, c2, o = {}, x = 0, y = 0, z = 0, q = 14) => { const h = l / 2, P = [[0, h], [r * .5, h - r * .13], [r * .87, h - r * .5], [r, h - r], [r, 0]]; k.add(b, lathe(P.slice().reverse(), q), c1, x, y, z, { ...G, g: .06, ...o }).add(b, lathe([...P.map(([a, v]) => [a * 1.05, -v]), [r * .97, 0]], q), c2, x, y, z, { ...G, g: .06, ...o }); };
// łapka z poduszek (zamiast zakazanego znaku krzyża): na płaskiej tabliczce albo na walcu o promieniu R wokół osi m
const lapka = (k, b, m, q, c, d = .3, R = 0) => { for (const [x, y, w, h, s] of [[0, -.28, 1.3, 1.05, 8], [-.72, .32, .46, .58, 6], [-.26, .7, .46, .58, 6], [.26, .7, .46, .58, 6], [.72, .32, .46, .58, 6]]) k.add(b, kulka(w * q, h * q, d, s), c, 0, y * q, R, { in: R ? m.clone().multiply(MX(0, 0, 0, 0, x * q / R / RAD)) : m.clone().multiply(MX(x * q)), ...G, g: 0 }); };
// kopułka elipsoidy (połowy osi a, b, c) od szczytu +Y do kąta kat; s = 0 albo 1 zostawia co drugie pole, czyli kratkę z serwetki w dwóch kolorach
const czepek = (a, b, c, kat, q = 12, p = 4, s) => { const V = [], N = [], F = [], t = (j, i) => { const u = j / p * kat * RAD, v = i / q * PI * 2, x = sin(u) * sin(v), y = cos(u), z = sin(u) * cos(v), l = hypot(x / a, y / b, z / c); V.push(x * a, y * b, z * c); N.push(x / a / l, y / b / l, z / c / l); return V.length / 3 - 1; }; for (let j = 0; j < p; j++) for (let i = 0; i < q; i++) { if (s !== undefined && (i + j) % 2 !== s) continue; const A = t(j, i), B = t(j + 1, i), C = t(j + 1, i + 1); F.push(A, B, C); if (j) F.push(A, C, t(j, i + 1)); } return siatka(V, F, N); };
// cała jednokostna rzecz pomniejszona względem środka podłogi
const zmniejsz = (k, q) => k.parts.forEach(p => p.m.premultiply(new THREE.Matrix4().makeScale(q, q, q)));

export const WROGOWIE3 = {
  /* ================ mikrofala: BOSS „DING DONG”, opętana mikrofalówka na kocich łapkach. Drzwi ANG(0, −1,92, 0), Szczeka = dolna warga na drzwiach, Talerz się kręci */
  mikrofala: () => n(k => {
    const T = '#46C8D8', D = '#2A8FA6', C = '#FFF3DC', S = '#D7E3EE', N = '#241A2C', K = 'Korpus';
    // korpus z komorą
    const O = [-14, 5.2, 14, 22.2, 5], H = [-11, 8.2, 4.6, 19.2];
    k.add(K, skrzynka([...rog3(O, -8.5, 2.4, -1), ...rog3(O, 7, 2.2, 1), [7, H[0] - .5, H[1] - .5, H[2] + .5, H[3] + .5, 2.2], [6.85, H[0] - .15, H[1] - .15, H[2] + .15, H[3] + .15, 2], [6.4, ...H, 1.8], [5, ...H, 1.8]], 5, { d: 1 }), T, 0, 0, 0, { ...G, g: .16 });
    k.add(K, skrzynka([[5.1, ...H, 1.8], [-5.6, ...H, 1.8]], 4), '#FF9A1E', 0, 0, 0, L).add(K, skrzynka([[-5.6, ...H, 1.8], [-6.4, H[0] + 1.2, H[1] + 1.2, H[2] - 1.2, H[3] - 1.2, 1]], 4, { g: 1 }), '#FFC636', 0, 0, 0, L);
    for (let i = 0; i < 6; i++) k.add(K, zab(2.3, 2.4, 7), W, -9.6 + i * 2.56, 19.4, 4.4, { rx: 180, ...G }); for (let i = 0; i < 5; i++) k.add(K, zab(1.9, 1.7, 7), W, -8.4 + i * 2.6, 8.1, 4.6, G);
    // panel: zegar, guziki, pokrętło
    k.add(K, pudlo(5.8, 7.6, 12.9, 19.8, 6.4, 7.7, 1.5, .45, 3, 2), C, 0, 0, 0, { ...G, g: .06 }).add(K, pudlo(6.5, 15.8, 12.2, 19, 7.4, 8.15, .7, .22, 2, 1), '#1E2A3A', 0, 0, 0, { ...G, g: 0 });
    [[1, 6.95], [2, 8.35], [0, 10.3], [0, 11.55]].forEach(([c, x]) => cyfra(k, K, c, x, 17.4, 8.2, 1.9, '#46E07A')); for (const y of [.45, -.45]) k.add(K, box(.28, .28, .1), '#46E07A', 9.33, 17.4 + y, 8.2, L);
    [R, '#FFD23A', '#46C878', '#4FB4FF', '#FF7AC8', '#8A4FD0'].forEach((c, i) => k.add(K, rbox(1.6, 1.15, .9, .32, 1), c, 7.3 + i % 3 * 2.05, 14.2 - (i / 3 | 0) * 1.65, 7.8, G));
    k.add(K, cyl(1.75, 1.95, .9, 22), Y, 9.35, 9.75, 8, { rx: 90, ...M }).add(K, rbox(.42, 2.4, .5, .18, 1), N, 9.35, 9.75, 8.5, { rz: -38, ...G });
    // tył: kratka, tabliczka, kabel jak ogon z wtyczką
    k.add(K, pudlo(-9.5, 8, 9.5, 19.5, -9.1, -8, 1.6, .4, 3, 2), D, 0, 0, 0, G); for (let i = 0; i < 5; i++) k.add(K, rbox(9, .7, .5, .22, 1), N, 3.4, 10.2 + i * 1.75, -9.15, { g: 0 }); k.add(K, tor(2.3, .3, 22, 6), S, -5.2, 13.7, -9.15, M).add(K, cyl(2.2, 2.2, .3, 20), N, -5.2, 13.7, -9.05, { rx: 90, g: 0 }); for (const a of [20, 80, 140]) k.add(K, rbox(4.2, .7, .3, .14, 1), S, -5.2, 13.7, -9.2, { rz: a, ...M });
    for (const s of [1, -1]) for (let i = 0; i < 3; i++) k.add(K, rbox(.4, 5.6, .9, .18, 1), D, s * 13.95, 14, -4 + i * 2.2, { ...G, g: 0 });
    k.add(K, waz([[7, 7.6, -8.6], [10, 5.4, -11], [14.4, 6.6, -11.4], [16.2, 11.5, -10.4], [14.6, 17, -9.6], [15.4, 22, -9]], .62, 20, 7), N, 0, 0, 0, { ...G, g: 0 }); wtyczka(k, K, MX(15.75, 23.6, -8.7, 8, 10, -14), '#FF6FAE', 1.35);
    // łapki, dzwonek
    for (const s of [1, -1]) { kociaLapa(k, K, s * 9.4, 2.6, s * 12); kociaLapa(k, K, s * 9.4, -5, s * 8); }
    k.add(K, cyl(3.7, 3.9, .7, 26), N, 0, 22.3, -2.6, G).add(K, lathe([[3.5, 0], [3.55, .4], [3.25, .6], [3.1, 1.7], [2.5, 2.9], [1.5, 3.6], [.5, 3.85], [0, 3.85]], 26), Y, 0, 22.6, -2.6, M).add(K, cyl(.45, .5, .8, 10), S, 0, 26.7, -2.6, M).add(K, ball(1.5, 1, 1.5, 9), R, 0, 27.3, -2.6, G);
    // oczy w kopułkach
    for (const s of [1, -1]) { k.add(K, ball(8.2, 7.4, 7.4, 14), T, s * 5.7, 22.6, 1.9, { ...G, g: .12 }); worek(k, K, s * 5.7, 24.1, 4.5, 2.9, T, .7); oko(k, s, 3, { te: '#FF7A2A' }); powieka(k, s, 3.5, D, { rant: '#1F6FA8', brew: N }); }
    for (const y of [4.7, -4.7]) k.add(K, cyl(.6, .6, 2.6, 10), S, -13.1, 13.7 + y, 7, M).add(K, kulka(1.2, .9, 1.2), Y, -13.1, 15.1 + y, 7, M);
    // drzwi: ciemna szyba ze świecącym, zębatym uśmiechem
    const A = [-.95, -6.9, 16.9, 6.9, 2.4], B = [1.5, -5.3, 14, 5.3], g = (z, d, r) => [z, B[0] - d, B[1] - d, B[2] + d, B[3] + d, r], ty = rog3(A, -.95, .9, -1), pr = rog3(A, .95, .9, 1);
    k.add('Drzwi', skrzynka([g(-.95, .4, 1.6), ...ty, ...pr, g(.95, .4, 1.6), g(.75, .05, 1.4), g(-.75, .05, 1.4), g(-.95, .4, 1.6)], 4), S, 0, 0, 0, { ...G, g: .12 });
    const gora = bez2([2.3, 2.9], [7.75, -.9], [13.2, 2.9]), dol = bez3([13.2, 2.9], [12.9, -3.2], [10.2, -4.4], [7.75, -4.4]), dol2 = bez3([7.75, -4.4], [5.3, -4.4], [2.6, -3.2], [2.3, 2.9]), szyba = roundPoly([[1.4, -5.4], [14.1, -5.4], [14.1, 5.4], [1.4, 5.4]], 1.5), us = new THREE.Path();
    krzywa(gora, 10).forEach((p, i) => i ? us.lineTo(...p) : us.moveTo(...p)); krzywa(dol, 7).slice(1).forEach(p => us.lineTo(...p)); krzywa(dol2, 7).slice(1, -1).forEach(p => us.lineTo(...p)); szyba.holes.push(us);
    k.add('Drzwi', slab(szyba, .9, .12, 4), N, 0, 0, 0, { ...G, g: 0 }).add('Drzwi', box(11.6, 8, .2), '#FF8A1E', 7.75, -.7, -.2, L).add('Drzwi', ball(8.6, 4, .3, 14), '#FFC636', 7.75, -1.6, -.12, L);
    wzdluzKrzywej(gora, 6, ([x, y], i, t) => k.add('Drzwi', zab(1.75, i % 5 ? 2.3 : 1.7, 7), W, x, y + .35, .42, { rz: 180 - (t - .5) * -40, s: [1, 1, .6], ...G }), .1, .9);
    k.add('Drzwi', cap(.5, 8, 10), Y, 15.5, 0, 2.1, M); for (const y of [3.3, -3.3]) k.add('Drzwi', cyl(.42, .42, 1.6, 9), Y, 15.5, y, 1.3, { rx: 90, ...M });
    // dolna warga z zębami: opada jak zwodzony most
    const war = t => { const [x, y] = t < .5 ? dol2(1 - t * 2) : dol(1 - (t - .5) * 2); return [x - 7.75, y + 4.4]; }, wz = krzywa(war, 14, .1, .9).map(([x, y]) => [x, y, 0]);
    k.add('Szczeka', waz(wz, .5, 20, 7), '#C22640', 0, 0, 0, { ...G, g: 0 }); wzdluzKrzywej(war, 5, ([x, y], i, t) => k.add('Szczeka', zab(1.7, 2, 7), W, x, y + .1, .05, { rz: (t - .5) * 62, s: [1, 1, .6], ...G }), .22, .78);
    // talerz z popcornem
    k.add('Talerz', lathe([[0, 0], [4.6, 0], [5.1, .35], [5, .6], [4.4, .4], [0, .4]], 28), '#EAF7FF', 0, 0, 0, { ...G, g: 0 }); for (let i = 0; i < 12; i++) { const g = new THREE.LatheGeometry([[2.5, .4], [2.9, .5], [3.7, 3.6], [3.95, 3.8], [3.6, 3.85], [3.3, 3.4]].map(p => new THREE.Vector2(...p)), 2, i * PI / 6, PI / 6); g.deleteAttribute('uv'); k.add('Talerz', g, i % 2 ? R : W, 0, 0, 0, { ...G, g: .1 }); }
    { const P = []; for (let i = 0; i < 15; i++) { const a = i * 2.4, q = sqrt(i / 15) * 3; P.push([cos(a) * q, 4 + (3 - q) * .55 + (i % 3) * .2, sin(a) * q, .95 + (i % 4) * .1]); } k.add('Talerz', bryla((x, y, z) => P.reduce((d, [a, b, c, r]) => zlej(d, hypot(x - a, y - b, z - c) - r, .25), 99), [-4.4, 2.6, -4.4], [4.4, 7, 4.4], .8), C, 0, 0, 0, { ...G, g: .25 }).add('Talerz', lathe([[3.5, 3.3], [2.2, 3.75], [0, 3.9]], 24), '#FFE2B0', 0, 0, 0, { ...G, g: 0 }); for (const i of [1, 4, 6, 9, 12]) k.add('Talerz', ball(1, .8, 1, 6), '#FFD23A', P[i][0] * 1.1, P[i][1] + .75, P[i][2] * 1.1, G); }
  }, { Korpus: ['', 0, 0, 0], OkoL: ['Korpus', 5.7, 24.4, 3.7], OkoP: ['Korpus', -5.7, 24.4, 3.7], PowiekaL: ['Korpus', 5.7, 25.5, 3.7], PowiekaP: ['Korpus', -5.7, 25.5, 3.7], Drzwi: ['Korpus', -12, 13.7, 8.1], Szczeka: ['Drzwi', 7.75, -4.4, .75], Talerz: ['Korpus', -3.2, 8.4, -.4] }),
  /* ================ mroz: BOSS „KING FROST”, dwudrzwiowa lodówka z lodową koroną. Szczeka = dolne drzwi, opadają jak zwodzony most */
  mroz: () => n(k => {
    const B = '#5BB8E8', D = '#8FE3FF', S = '#FFFFFF', C = '#2F8FD0', N = '#33307A', LO = '#EAF7FF', K = 'Korpus', g0 = { ...G, g: 0 };
    const sopel = (b, x, y, z, w, h, o = {}) => k.add(b, lathe([[0, 0], [w * .5, 0], [w * .42, h * .3], [w * .24, h * .68], [0, h]], 6), o.c || LO, x, y, z, { rx: 180, ...G, g: .1, ...o });
    // korpus z komorą (gardło)
    const O = [-11.3, 2.2, 11.3, 35, 3.4], H = [-8.6, 4.7, 8.6, 17.6];
    k.add(K, skrzynka([...rog3(O, -8.6, 2, -1), ...rog3(O, 7, 1.4, 1, 2), [7, H[0] - .5, H[1] - .4, H[2] + .5, H[3] + .5, 1.8], [6.5, ...H, 1.5], [5, ...H, 1.5]], 5, { d: 1 }), B, 0, 0, 0, { ...G, g: .2 });
    k.add(K, skrzynka([[5.1, ...H, 1.5], [-4, ...H, 1.5], [-5.4, H[0] + 1.6, H[1] + 1.4, H[2] - 1.6, H[3] - 1.4, 2]], 4, { g: 1 }), N, 0, 0, 0, { ...G, g: .35 }).add(K, ball(9, 8, 1.4, 14), '#1C1148', 0, 10.4, -5.2, g0).add(K, rbox(12, .6, 1, .28, 1), '#BFE8FF', 0, 17.3, 3.6, L);
    for (const [x, w, h] of [[-7, 2.2, 3], [-4.7, 2, 4], [-2.4, 1.9, 2.7], [0, 2.2, 3.6], [2.4, 1.9, 2.8], [4.7, 2, 4.2], [7, 2.2, 2.9]]) sopel(K, x, 17.8, 5.3, w, h);
    // półki z jedzeniem i pingwin
    for (const y of [11.6, 7.7]) { k.add(K, rbox(16.6, .5, 6.4, .2, 1), '#D9F4FF', 0, y, -.6, { mat: 'fur', g: 0 }); for (let i = 0; i < 4; i++) sopel(K, -6 + i * 4 + (y > 9 ? 0 : 1.2), y, 2.2, .8, 1.1 + i % 2 * .5); }
    { const m = MX(-5.6, 11.8, -.2, 0, 14), q = { in: m }; k.add(K, lathe([[0, 0], [1.15, .1], [1.35, 1], [1.15, 2.3], [.8, 3.1], [0, 3.5]], 13), '#1E2A3A', 0, 0, 0, { ...G, ...q, g: 0 }).add(K, ball(1.7, 2.4, .8, 9), W, 0, 1.2, .95, { ...G, ...q }).add(K, cyl(.02, .3, .7, 7), '#FF8A3D', 0, 2.25, 1.35, { rx: 90, ...G, ...q }); for (const s of [1, -1]) k.add(K, ball(.6, .7, .3, 7), W, s * .36, 2.65, .8, { ...G, ...q, g: 0 }).add(K, ball(.26, .34, .2, 5), '#1E1720', s * .32, 2.62, .96, { ...G, ...q }).add(K, ball(.7, .3, 1.1, 6), '#FF8A3D', s * .55, .12, .9, { ...G, ...q }).add(K, ball(.4, 1.6, .9, 6), '#1E2A3A', s * 1.35, 1.5, .1, { rz: s * 22, ...G, ...q }); }
    k.add(K, tri(3, 2.4, 2, .3, .2), '#FFD23A', 5, 11.9, 0, { ry: 24, ...G }); k.add(K, lathe([[1, 0], [1.05, 1.9], [.5, 2.6], [.5, 3], [0, 3]], 12), S, 1.2, 11.85, -1.4, G).add(K, cyl(.6, .6, .5, 10), R, 1.2, 15, -1.4, G);
    k.add(K, ball(4, 1.9, 1.2, 10), '#FF8A5C', -3.6, 8.9, 0, { ry: 18, ...G }).add(K, tri(1.6, 1.5, .4, .3, .1), '#FF8A5C', -5.4, 8.9, .6, { rz: -90, ry: 18, ...G }).add(K, ball(.5, .5, .3, 6), '#1E1720', -2.5, 9.2, .3, g0); k.add(K, ball(2.4, 2.3, 2.4, 9), '#4FB35A', 4.6, 9, -.4, G);
    // górne drzwi: twarz
    k.add(K, pudlo(-11.6, 18.9, 11.6, 34.8, 6.2, 9, 3.2, 1.2, 4), D, 0, 0, 0, { ...G, g: .16 });
    for (const s of [1, -1]) { worek(k, K, s * 4.7, 28.4, 9.3, 2.8, D, .62); oko(k, s, 2.8, { te: '#8A4FD0', wd: 8 }); powieka(k, s, 3.3, C, { rant: '#2F6FE0', brew: S, bg: 1.35, bl: 1.05, bk: 18 }); }
    { const P = [[1.5, 0], [1.45, .5], [1.6, .7], [1.4, 1.7], [1.5, 1.9], [1.2, 3], [1.28, 3.2], [.9, 4.4], [.95, 4.6], [.45, 6], [0, 6.6]]; k.add(K, lathe(P, 15), '#FF8A3D', 0, 25.2, 8.7, { rx: 80, ...G, g: .1 }); }
    // wąsy z sopli i szron pod nosem
    for (const s of [1, -1]) for (const [a, l, w, y] of [[24, 8, 2.6, 23.6], [44, 5.6, 2.3, 23.1], [68, 3.2, 1.9, 22.8]]) { const c = cos(a * RAD), q = sin(a * RAD); k.add(K, waz([[s * .7, y, 10], [s * (.7 + c * l * .4), y + .35 - q * l * .2, 10.7], [s * (.7 + c * l * .75), y - q * l * .5, 10.6], [s * (.7 + c * l), y - q * l * .72, 9.9]], [w * .36, w * .5, w * .36, .06], 8, 7, { k: [1, 0] }), a === 44 ? D : S, 0, 0, 0, { ...G, g: .06 }); }
    // śnieg na głowie, zwisające sople
    { const Z = [[-10, 3.4, 9], [-7.4, 1.4, 9.4], [0, 2.4, 9.3], [2, 1.2, 9.3], [7.6, 1.2, 9.4], [10, 3.8, 9]], q = [[-11.5, 3, 4], [-11.6, 1.6, -1], [-11.5, 2.8, -6], [11.5, 2.4, 3], [11.6, 3.4, -2], [11.5, 1.6, -6]], f = (x, y, z) => { let d = kostka(x, y - 35.5, z, 11.9, 1.5, 9.3, 1.5); for (const [a, l, c] of Z) d = zlej(d, kaps(x, y, z, [a, 35.2, c - .2], [a, 35.2 - l, c], 1.35, 1), .9); for (const [a, l, c] of q) d = zlej(d, kaps(x, y, z, [a, 35.2, c], [a, 35.2 - l, c], 1.35, .95), .9); return zlej(d, elips(x - 1, y - 36.2, z + 1, 9, 2.2, 6.6), 1.4); };
      k.add(K, bez(bryla(f, [-13.4, 30, -10.8], [13.4, 38.8, 11.2], 1.22), (x, y, z) => max(abs(x) - 11, y - 34.6, z - 8.6, -8.4 - z)), S, 0, 0, 0, { ...G, g: .12 }); for (const [x, z, h] of [[-8.7, 9.2, 2.6], [8.7, 9.2, 3], [-11.7, 1.6, 3.4], [11.7, .6, 3], [-11.7, -3.6, 2.4], [11.7, -4, 2.6]]) sopel(K, x, 34.6, z, 1.5, h, { c: D }); }
    // korona z kryształów
    k.add(K, loft([[36.9, 6.9, 5.4], [37.3, 7.3, 5.8], [38.5, 7.2, 5.7], [38.9, 6.8, 5.3], [37.8, 6.1, 4.6]], 22, { g: 0 }), D, 0, 0, 0, { ...G, g: 0 }).add(K, loft([[37.4, 6.3, 4.8], [38, 6.3, 4.8]], 18), '#8FDCFF', 0, 0, 0, L);
    for (let i = 0; i < 8; i++) { const a = i / 8 * PI * 2, h = i % 2 ? 3.4 : i ? 5 : 6, w = i % 2 ? 1.25 : 1.85; k.add(K, ostre(lathe([[w * .7, -1], [w, h * .25], [w * .95, h * .6], [0, h]], 6)), i % 2 ? '#BFE8FF' : '#8FE3FF', sin(a) * 6.7, 38.2, cos(a) * 5.2, { rx: cos(a) * 11, rz: -sin(a) * 11, ry: i * 23, ...(i % 2 ? L : G), g: i % 2 ? 0 : .06 }); }
    k.add(K, ostre(kam(1.3, 1.7, 6)), '#FF7AC8', 0, 38.1, 6.1, { s: [1, 1, .6], ...L });
    // tył: rurki skraplacza i sprężarka; nóżki w zaspie
    { const P = []; for (let i = 0; i < 7; i++) { const y = 31 - i * 3; P.push([i % 2 ? 7.5 : -7.5, y, -8.9], [i % 2 ? -7.5 : 7.5, y, -8.9]); } k.add(K, waz(P, .4, 70, 5, { t: .2 }), '#3B4256', 0, 0, 0, g0); for (const x of [-5, 0, 5]) k.add(K, box(.35, 22, .35), '#8FA2B5', x, 21.6, -9.2, M); k.add(K, rbox(14, 5.4, 2.6, 1, 1), '#2A2F3E', 0, 6, -9, G).add(K, ball(5, 4, 3, 10), '#3B4256', -2, 6.2, -10.2, G); }
    for (const s of [1, -1]) for (const z of [4.6, -5.6]) k.add(K, cyl(1.7, 2, 2.6, 12), C, s * 8, 1.3, z, G);
    { const Z = [[-10, 1, 3, 3.4, 1.7, 3], [-12.4, .5, -2, 2.2, 1.3, 3.2], [10.4, 1, 1.4, 3.2, 1.8, 3.4], [12.4, .4, -4, 2, 1.1, 2.6], [-6, .6, -9, 5, 1.6, 2.4], [5, .7, -9.6, 5.4, 1.8, 2.4], [0, .2, -3, 9, 1.2, 7]]; k.add(K, bryla((x, y, z) => czesc(Z.reduce((d, [a, b, c, p, q, r]) => zlej(d, elips(x - a, y - b, z - c, p, q, r), 1.2), 99), .02 - y, .3), [-15, -.3, -12.4], [14.8, 3.2, 6.6], 1.35), S, 0, 0, 0, { ...G, g: .14 }); }
    // uchwyty
    k.add(K, cap(.62, 5.6, 9), Y, 9.4, 23.6, 10.6, M); for (const y of [21.2, 26]) k.add(K, cyl(.45, .45, 2, 8), Y, 9.4, y, 9.8, { rx: 90, ...M });
    // dolne drzwi = szczęka (oś przy dolnej krawędzi)
    k.add('Szczeka', pudlo(-11.6, -.7, 11.6, 14.9, -1.2, 1.5, 3, 1.15, 4), D, 0, 0, 0, { ...G, g: .2 }).add('Szczeka', pudlo(-8.2, 1, 8.2, 13.4, -1.7, -.8, 1.8, .4, 3, 1), N, 0, 0, 0, { ...G, g: 0 });
    for (const [x, h, w] of [[-9, 1.7, 2], [-6.4, 2.3, 2.3], [-3.7, 1.7, 2], [-1.2, 2.2, 2.2], [1.3, 1.7, 2], [3.8, 2.3, 2.3], [6.4, 1.8, 2.1], [9, 2.2, 2.1]]) k.add('Szczeka', zab(w, h + .6, 7), LO, x, 14.4, .85, { ...G, g: .1 });
    k.add('Szczeka', waz([[0, 1.2, -2.1], [0, 5, -2.5], [0, 9, -2.4], [0, 12.4, -2.7]], [[.8, 3.3], [1, 4], [.95, 3.9], [.7, 2.7]], 12, 11, { B: [1, 0, 0] }), '#FF6FAE', 0, 0, 0, { mat: 'gloss', g: 0 }).add('Szczeka', waz([[0, 2, -3], [0, 6, -3.45], [0, 10.6, -3.35]], [.12, .2, .12], 8, 5), '#E2344A', 0, 0, 0, g0);
    { const o = { mat: 'gloss', g: 0 }; for (let i = 0; i < 3; i++) { const m = { in: MX(-1.4, 6.8, 1.55, 0, 0, i * 60) }; k.add('Szczeka', rbox(.75, 9, .5, .2, 1), S, 0, 0, 0, { ...o, ...m }); for (const s of [1, -1]) for (const a of [1, -1]) k.add('Szczeka', box(.6, 2.1, .4), S, a * .7, s * 3.1, 0, { rz: -a * s * 45, ...o, ...m }); } }
    k.add('Szczeka', cap(.62, 5.6, 9), Y, 9.4, 8, 3.1, M); for (const y of [5.6, 10.4]) k.add('Szczeka', cyl(.45, .45, 2, 8), Y, 9.4, y, 2.2, { rx: 90, ...M });
  }, { Korpus: ['', 0, 0, 0], OkoL: ['Korpus', 4.7, 28.7, 8.3], OkoP: ['Korpus', -4.7, 28.7, 8.3], PowiekaL: ['Korpus', 4.7, 29.8, 8.3], PowiekaP: ['Korpus', -4.7, 29.8, 8.3], Szczeka: ['Korpus', 0, 3.4, 7.9] }),
  /* ================ kosiarka: BOSS „MOWZILLA”, potworna kosiarka. Noze kręcą się na żuchwie jak język, koła stoją na podłodze (osobno od korpusu), Uchwyt trzęsie się z tyłu */
  kosiarka: () => n(k => {
    const O = '#FF6B35', C = '#B9312B', Z = '#FFD23A', N = '#2A2F3E', S = '#D7E3EE', T = '#FFF3DC', K = 'Korpus', g0 = { ...G, g: 0 };
    // maska: okrągła obudowa noży + grzbiet; spód to podniebienie, z przodu płomienie
    const f = (x, y, z) => { let d = elips(x, y - 10.8, z - 1.8, 11.3, 8.4, 10.9); d = zlej(d, kostka(x, y - 14, z + 4.6, 9, 5, 6.2, 3), 2.6); for (const s of [1, -1]) d = zlej(d, elips(x - s * 5.6, y - 17.4, z - 6.4, 3.8, 3.4, 4.2), 1.6); return czesc(d, 10.2 - y, 1); };
    strefy(k, K, bryla(f, [-12.6, 8.8, -12], [12.6, 22.4, 14.2], 1.4), [[(x, y, z) => max(y - 10.7, z - 11.2 - 2), '#8E1F2E'], [(x, y, z) => { const a = Math.atan2(abs(x), z - 1.8) / RAD, q = y - 13.6; return a - 66 - 40 * max(cos(q * .95), cos(q * .95) * .3) + max(0, abs(q + .4) - 3) * 30; }, Z]], O, { ...G, g: .16 });
    for (let i = 0; i < 9; i++) { const a = (i - 4) * 19; k.add(K, zab(i % 2 ? 2.2 : 3, i % 2 ? 2.8 : 4, 7), T, sin(a * RAD) * 9.7, 11, 1.8 + cos(a * RAD) * 9.5, { ry: a, rx: 180, ...G, g: .06 }); }
    // silnik: żeberka, wlot z klapkami, rozrusznik, rury jak w hot rodzie
    for (let i = 0; i < 4; i++) k.add(K, pudlo(-4.6 + (i % 2) * .35, 0, 4.6 - (i % 2) * .35, 6.6 - (i % 2) * .7, 0, .95, 2, .28, 2, 1), i % 2 ? N : S, 0, 18.4 + i * .95, .2, { rx: -90, ...(i % 2 ? G : M), g: 0 });
    k.add(K, pudlo(-3.4, 22, 3.4, 26.2, -5.6, 0, 1.3, .7, 3, 2), S, 0, 0, 0, M).add(K, pudlo(-2.7, 22.7, 2.7, 25.5, -.2, .12, .9, .1, 2, 1), I, 0, 0, 0, g0); for (const y of [23.4, 24.5]) k.add(K, rbox(5.2, .7, .5, .2, 1), R, 0, y + .1, .25, { rx: -24, ...G });
    for (const s of [1, -1]) for (let i = 0; i < 3; i++) { const z = -.7 - i * 2.2, q = i * .8; k.add(K, waz([[s * 3, 20.2, min(z, -1.4)], [s * 6.6, 20.4, z], [s * 8.6, 22.4, z - .6], [s * 9.6, 26 + q, z - 1.6]], [.85, .85, .85, 1.1], 7, 7, { k: [0, 0] }), S, 0, 0, 0, M).add(K, tor(1.1, .26, 11, 4), Z, s * 9.6, 26.1 + q, z - 1.65, { rx: 76, ...M }).add(K, cyl(1, 1, .1, 8), '#FF8A1E', s * 9.6, 26.05 + q, z - 1.65, { rx: -14, ...L }); }
    k.add(K, cyl(2.9, 3.1, 1.2, 18), N, 0, 26.4, -3, G).add(K, cyl(2.3, 2.6, .8, 16), Z, 0, 27.3, -3, M); for (let i = 0; i < 3; i++) k.add(K, box(3.6, .3, .6), N, 0, 27.65, -3, { ry: i * 60, ...g0 });
    // grzywka z trawy i stokrotka
    trawa(k, K, MX(0, 18.4, 6, 24), 6, 3.4, undefined, 4); trawa(k, K, MX(0, 19, 3.2, 8), 4, 3, undefined, 4); stokrotka(k, K, MX(1.4, 22, 7.2, 42, 12, -16), 1.5); k.add(K, waz([[.5, 18.4, 6.2], [.9, 20.2, 7], [1.3, 21.9, 7.1]], .22, 4, 5, { k: [0, 0] }), '#3C9A4C', 0, 0, 0, g0);
    // oczy = reflektory
    for (const s of [1, -1]) { k.add(K, lathe([[2.4, -2.6], [3.4, -.9], [3.75, .5], [3.6, 1], [3.1, .9]], 20), S, s * 5.6, 18.5, 9, { rx: 76, ...M }); oko(k, s, 3.1, { bialko: '#FFF3B0', sw: 1, te: '#FF7A2A', pion: 1.5, za: 27, wd: 8 }); powieka(k, s, 3.65, C, { rant: N, brew: N, d: -.6 }); }
    // worek na trawę i zawieszenie
    k.add(K, bez(bryla((x, y, z) => zlej(kostka(x, y - 12.8, z + 11.2, 7.6, 4.8, 3.4, 3), elips(x, y - 11, z + 12, 7.6, 4.4, 3.4), 2), [-9, 4.6, -16.8], [9, 19, -6], 1.7), (x, y, z) => -9 - z), N, 0, 0, 0, { ...G, g: .2 }); k.add(K, tor(3, .5, 20, 5), Z, 0, 12.2, -15.4, { rx: 4, ...G }); { const m = { in: MX(0, 11.8, -15.3, 4, 180) }; k.add(K, ball(2.6, 2.1, 1, 8), Z, 0, -.5, 0, { ...G, ...m }); for (const [x, y] of [[-1.45, .8], [-.5, 1.6], [.5, 1.6], [1.45, .8]]) k.add(K, ball(.9, 1.1, .8, 5), Z, x, y, 0, { ...G, ...m }); }
    trawa(k, K, MX(-3, 16.8, -11.4, -10, 0, 12), 4, 3.4, undefined, 4); trawa(k, K, MX(3, 17, -11, -10, 0, -12), 4, 3.2, undefined, 4);
    belka(k, K, [-9.4, 5.3, -6.4], [9.4, 5.3, -6.4], .55, .55, '#8FA2B5', M, 7); for (const s of [1, -1]) belka(k, K, [s * 9.7, 12.4, 3.6], [s * 10.6, 4, 6.4], .8, .75, S, M, 8), belka(k, K, [s * 8, 12, -5.4], [s * 8.8, 5.4, -6.4], .8, .7, S, M, 7);
    // koła
    for (const s of [1, -1]) { kolo(k, 'KolaP', s, s * 12.1, 4, 2.8); kolo(k, 'KolaT', s, s * 11.6, 5.4, 3.6, Z, 13); }
    // noże
    k.add('Noze', cyl(1.2, 1.4, 1, 12), Z, 0, 0, 0, M); for (let i = 0; i < 4; i++) { const m = { in: MX(0, 0, 0, 0, i * 90) }; k.add('Noze', waz([[.8, 0, 0], [2.4, 0, .4], [3.9, 0, .2], [5, 0, -.9]], [[.24, 1], [.26, 1.4], [.22, 1.1], [.08, .2]], 7, 6, { B: [0, 0, 1], k: [0, 0] }), S, 0, 0, 0, { ...m, ...M }).add('Noze', box(1.3, .2, .7), R, 2.6, .24, .35, { ...m, ...g0 }); }
    // żuchwa: łycha z zębami
    const j = (x, y, z) => { let d = elips(x, y + .3, z + .4, 10.5, 3.6, 10.4); d = czesc(d, y - .5, .7); d = wytnij(d, elips(x, y - 1.2, z + .4, 8.9, 2.4, 8.7), .5); return czesc(d, -.6 - z, .8); };
    strefy(k, 'Szczeka', bryla(j, [-11.4, -4.6, -1.4], [11.4, 1.4, 11.2], 1.4), [[(x, y, z) => max(-1.6 - y, elips(x, 0, z + .4, 9.65, 9, 9.45)), '#8E1F2E']], C, { ...G, g: .16 });
    for (let i = 0; i < 8; i++) { const a = (i - 3.5) * 19.5; k.add('Szczeka', zab(i % 2 ? 2.5 : 2, i % 2 ? 3 : 2.2, 7), T, sin(a * RAD) * 9.5, 0, -.4 + cos(a * RAD) * 9.4, { ry: a, ...G, g: .06 }); }
    trawa(k, 'Szczeka', MX(-5, .3, 7.8, 20), 4, 2.8); trawa(k, 'Szczeka', MX(7.6, .2, 4.8, 10, 0, -14), 3, 2.4);
    // uchwyt
    k.add('Uchwyt', waz([[-8.6, -2.6, 1.6], [-8.8, 4, -.6], [-8.4, 13, -3.2], [-7.4, 19.4, -5], [-4, 21.4, -5.5], [4, 21.4, -5.5], [7.4, 19.4, -5], [8.4, 13, -3.2], [8.8, 4, -.6], [8.6, -2.6, 1.6]], .85, 30, 7), S, 0, 0, 0, M).add('Uchwyt', waz([[-8.6, 10.4, -2.5], [0, 11, -2.8], [8.6, 10.4, -2.5]], .55, 6, 6, { k: [0, 0] }), S, 0, 0, 0, M);
    k.add('Uchwyt', waz([[-5.4, 20.95, -5.4], [-2.6, 21.45, -5.5], [2.6, 21.45, -5.5], [5.4, 20.95, -5.4]], 1.35, 8, 8), N, 0, 0, 0, g0).add('Uchwyt', waz([[-7.7, 17, -3.1], [-5, 19, -2.9], [5, 19, -2.9], [7.7, 17, -3.1]], .5, 12, 5), R, 0, 0, 0, G); for (const s of [1, -1]) k.add('Uchwyt', ball(2, 2, 1.6, 8), Z, s * 8.55, 10.4, -2.4, G).add('Uchwyt', cyl(1.35, 1.35, 1.4, 11), N, s * 8.7, 0, .7, { rz: 90, ...G });
    k.add('Uchwyt', waz([[8.7, 9, -1.8], [6.6, 6, 0], [4.6, 7.6, 1.2], [2.4, 11.6, 1.8]], .28, 8, 5, { k: [0, 0] }), I, 0, 0, 0, g0);
  }, { Korpus: ['', 0, 0, 0], OkoL: ['Korpus', 5.6, 18.9, 10], OkoP: ['Korpus', -5.6, 18.9, 10], PowiekaL: ['Korpus', 5.6, 20, 10], PowiekaP: ['Korpus', -5.6, 20, 10], Szczeka: ['Korpus', 0, 9, 2.2], Noze: ['Szczeka', 0, .6, 2.9], KolaP: ['', 0, 4, 6.4], KolaT: ['', 0, 5.4, -6.4], Uchwyt: ['Korpus', 0, 15.2, -8.6] }),
  /* ================ pies: BOSS „GOOD BOY”, ogromny psiak za płotkiem. Obroża z kością jeździ z głową, Jezyk zwisa z kącika pyska, Ogon merda za plecami */
  pies: () => n(k => {
    const F = '#D79A5C', C = '#FFF3DC', B = '#7A4A2A', T = '#FFF3DC', N = '#241A2C', K = 'Korpus', g0 = { ...G, g: 0 }, q = { mat: 'fur', g: .16 }, ga = { mat: 'gloss', g: .1 };
    // tułów z łapami przerzuconymi przez płot
    const f = (x, y, z) => { const a = abs(x); let d = elips(x, y - 9.6, z + 2.2, 8, 9.6, 6.4); d = zlej(d, elips(a - 6, y - 5, z + 6.4, 4.2, 5.4, 5.4), 2); d = zlej(d, elips(a - 7.4, y - 1.2, z + 1.4, 2.6, 1.6, 3.4), 1); d = zlej(d, kaps(a, y, z, [6.2, 13, -.4], [9, 13.4, 8.4], 3.1, 2.5), 2.4); return czesc(d, .02 - y, .4); };
    strefy(k, K, bryla(f, [-13.6, -.4, -12.8], [13.6, 20.4, 11.6], 1.85), [[(x, y, z) => elips(x, y - 11.4, z - 3.4, 4.8, 9, 4.6), C], [(x, y, z) => elips(x + 3, y - 11.6, z + 8.4, 6.4, 5.4, 4.6), B]], F, q);
    for (const s of [1, -1]) { k.add(K, ball(6.6, 4.6, 6.2, 10), C, s * 9.2, 12.4, 10.2, { rx: 12, ...q }); for (const a of [-1, 0, 1]) k.add(K, ball(2.5, 2.9, 2.6, 6), C, s * 9.2 + a * 2, a ? 11.2 : 11, a ? 12.5 : 13, { ...q, g: .2 }).add(K, zab(.9, 1.2, 5), N, s * 9.2 + a * 2.05, a ? 10.2 : 10, a ? 13.3 : 13.8, { rx: 152, ...g0 }); }
    // płotek z tabliczką „zakaz kotów”
    for (let i = -3; i <= 3; i++) k.add(K, slab(roundPoly([[-1.7, 0], [1.7, 0], [1.7, 8.2], [0, 10.4], [-1.7, 8.2]], .7), 1.1, .1, 1), '#FFFDF6', i * 4.25, 0, 9.5, { rz: (i * 37 % 5 - 2) * .7, ...G, g: .14 }); for (const y of [2.8, 6.8]) k.add(K, rbox(28.6, 1.5, .8, .3, 1), '#EAF7FF', 0, y, 8.6, ga);
    { const m = { in: MX(0, 5.1, 10.35, -4, 0, -5) }; k.add(K, pudlo(-3.7, -3, 3.7, 3, -.3, .3, 1, .2, 3, 1), '#FFD23A', 0, 0, 0, { ...G, ...m, g: 0 }).add(K, ball(2.7, 2.2, .3, 8), N, 0, -.25, .32, { ...m, ...g0 }).add(K, tor(2.35, .36, 20, 5), R, 0, 0, .42, { ...m, ...g0 }).add(K, box(4.4, .62, .3), R, 0, 0, .5, { rz: -42, ...m, ...g0 }); for (const s of [1, -1]) k.add(K, tri(1.1, 1.3, .24, .2, .05), N, s * .85, .55, .32, { rz: -s * 16, ...m, ...g0 }); }
    for (const [x, z] of [[-12.4, 10.8], [-7, 11], [6.6, 11], [12.6, 10.6]]) trawa(k, K, MX(x, 0, z, 6), 5, 2.8, undefined, 4); stokrotka(k, K, MX(8.6, 2.6, 11.6, 50, -10), 1.1); stokrotka(k, K, MX(-9.8, 2.9, 11.5, 46, 14), 1.2, '#FF7AC8'); for (const [x, y] of [[8.6, 2.5], [-9.8, 2.8]]) k.add(K, waz([[x + .3, -.1, 10.9], [x - .1, y * .5, 11], [x, y, 11.5]], .2, 4, 5, { k: [0, 0] }), '#3C9A4C', 0, 0, 0, g0);
    // głowa: czaszka, pysk z fałdami, policzki, szyja schowana w tułowiu
    const h = (x, y, z) => { const a = abs(x); let d = elips(x, y - 9.4, z - .8, 8.3, 7.4, 7.2); d = zlej(d, elips(a - 5.8, y - 6.4, z - 2.4, 3, 3.6, 3.8), 2); d = zlej(d, elips(x, y - 7, z - 8.4, 5, 3.6, 5.8), 2.2); d = zlej(d, elips(a - 2.9, y - 5, z - 9.8, 3.3, 3.3, 4.3), 1); d = zlej(d, elips(a - 3.7, y - 14.4, z - 5.2, 2.9, 1.7, 2.2), 1.2); d = zlej(d, kaps(x, y, z, [0, 5, -.6], [0, -5, -2.4], 5, 4.9), 2); return wytnij(d, kostka(x, y - .4, z - 8.6, 4.4, 3.2, 7, 1.2), .7); };
    const wn = (x, y, z) => max(y - 3.75, 2.2 - z, abs(x) - 4.25, -.6 - y);
    strefy(k, 'Glowa', bryla(h, [-9.6, -10.4, -8], [9.6, 17.6, 15.6], 1.4), [[wn, '#8E1F2E', ga], [(x, y, z) => min(elips(x, y - 5.6, z - 10.4, 7.2, 5.5, 7), max(abs(x) - 1.25 - max(0, y - 14) * .16, 9 - y, -z), max(elips(x, y + 3, z - 3, 4.4, 9, 5), y - 4)), C], [(x, y, z) => elips(x - 4.6, y - 11.8, z - 6, 4.4, 5, 5), B]], F, q);
    k.add('Glowa', ball(4.8, 3.4, 3.2, 12), N, 0, 9.3, 13.9, { rx: -14, ...g0 }).add('Glowa', kulka(1.5, .7, .5), '#FFFFFF', -.6, 10.55, 14.75, { rx: -40, ...L }); for (const s of [1, -1]) k.add('Glowa', kulka(.9, .7, .5), '#08060C', s * 1.1, 8.7, 15.2, g0);
    k.add('Glowa', zab(1.8, 3.3, 8), T, -3.5, 4.4, 12.2, { rx: 180, ...G, g: .06 }); for (const x of [-1.95, -.7]) k.add('Glowa', zab(1.15, 1.5, 6), T, x, 3.9, 13.3, { rx: 180, ...G, g: 0 });
    // obroża z plakietką w kształcie kości: widać ją pod brodą
    k.add('Glowa', tor(5.5, 1, 24, 7), '#E2344A', 0, -.9, -1.5, { rx: 81, ...g0 }); { const m = { in: MX(-1, -3.75, 4.72, 4, 0, 5) }; k.add('Glowa', tor(.85, .26, 11, 5), '#D7E3EE', 0, .3, 0, { ...m, ry: 90, ...M }).add('Glowa', tor(1.2, .29, 12, 5), '#D7E3EE', 0, 1.85, -.45, { ...m, rx: -8, ...M }).add('Glowa', rbox(3.6, 1.9, 1.1, .4, 1), Y, 0, -1.65, 0, { ...m, ...M }); for (const s of [1, -1]) for (const y of [.8, -.8]) k.add('Glowa', ball(2.2, 2.2, 1.3, 7), Y, s * 2.1, -1.65 + y, 0, { ...m, ...M }); k.add('Glowa', ball(.95, .75, .3, 6), '#8C5A33', 0, -1.9, .62, { ...m, ...M }); for (const [x, y] of [[-.55, -1.3], [0, -1.05], [.55, -1.3]]) k.add('Glowa', kulka(.38, .45, .3), '#8C5A33', x, y, .6, { ...m, ...M }); }
    // oczy: jedno wielkie i zdziwione, drugie mniejsze i groźne
    for (const [s, r] of [[1, 3.1], [-1, 2.6]]) { oko(k, s, r, { te: '', za: 34, zez: s > 0 ? -4 : 9, wd: s > 0 ? 8 : 14 }); powieka(k, s, r + .5, s > 0 ? '#8C5A33' : '#C98A4B', { mat: 'fur', d: s > 0 ? -.1 : -.55, brew: s > 0 ? '#5B3A1E' : B, bk: s > 0 ? -7 : 15, bg: .95, tilt: s > 0 ? 20 : 13 }); }
    // żuchwa, język z kącika pyska
    const j = (x, y, z) => { let d = elips(x, y + .6, z - 4.2, 4.1, 2.4, 6.4); d = czesc(d, y - .3, .6); return wytnij(d, elips(x, y - .7, z - 4.4, 3.1, 1.7, 5.2), .4); };
    strefy(k, 'Szczeka', bryla(j, [-4.8, -3.6, -3], [4.8, .9, 11.4], 1.1), [[(x, y, z) => max(-1.35 - y, elips(x, 0, z - 4.3, 3.65, 9, 5.8)), '#8E1F2E', ga]], C, { ...q, g: .22 });
    k.add('Szczeka', zab(1.6, 2.9, 8), T, -2.9, -.3, 8, { rz: 5, ...G, g: .06 }); for (const x of [-1.8, -.6]) k.add('Szczeka', zab(1.05, 1.3, 6), T, x, -.1, 9.9 + x * .3, { ...G, g: 0 });
    k.add('Szczeka', waz([[0, -.6, .6], [.3, 0, 3.4], [1.5, .35, 6.4], [2.6, .3, 8.7]], [[.6, 1.9], [.75, 2.3], [.75, 2.3], [.7, 2.2]], 7, 9, { B: [1, 0, -.35] }), '#FF7A8C', 0, 0, 0, { mat: 'fur', g: 0 });
    k.add('Jezyk', waz([[0, 0, -.5], [.35, .1, 1.1], [.9, -1.3, 2.1], [1.3, -4.6, 2.3], [1.35, -7, 2.25], [1.3, -8.3, 2.15]], [[.7, 2.2], [.75, 2.3], [.75, 2.6], [.7, 2.8], [.6, 2.4], [.45, 1.2]], 13, 9, { B: [1, 0, -.2] }), '#FF7A8C', 0, 0, 0, { mat: 'fur', g: .06 }).add('Jezyk', waz([[.1, .72, 0], [.45, .74, 1.3], [1.05, -1.1, 2.85], [1.45, -5.2, 2.98]], [.1, .16, .16, .08], 8, 5), '#E2344A', 0, 0, 0, g0);
    // uszy: miękkie, opadające, szeroką stroną do przodu; ogon
    for (const s of [1, -1]) k.add(s > 0 ? 'UchoL' : 'UchoP', waz([[-s * 1.6, -1, 0], [s * 1, 1.3, .1], [s * 3.2, -.2, .6], [s * 4.3, -4.6, 1.3], [s * 4.2, -8.2, 1.8], [s * 3.9, -10.3, 2]], [[1.1, 1.5], [1.25, 2.1], [1.15, 2.6], [1.15, 3.2], [1.05, 2.8], [.7, 1.1]], 13, 10, { B: [s * .62, 0, -.78] }), B, 0, 0, 0, { mat: 'fur', g: .22 });
    strefy(k, 'Ogon', waz([[-1.2, -2.2, 1.6], [3.4, 1.8, -.6], [7.6, 7, -1.2], [9.8, 14.6, -.6], [9.2, 22, .4], [11.2, 27.4, .6]], [2.1, 2.2, 2.1, 2, 1.9, .5], 18, 9), [[(x, y) => 20.6 - y + x * .12, C]], F, q);
  }, { Korpus: ['', 0, 0, 0], Glowa: ['Korpus', 0, 18, .6], OkoL: ['Glowa', 3.9, 12.6, 6.2], OkoP: ['Glowa', -3.7, 12.3, 6.4], PowiekaL: ['Glowa', 3.9, 13.7, 6.2], PowiekaP: ['Glowa', -3.7, 13.4, 6.4], Szczeka: ['Glowa', 0, 3.3, 3.2], Jezyk: ['Szczeka', 2.6, .3, 8.7], UchoL: ['Glowa', 6.6, 14.6, -.4], UchoP: ['Glowa', -6.6, 14.6, -.4], Ogon: ['Korpus', 5, 6.6, -9.4] }),
  /* ================ transporter: BOSS „THE CARRIER”, plastikowy transporter z oczami. Szczeka = kratka z zawiasem na dole, za nią ciemność, kłęby futra i świecące oczy */
  transporter: () => n(k => {
    const V = '#8A4FD0', D = '#4A46A8', S = '#D7E3EE', N = '#241A2C', T = '#FFF3DC', C = '#1C1148', K = 'Korpus', g0 = { ...G, g: 0 };
    // skorupa: jasny dół, fioletowa góra z kopułami oczu; komora wycięta od frontu
    const kom = (x, y, z) => { const r = 4.6, p = abs(x) - 8 + r, w = y - 10.7, q = (w > 0 ? w : -w) - 7 + r; return max(hypot(max(p, 0), max(q, 0)) + min(max(p, q), 0) - r, -8.2 - z); };
    const f = (x, y, z) => { const a = abs(x); let d = kostka(x, y - 13, z + 1.2, 12.6, 12, 10.6, 4.6); d = zlej(d, elips(x, y - 22, z + 1.6, 11, 6.2, 9), 2.4); d = zlej(d, elips(a - 5.6, y - 22.6, z - 5.4, 4.2, 4.2, 4.2), 1.8); return wytnij(d, kom(x, y, z), .9); };
    strefy(k, K, bryla(f, [-13.4, .2, -12.6], [13.4, 29, 10.6], 1.84), [[(x, y, z) => max(kom(x, y, z) - .5, z - 8.6, y - 4.6), D, { g: 0 }], [(x, y, z) => max(kom(x, y, z) - .5, z - 8.6), C, { g: .3 }], [(x, y) => y - 13.2, S]], V, { ...G, g: .16 });
    // rant łączący połówki, zatrzaski
    { const P = obwod(12.75, 10.75, 4.8, 13.2), t0 = 8.7 / 79; k.add(K, waz(krzywa(P, 34, t0, 1 - t0).map(([x, y, z]) => [x, y, z - 1.2]), [[.62, .8]], 40, 5, { B: [0, 1, 0], kr: 2 }), D, 0, 0, 0, g0); }
    for (const s of [1, -1]) for (const z of [3.6, -6.2]) k.add(K, rbox(1.4, 4.6, 3, .5, 1), Y, s * 13.35, 13.6, z, G).add(K, cyl(.42, .42, 3.2, 7), '#FFF3DC', s * 13.85, 12.3, z, { rx: 90, ...G });
    // otwory wentylacyjne z wystającym futrem
    for (const s of [1, -1]) for (let i = 0; i < 4; i++) k.add(K, szpara(1.2, 4.9), N, s * 12.5, 18, -6.2 + i * 2.7, { ry: s * 90, ...g0 });
    for (let i = 0; i < 5; i++) k.add(K, szpara(1.3, 5.6), N, -5.6 + i * 2.8, 18.6, -11.7, { ry: 180, ...g0 }); for (const [x, y, z, c] of [[12.6, 17.2, -3.5, '#F28A2E'], [-12.6, 18.6, -.8, '#867D92'], [12.6, 19.2, 1.9, '#867D92']]) klab(k, K, MX(x, y, z), 1.25, c, x + z);
    { const m = { in: MX(0, 7, -11.7, 0, 180) }; k.add(K, ball(3.8, 3, .7, 7), '#FF7AC8', 0, -.7, 0, { ...G, ...m }); for (const [x, y] of [[-2, 1.2], [-.7, 2.3], [.7, 2.3], [2, 1.2]]) k.add(K, kulka(1.35, 1.65, .8), '#FF7AC8', x, y, 0, { ...G, ...m }); }
    for (const s of [1, -1]) { const m = { in: MX(s * 12.45, 7, -1.6, 0, s * 90) }; k.add(K, ball(3.4, 2.7, .7, 7), '#FF7AC8', 0, -.7, 0, { ...G, ...m }); for (const [x, y] of [[-1.8, 1], [-.65, 2], [.65, 2], [1.8, 1]]) k.add(K, kulka(1.2, 1.45, .8), '#FF7AC8', x, y, 0, { ...G, ...m }); }
    for (const s of [1, -1]) for (const z of [5.6, -8]) k.add(K, cyl(1.8, 2.1, 1.6, 12), N, s * 8.4, .8, z, G); for (const s of [1, -1]) k.add(K, rbox(1.4, 1.9, 2.6, .5, 1), N, s * 8.8, 3.2, 9.5, G);
    // w środku: przerażone koty w ciemności, kłęby futra
    for (const [x, y, z, q, c, ry] of [[-3.6, 9.4, -4.4, 1.15, '#FFE36B', 8], [3.7, 7.9, -3.6, 1, '#46E07A', -10], [.8, 13.4, -6, .85, '#FFE36B', 0]]) { const m = { in: MX(x, y, z, 0, ry).multiply(new THREE.Matrix4().makeScale(q, q, q)) };
      k.add(K, ball(5, 4.2, 3, 8), '#33307A', 0, 0, 0, { ...G, ...m, g: .3 }).add(K, ball(4.4 * q, y - 4, 3.4, 7), '#33307A', x, y * .5 + 1.4, z - .7, { ...G, g: .45 }); for (const s of [1, -1]) k.add(K, zab(1.9, 2.4, 5), '#33307A', s * 1.6, 1.4, 0, { rz: -s * 18, ...m, ...g0 }).add(K, ball(1.75, 1.9, .5, 8), c, s * 1.12, .15, 1.35, { ...L, ...m }).add(K, kulka(.42, 1.4, .3), '#1E1720', s * 1.05, .15, 1.6, { ...g0, ...m }); }
    klab(k, K, MX(-5.4, 5, 3.4), 1.7, '#F28A2E', 1); klab(k, K, MX(5.8, 4.8, 1.4), 1.5, '#B4ABBE', 3); klab(k, K, MX(-.6, 4.9, .4), 1.8, '#FFFDF6', 5);
    // kły nad wejściem, oczy
    for (const [x, w, h] of [[-6.1, 1.9, 2.2], [-3.8, 2.5, 3.8], [-1.25, 1.9, 2.3], [1.25, 1.9, 2.3], [3.8, 2.5, 3.8], [6.1, 1.9, 2.2]]) k.add(K, zab(w, h, 8), T, x, abs(x) > 6 ? 17.2 : 18, 7.9, { rx: 176, ...G, g: .08 });
    for (const s of [1, -1]) { worek(k, K, s * 5.6, 22.6, 8.3, 3.1, V, .7); oko(k, s, 3.1, { te: '#46E07A', pion: 1.7, za: 30, ta: 42, wd: 8 }); powieka(k, s, 3.6, D, { rant: '#3E2A92', brew: N, bk: 18, bg: 1.1 }); }
    // kratka: rama, pręty, zęby, język z kraciastego kocyka
    { const A = [-9.2, -.5, 9.2, 14.6, 4.8], B = [-7.6, 1.1, 7.6, 13, 3.4], g = (z, d) => [z, B[0] + d, B[1] + d, B[2] - d, B[3] - d, B[4]]; k.add('Szczeka', skrzynka([g(-.55, -.25), ...rog3(A, -.55, .5, -1, 2), ...rog3(A, .75, .6, 1, 2), g(.75, -.25), g(.5, 0), g(-.35, 0), g(-.55, -.25)], 4), S, 0, 0, 0, { ...M, g: .06 }); }
    for (const x of [-5, -2.5, 0, 2.5, 5]) k.add('Szczeka', cyl(.4, .4, 13, 7), S, x, 7.05, .1, M); for (const y of [4.6, 9.4]) k.add('Szczeka', cyl(.36, .36, 16, 7), S, 0, y, .65, { rz: 90, ...M });
    for (const [x, w, h] of [[-5, 1.9, 2.2], [-2.5, 2.2, 2.9], [0, 1.8, 2.1], [2.5, 2.2, 2.9], [5, 1.9, 2.2]]) k.add('Szczeka', zab(w, h, 8), T, x, 14, .1, { ...G, g: .06 });
    k.add('Szczeka', pudlo(6.2, 6, 9.8, 9.6, .5, 1.9, 1, .4, 3, 2), Y, 0, 0, 0, M).add('Szczeka', rbox(.8, 2.4, .7, .3, 1), N, 8, 7.8, 2, { rz: 24, ...G }); for (const s of [1, -1]) k.add('Szczeka', cyl(.75, .75, 2.6, 10), N, s * 7, -.1, -.1, { rz: 90, ...G });
    strefy(k, 'Szczeka', waz([[0, -.1, -.45], [0, 2.4, -1.8], [0, 5.6, -1.5], [0, 8.6, -2.1]], [[.45, 3.9], [.5, 4.6], [.5, 4.7], [.45, 4]], 9, 12, { B: [1, 0, 0], kr: 2 }), [[(x, y) => abs(abs(x) - 2.3) - .34, '#FFD23A'], [(x, y) => abs(((y + .6) % 2.9) - 1.45) - .36, '#FFFDF6']], '#E2344A', { ...G, g: .06 });
    // uchwyt z przywieszką
    k.add('Uchwyt', waz([[-6.6, -1.6, 0], [-6.4, 1.8, 0], [-4.4, 4, 0], [0, 4.5, 0], [4.4, 4, 0], [6.4, 1.8, 0], [6.6, -1.6, 0]], [[1.05, 1.5]], 18, 8, { B: [0, 0, 1] }), N, 0, 0, 0, { ...G, g: .1 }).add('Uchwyt', waz([[-3.4, 4.35, 0], [0, 4.55, 0], [3.4, 4.35, 0]], [[1.4, 1.85]], 6, 9, { B: [0, 0, 1] }), Y, 0, 0, 0, { ...G, g: 0 });
    { const m = { in: MX(2.6, 2.9, 0, 0, 0, -7).multiply(new THREE.Matrix4().makeScale(.8, .8, .8)) }; k.add('Uchwyt', tor(1.35, .24, 14, 5), S, 0, .5, 0, { ...m, ry: 80, ...M }).add('Uchwyt', slab(roundPoly([[-1.7, -4.6], [1.7, -4.6], [1.7, -1.4], [.7, -.3], [-.7, -.3], [-1.7, -1.4]], .4), .5, .1, 3), '#FFFDF6', 0, 0, 0, { ...m, ...G, g: 0 }).add('Uchwyt', ball(1.7, 1.35, .3, 7), R, 0, -3.3, .22, { ...m, ...g0 }); for (const [x, y] of [[-.85, -2.45], [0, -2.1], [.85, -2.45]]) k.add('Uchwyt', kulka(.62, .75, .3), R, x, y, .22, { ...m, ...g0 }); }
  }, { Korpus: ['', 0, 0, 0], OkoL: ['Korpus', 5.6, 23, 7.6], OkoP: ['Korpus', -5.6, 23, 7.6], PowiekaL: ['Korpus', 5.6, 24.1, 7.6], PowiekaP: ['Korpus', -5.6, 24.1, 7.6], Szczeka: ['Korpus', 0, 3.4, 10.2], Uchwyt: ['Korpus', 0, 28, -1.6] }),
  /* ================ rekawica: OSTATNI BOSS „THE VET”, gumowa rękawica z paszczą, wyrasta z torby lekarskiej. Palce zginają się w kłykciach (oś X), Kciuk ściska Strzykawka */
  rekawica: () => n(k => {
    const B = '#46B4FF', D = '#2F6FE0', BR = '#8C5A33', CB = '#5B3320', T = '#FFF3DC', N = '#241A2C', S = '#D7E3EE', K = 'Korpus', H = 'Glowa', g0 = { ...G, g: 0 };
    // torba: pękata, z ciemnym wnętrzem i złotą ramą
    const f = (x, y, z) => { const p = 1 + (y - 6) * .016; let d = kostka(x * p, y - 5.9, z * p, 11.7, 5.9, 7, 2.8); d = zlej(d, elips(x, y - 4.6, z, 12.4, 4.6, 8), 1.4); return wytnij(d, kostka(x, y - 12, z, 8.9, 6, 4.9, 2.4), .5); };
    strefy(k, K, bryla(f, [-13.4, -.6, -9.2], [13.4, 13, 9.2], 1.9), [[(x, y, z) => max(kostka(x, y - 12, z, 9.3, 6.4, 5.3, 2.4), y - 11.3), '#A31D38', { g: .45 }], [(x, y, z) => min(hypot(abs(x) - 12.6, y + .4, abs(z) - 7.6) - 5.2), CB]], BR, { ...G, g: .2 });
    { const P = obwod(9.9, 5.9, 3, 11.9); k.add(K, waz(krzywa(P, 32), .72, 36, 6, { k: [0, 0] }), Y, 0, 0, 0, M); }
    for (const s of [1, -1]) { k.add(K, rbox(2.3, 9.8, .9, .35, 1), CB, s * 7.6, 6.4, 7.35, { rx: -5, ...G }).add(K, pudlo(-1.7, -1.3, 1.7, 1.3, -.3, .3, .6, .2, 2, 1), Y, s * 7.6, 5.4, 8.15, { rx: -5, ...M }).add(K, box(2, 1.2, .3), CB, s * 7.6, 5.4, 8.4, { rx: -5, ...g0 }).add(K, rbox(.4, 1.7, .4, .15, 1), Y, s * 7.6, 5.4, 8.55, { rx: -5, ...M }); for (const z of [5, -5]) k.add(K, cyl(.9, 1, .8, 9), Y, s * 8.6, .1, z, M); }
    // zapięcie i biała plakietka z łapką
    k.add(K, rbox(4.4, 2.5, 1.5, .5, 2), Y, 0, 11.5, 6.6, M).add(K, ball(1.9, 1.9, 1.5, 11), R, 0, 11.5, 7.5, G);
    { const m = { in: MX(0, 5.6, 7.45, -3) }; k.add(K, lathe([[3.75, 0], [3.8, .35], [3.4, .7], [0, .75]], 26), '#FFFDF6', 0, 0, 0, { rx: 90, ...G, ...m, g: 0 }).add(K, tor(3.55, .3, 26, 6), Y, 0, 0, .45, { ...M, ...m }).add(K, ball(3.3, 2.7, .8, 10), '#FF4F93', 0, -.75, .75, { ...m, ...g0 }); for (const [x, y] of [[-1.75, .9], [-.62, 1.8], [.62, 1.8], [1.75, .9]]) k.add(K, kulka(1.2, 1.5, .8, 8), '#FF4F93', x, y, .75, { ...m, ...g0 }); }
    // uszy torby: z tyłu stoi, z przodu opada na boki; stetoskop przewieszony przez brzeg
    k.add(K, waz([[-5.6, 11.6, -6.4], [-5.4, 15.4, -8], [-2.8, 17.8, -8.8], [2.8, 17.8, -8.8], [5.4, 15.4, -8], [5.6, 11.6, -6.4]], [[.75, 1]], 20, 7, { B: [0, .4, .9] }), CB, 0, 0, 0, { ...G, g: 0 });
    k.add(K, waz([[-4, 9.4, 1.4], [-7.4, 12.9, 2.6], [-11, 12, 3.6], [-13.3, 8.6, 4.6], [-12.6, 4.6, 7.4], [-9.4, 3, 9.6], [-6.4, 2.2, 10.4]], .5, 24, 6, { k: [0, 1] }), N, 0, 0, 0, g0); { const m = { in: MX(-5, 1.9, 10.7, -20, -14, 12) }; k.add(K, lathe([[0, -.5], [1.5, -.5], [1.9, -.1], [1.9, .3], [1.4, .55], [0, .6]], 18), S, 0, 0, 0, { rx: 90, ...m, ...M }).add(K, ball(2.4, 2.4, .4, 10), '#FF7AC8', 0, 0, .6, { ...m, ...g0 }); }
    for (const s of [1, -1]) k.add(K, waz([[7 + s * .6, 9.6, 1], [9 + s * .9, 13, 2.4], [12.2 + s * .4, 12.4, 2 + s * 1.6], [13.4, 9, 1 + s * 2.4], [13.2, 6.4, .8 + s * 3]], .4, 16, 6, { k: [0, 1] }), S, 0, 0, 0, M).add(K, ball(1.2, 1.4, 1.2, 8), N, 13.2, 5.9, .8 + s * 3.05, G);
    // dłoń: nadgarstek z rękawem, wywinięty mankiet, pękata poduszka z wyciętą paszczą
    const dl = (x, y, z) => { let d = kostka(x, y - 10.9, z, 7.7, 5.5, 4.1, 3.9); d = zlej(d, elips(x, y - 12, z - .6, 7.2, 4.6, 4.5), 1.2); d = zlej(d, elips(x - 6.4, y - 8.8, z - .4, 3, 3.4, 3), 1.6); d = zlej(d, kaps(x, y, z, [0, 3, -1.4], [0, 7, -.8], 3.5, 4), 2.2); return wytnij(d, kostka(x, y - 5.4, z - 5.8, 6.5, 3.5, 6.2, 1.4), .7); };
    const pas = (x, y, z) => max(y - 8.75, .2 - z, abs(x) - 6.3, 4.9 - y);
    strefy(k, H, bryla(dl, [-9, -.4, -5.6], [10.4, 17.2, 6.2], 1.28), [[pas, '#8E1F2E', { g: .2 }]], B, { ...G, g: .16 });
    k.add(H, lathe([[0, -11.6], [2.5, -11.6], [3.2, -11], [3.4, -9.8], [3.5, 1.6]], 18), '#FFFDF6', 0, 0, -1.4, { mat: 'fur', g: .3 }).add(H, tor(4.1, 1.05, 26, 9), D, 0, 1.6, -1.4, { rx: 90, ...G, g: .1 }).add(H, tor(3.95, .5, 26, 6), B, 0, 2.8, -1.4, { rx: 90, ...G, g: 0 });
    for (const [x, w, h] of [[-5.2, 1.8, 2], [-3.2, 2.2, 3.1], [-1.05, 1.8, 2], [1.05, 1.8, 2], [3.2, 2.2, 3.1], [5.2, 1.8, 2]]) k.add(H, zab(w, h, 8), T, x, 9.1, 4.1 - x * x * .055, { rx: 178, rz: 0, ...G, g: .06 });
    for (const s of [1, -1]) { worek(k, H, s * 3.3, 12.2, 4.3, 2.6, B, .6); oko(k, s, 2.6, { te: '#FFC636', za: 20, ta: 40, wd: 8 }); powieka(k, s, 3.1, D, { rant: '#3E2A92', brew: N, bk: 17, bg: 1.05 }); }
    // żuchwa: łycha z językiem
    const j = (x, y, z) => { let d = elips(x, y + .2, z - 1.1, 6.8, 4.1, 5.5); d = czesc(d, y - .4, .7); d = wytnij(d, elips(x, y - 1, z - 1.1, 5.4, 2.9, 4.3), .5); return czesc(d, -3 - z, .8); };
    strefy(k, 'Szczeka', bryla(j, [-7.8, -5, -3.8], [7.8, 1.2, 7.6], 1.2), [[(x, y, z) => max(-2.6 - y, elips(x, 0, z - 1.1, 6.1, 9, 4.9)), '#8E1F2E', { g: .1 }]], B, { ...G, g: .2 });
    for (let i = 0; i < 6; i++) { const a = (i - 2.5) * 26; k.add('Szczeka', zab(i % 2 ? 1.9 : 1.6, i % 2 ? 2.2 : 1.7, 8), T, sin(a * RAD) * 6.05, -.1, 1.1 + cos(a * RAD) * 4.75, { ...G, g: .06 }); }
    k.add('Szczeka', waz([[0, -1.6, -1.6], [0, -.7, 1.4], [0, .2, 3.6], [0, .1, 5.4]], [[.7, 2.4], [.95, 2.9], [.9, 2.7], [.6, 1.9]], 9, 11, { B: [1, 0, 0] }), '#FF6FAE', 0, 0, 0, { ...G, g: .06 }).add('Szczeka', waz([[0, -.2, 0], [0, .85, 2.4], [0, 1.05, 4.2]], [.1, .16, .08], 6, 5), '#E2344A', 0, 0, 0, g0);
    // cztery palce (razem): nasady to kule na osi kłykci, więc zginają się bez dziur; plaster i fałdki
    for (const [x, a, l, r] of [[-5.5, -17, 6.8, 2.05], [-1.9, -5.5, 8.7, 2.25], [1.9, 5.5, 8.3, 2.25], [5.5, 17, 6.6, 2.05]]) {
      const c = sin(a * RAD), d = cos(a * RAD), P = u => [x + c * l * u, d * l * u, .55 * sin(u * 2.4)];
      k.add('Palce', waz([0, .3, .62, 1].map(P), [r, r * .9, r * .95, r * 1.02], 7, 11), B, 0, 0, 0, { ...G, g: .1 });
      for (const u of [.33, .45]) k.add('Palce', tor(r * .93, .14, 12, 4, PI * .8), D, ...P(u), { in: undefined, rx: 90, rz: -a, ...g0 });
      if (a === 5.5) k.add('Palce', waz([.6, .7, .8].map(P), r * 1.03, 3, 12, { k: [0, 0] }), '#FFD3BA', 0, 0, 0, g0).add('Palce', ball(1.8, 1.9, .5, 7), '#FFB5A0', ...P(.7).map((v, i) => i === 2 ? v + r * 1.02 : v), { rz: -a, ...g0 });
    }
    // kciuk obejmuje strzykawkę od przodu
    k.add('Kciuk', waz([[-1.6, .2, -.6], [1.6, -.2, 1.9], [4.4, .6, 3.4], [7, 2.6, 2.5], [7.8, 4.6, .7]], [2.1, 2.1, 1.9, 1.8, 1.5], 13, 10), B, 0, 0, 0, { ...G, g: .06 });
    // strzykawka: szkło, różowy płyn, serce, tłok, igła z kroplą
    { const Z = 'Strzykawka', o = { ...G, g: 0 };
      k.add(Z, cyl(1.95, 1.95, 9.6, 22, true), '#D9FBFF', 0, 0, 0, { mat: 'szklo', g: 0 }).add(Z, lathe([[0, -3.4], [1.72, -3.4], [1.72, 3.3], [0, 3.3]], 18), '#FF6FAE', 0, 0, 0, o).add(Z, lathe([[0, -3.9], [1.8, -3.9], [1.8, -3.4], [0, -3.3]], 18), N, 0, 0, 0, o);
      for (const y of [4.8, -4.8]) k.add(Z, lathe([[0, -.35], [2.35, -.35], [2.45, 0], [2.35, .35], [0, .35]], 20), S, 0, y, 0, M); k.add(Z, rbox(7, .8, 2.2, .35, 1), S, 0, -5.2, 0, M).add(Z, cyl(.7, .7, 4.4, 9), S, 0, -6.6, 0, M).add(Z, lathe([[0, -.5], [2, -.5], [2.3, 0], [2, .5], [0, .5]], 18), R, 0, -8.9, 0, o);
      k.add(Z, lathe([[1.9, 4.9], [1.7, 5.6], [.9, 6.4], [.75, 7.4], [0, 7.4]], 16), Y, 0, 0, 0, M).add(Z, cyl(.12, .3, 5.4, 7), '#E9EFF5', 0, 10, 0, M).add(Z, lathe([[0, -.75], [.55, -.45], [.62, 0], [.3, .6], [0, 1]], 9), '#FF7AC8', 0, 13.2, 0, L);
      for (let i = 0; i < 5; i++) k.add(Z, box(i % 2 ? .7 : 1.1, .22, .3), N, -1.25, -2.6 + i * 1.35, 1.62, { ry: -38, ...o }); const se = { in: MX(.15, 1.6, 1.98) }; k.add(Z, ball(1.5, 1.5, .6, 8), R, -.52, .45, 0, { rz: 40, ...se, ...o }).add(Z, ball(1.5, 1.5, .6, 8), R, .52, .45, 0, { rz: -40, ...se, ...o }).add(Z, kam(1.12, 1.3, 8), R, 0, -.25, 0, { s: [1, 1, .27], ...se, ...o }); for (const [x, y, q] of [[-.9, 2.5, .45], [.7, 2.9, .35], [1, -1.9, .4]]) k.add(Z, kulka(q), '#FFFFFF', x, y, 1.55, { ...L }); }
  }, { Korpus: ['', 0, 0, 0], Glowa: ['Korpus', 0, 13, -.2], OkoL: ['Glowa', 3.3, 12.6, 3.2], OkoP: ['Glowa', -3.3, 12.6, 3.2], PowiekaL: ['Glowa', 3.3, 13.7, 3.2], PowiekaP: ['Glowa', -3.3, 13.7, 3.2], Szczeka: ['Glowa', 0, 8.3, .2], Palce: ['Glowa', 0, 15.4, -.2], Kciuk: ['Glowa', 8.2, 8.6, .8], Strzykawka: ['Glowa', 12.6, 12, 1] }),
  /* ================ dod_cylinder: lekko zgnieciony cylinder z czerwoną wstążką, piórkiem i stokrotką */
  dod_cylinder: () => n(k => {
    const b = 'Rzecz', N = '#33307A';
    k.add(b, lathe([[0, .35], [2, .3], [2.9, .28], [3.25, .75], [3.1, 1], [2.6, .8], [2.05, .8], [1.95, 1.2]], 26), N, 0, 0, 0, { ...G, s: [1, 1, .96] }).add(b, loft([[.7, 2.05, 2.05], [2.4, 2, 2, .03], [4.2, 2.25, 2.25, .16], [5, 2.45, 2.45, .3], [5.28, 2.4, 2.4, .33], [5.36, 2.1, 2.1, .33]], 24), N, 0, 0, 0, { ...G, g: .2 });
    k.add(b, loft([[.92, 1.95, 1.95], [1.05, 2.2, 2.2], [1.95, 2.16, 2.16], [2.1, 1.85, 1.85]], 24, { d: 0, g: 0 }), R, 0, 0, 0, { ...G, g: 0 }); stokrotka(k, b, MX(.95, 1.55, 2.02, 84, 24), .95); k.add(b, waz([[-1.6, 1.2, 1.5], [-2.3, 2.8, 1.75], [-2.7, 4.3, 1.5], [-2.7, 5.6, .9]], [[.12, .3], [.14, .62], [.14, .5], [.06, .1]], 9, 7, { B: [.6, 0, .8] }), '#46C878', 0, 0, 0, { ...G, g: 0 });
  }, { Rzecz: ['', 0, 0, 0] }),
  /* ================ dod_korona: czapki małych bossów (środek spodu w 0, szerokość ok. 6) */
  dod_korona: () => n(k => {
    const Y = '#FFC636', b = 'Rzecz', o = { ...M, g: .12 }, P = [], F = [], q = 40, H = i => { const f = (i / q * 5) % 1, a = abs(f - .5) * 2; return 2 + 2.3 * a ** 1.5; };
    for (const [r, d, g] of [[2.75, 0, 0], [3, 0, 1], [2.75, 0, 1]]) for (let i = 0; i < q; i++) { const a = i / q * PI * 2, h = g ? H(i) : 0, R = r + h * .1; P.push(sin(a) * R, h, cos(a) * R); }
    for (let i = 0; i < q; i++) { const j = (i + 1) % q; F.push(q + i, i, j, q + i, j, q + j); } const zew = siatka(P.slice(0, q * 3).map((v, i) => i % 3 === 1 ? v : v * 1.09).concat(P.slice(q * 3, q * 6)), F), wew = siatka(P.slice(0, q * 3).concat(P.slice(q * 6)), F.map((v, i) => F[i - i % 3 + 2 - i % 3])), gr = siatka(P.slice(q * 3), F.map((v, i) => F[i - i % 3 + 2 - i % 3]).map(v => v < q ? v + q : v - q));
    k.add(b, zew, Y, 0, 0, 0, o).add(b, wew, '#E09A1E', 0, 0, 0, o).add(b, gr, '#FFD23A', 0, 0, 0, M);
    k.add(b, tor(3, .42, 26, 7), '#FFD23A', 0, .42, 0, { rx: 90, ...M }).add(b, cyl(2.8, 2.8, .5, 20), R, 0, .3, 0, { mat: 'fur', g: 0 });
    for (let i = 0; i < 5; i++) { const a = i / 5 * PI * 2, c = [R, '#4FB4FF', '#46C878', '#C06BFF', '#FF7AC8'][i]; k.add(b, ball(1, 1, 1, 7), W, sin(a) * 3.42, 4.55, cos(a) * 3.42, G); const e = a + PI / 5; k.add(b, ball(1, 1.2, .7, 7), c, sin(e) * 3.12, 1.35, cos(e) * 3.12, { ry: e / RAD, ...G, g: 0 }); }
  }, { Rzecz: ['', 0, 0, 0] }),
  /* ================ dod_kowboj: kowbojski kapelusz z gwiazdą szeryfa */
  dod_kowboj: () => n(k => {
    const b = 'Rzecz', C = '#B9773F', q = 28, P = [], F = [], u = [0, .4, .75, 1], br = (a, t) => { const x = sin(a), z = cos(a), r = 1.9 + t * (1.25 + .35 * abs(x)); return [x * r, .25 + 1.35 * (abs(x) ** 2.2) * t * t - .25 * t * (1 - abs(x)), z * (1.9 + t * 1.15)]; }, w = 4 * q;
    for (const g of [0, 1]) for (const t of u) for (let i = 0; i < q; i++) { const [x, y, z] = br(i / q * PI * 2, t); P.push(x, y + (g ? -.32 : 0), z); }
    for (let j = 0; j < 3; j++) for (let i = 0; i < q; i++) { const a = j * q + i, c = j * q + (i + 1) % q; F.push(a, a + q, c + q, a, c + q, c, w + a, w + c + q, w + a + q, w + a, w + c, w + c + q); } for (let i = 0; i < q; i++) { const a = 3 * q + i, c = 3 * q + (i + 1) % q; F.push(a, w + a, w + c, a, w + c, c); }
    k.add(b, siatka(P, F), C, 0, 0, 0, { ...G, g: 0 });
    const f = (x, y, z) => { let d = kaps(x, y, z, [0, .6, 0], [0, 2.4, 0], 2.05, 1.75); d = zlej(d, elips(abs(x) - .75, y - 2.9, z, 1.05, 1.15, 1.6), .7); return wytnij(d, elips(x, y - 4.3, z + .3, .55, 1.05, 2.2), .6); };
    k.add(b, bez(bryla(f, [-2.6, -.2, -2.6], [2.6, 4.6, 2.6], .7), (x, y) => y - .2), C, 0, 0, 0, { ...G, g: .2 }).add(b, lathe([[1.9, .42], [2.2, .55], [2.16, 1.2], [1.75, 1.34]], 24), '#5B3320', 0, 0, 0, { ...G, g: 0 });
    k.add(b, star(5, 1.05, .52, .4, .2, .045), '#FFD23A', 0, .95, 2.2, { rx: -4, ...M }).add(b, ball(.5, .5, .3, 6), R, 0, .95, 2.42, G);
  }, { Rzecz: ['', 0, 0, 0] }),
  /* ================ dod_kucharz: wysoka, pękata czapa kucharska */
  dod_kucharz: () => n(k => {
    const b = 'Rzecz', Q = Array.from({ length: 7 }, (_, i) => [cos(i / 7 * PI * 2) * 1.75, 3.6 + (i % 2) * .25, sin(i / 7 * PI * 2) * 1.75, 1.5]).concat([[0, 4.7, 0, 1.9]]), f = (x, y, z) => zlej(Q.reduce((d, [a, c, e, r]) => zlej(d, hypot(x - a, y - c, z - e) - r, .5), 99), kaps(x, y, z, [0, 1.6, 0], [0, 2.8, 0], 2.1, 2.3), .6);
    k.add(b, bez(bryla(f, [-3.7, .2, -3.7], [3.7, 7, 3.7], .78), (x, y) => y - 1.1), W, 0, 0, 0, { ...G, g: .3 }).add(b, lathe([[0, .1], [2.3, .1], [2.5, .3], [2.56, 1.9], [2.35, 2.1], [2, 2.1]], 24), '#F4F7FB', 0, 0, 0, { ...G, g: 0 });
    k.add(b, lathe([[2.4, .5], [2.66, .62], [2.7, 1.05], [2.45, 1.2]], 24), R, 0, 0, 0, { ...G, g: 0 });
  }, { Rzecz: ['', 0, 0, 0] }),
  /* ================ dod_pirat: piracki kapelusz z czaszką kota */
  dod_pirat: () => n(k => {
    const b = 'Rzecz', N = '#241A2C', q = 22, P = [], F = [];
    k.add(b, lathe([[2.35, 0], [2.4, 1], [2.1, 2.2], [1.2, 2.9], [0, 3]], 20), '#3B4256', 0, .1, -.1, { ...G, g: .1 });
    // rondo podwinięte z przodu i z tyłu, dwa rogi po bokach
    const br = (a, u) => { const c = sin(a), d = cos(a), r = 2.2 + u * (1 + 1.3 * abs(c) ** 3), h = u * (2.9 * abs(d) ** 1.4 + .55 + .5 * abs(c) ** 6); return [c * r, .1 + h, d * (2.1 + u * .85)]; }, m = [0, .35, .7, 1];
    for (const g of [0, 1]) for (const u of m) for (let i = 0; i < q; i++) { const [x, y, z] = br(i / q * PI * 2, u), l = hypot(x, z); P.push(x + g * x / l * .34, y - g * .1, z + g * z / l * .34); } const w = 4 * q;
    for (let j = 0; j < 3; j++) for (let i = 0; i < q; i++) { const a = j * q + i, c = j * q + (i + 1) % q; F.push(a, c + q, c, a, a + q, c + q, w + a, w + c, w + c + q, w + a, w + c + q, w + a + q); } for (let i = 0; i < q; i++) { const c = (i + 1) % q, a = 3 * q + i, e = 3 * q + c; F.push(i, c, w + c, i, w + c, w + i, a, w + e, e, a, w + a, w + e); }
    k.add(b, siatka(P, F), N, 0, 0, 0, { ...G, g: .06 }); k.add(b, waz(Array.from({ length: q + 2 }, (_, i) => { const [x, y, z] = br((i / q + .5) * PI * 2, 1), l = hypot(x, z); return [x + x / l * .17, y + .02, z + z / l * .17]; }), .26, 34, 4, { k: [0, 0] }), Y, 0, 0, 0, M);
    { const m = { in: MX(0, 1.85, 3.34, -10) }, g0 = { ...G, g: 0 }; k.add(b, ball(2.2, 1.8, .9, 7), W, 0, .1, 0, { ...m, ...g0 }).add(b, kulka(1.3, 1, .8, 8), W, 0, -.72, .02, { ...m, ...g0 }); for (const s of [1, -1]) k.add(b, zab(.95, 1.15, 6), W, s * .66, .55, .2, { rz: -s * 20, s: [1, 1, .55], ...m, ...g0 }).add(b, kulka(.6, .7, .36, 8), N, s * .5, .1, .4, { ...m, ...g0 }).add(b, cyl(.2, .2, 3.9, 6), W, 0, -.85, -.16, { rz: s * 72, ...m, ...g0 }); k.add(b, kulka(.3, .22, .2, 5), '#FF7AC8', 0, -.3, .46, { ...m, ...g0 }); }
  }, { Rzecz: ['', 0, 0, 0] }),
  /* ================ dod_rogi: hełm wikinga z wielkimi rogami i warkoczami */
  dod_rogi: () => n(k => {
    const b = 'Rzecz', S = '#9FB0C2', T = '#FFF3DC';
    k.add(b, lathe([[2.75, 0], [2.95, .25], [2.95, 1], [2.6, 1.7], [2.1, 2.9], [1.2, 3.65], [0, 3.95]], 22), S, 0, 0, 0, { ...M, g: .1 }).add(b, tor(2.86, .42, 24, 7), '#FFC636', 0, .55, 0, { rx: 90, ...M });
    for (const a of [0, 90]) k.add(b, tor(2.62, .28, 16, 4, PI), '#FFC636', 0, 1.1, 0, { ry: a, ...M, s: [1, 1.06, 1] }); k.add(b, zab(1, 1.3, 7), '#FFC636', 0, 3.8, 0, M); for (let i = 0; i < 6; i++) { const a = (i + .5) / 6 * PI * 2; k.add(b, kulka(.6), '#D7E3EE', sin(a) * 3.22, .55, cos(a) * 3.22, M); }
    for (const s of [1, -1]) k.add(b, waz([[s * 1.7, 1.7, 0], [s * 3.4, 2, .1], [s * 4.7, 3.2, .3], [s * 4.9, 5.2, .7], [s * 4.2, 6.6, 1.1]], [.95, .92, .78, .5, .1], 9, 8, { k: [0, 1], kr: 2 }), T, 0, 0, 0, { ...G, g: .06 }).add(b, lathe([[1.15, -.5], [1.22, -.3], [1.12, .3], [1, .42]], 16), '#8C5A33', s * 2.68, 1.8, 0, { rz: -s * 80, ...G }).add(b, tor(1.08, .2, 16, 4), '#FFC636', s * 3.1, 1.88, .02, { ry: 90, rz: s * 10, ...M });
  }, { Rzecz: ['', 0, 0, 0] }),
  /* ================ dod_sluchawki: czapeczka gracza, na niej wielkie słuchawki z kocimi uszami i mikrofonem */
  dod_sluchawki: () => n(k => {
    const b = 'Rzecz', N = '#3E2A92', g0 = { ...G, g: 0 };
    k.add(b, lathe([[2.5, .05], [2.72, .3], [2.7, 1], [2.55, 1.15], [2.35, 2.2], [1.6, 3.2], [0, 3.6]], 20), '#46C8D8', 0, 0, 0, { mat: 'fur', g: .16 }).add(b, lathe([[2.55, .3], [2.9, .4], [2.9, 1], [2.4, 1.1]], 20), '#2A9FB4', 0, 0, 0, { mat: 'fur', g: 0 });
    k.add(b, waz([[-3.2, 1.4, 0], [-3.05, 2.6, 0], [-1.9, 3.8, 0], [0, 4.25, 0], [1.9, 3.8, 0], [3.05, 2.6, 0], [3.2, 1.4, 0]], [[.32, .8]], 14, 7, { B: [0, 0, 1], k: [0, 0] }), N, 0, 0, 0, G);
    for (const s of [1, -1]) { k.add(b, lathe([[1.5, -.75], [1.75, -.3], [1.7, .35], [1.2, .7], [0, .72]], 16), N, s * 3.3, 1.5, 0, { rz: -s * 90, ...G }).add(b, lathe([[0, -.62], [1.2, -.75], [1.55, -.45], [1.4, -.15]], 14), '#FF7AC8', s * 3, 1.5, 0, { rz: -s * 90, ...g0 }).add(b, lathe([[.95, 0], [.75, .16], [0, .2]], 14), '#46E07A', s * 3.98, 1.5, 0, { rz: -s * 90, ...L });
      const m = { in: MX(s * 1.75, 3.5, 0, 0, 0, -s * 24) }; k.add(b, zab(2, 2.2, 8), N, 0, 0, 0, { s: [1, 1, .5], ...m, ...G }).add(b, zab(1.2, 1.4, 6), '#FF7AC8', 0, .3, .32, { s: [1, 1, .35], ...m, ...L }); }
    k.add(b, waz([[3.5, .9, .9], [3.3, .3, 2.2], [2.2, .25, 3.3]], .17, 6, 5), N, 0, 0, 0, g0).add(b, kulka(1.1, .75, .75, 8), N, 1.9, .28, 3.4, G);
  }, { Rzecz: ['', 0, 0, 0] }),
  /* ================ dod_urodziny: stożkowa czapeczka w spiralę z pomponem */
  dod_urodziny: () => n(k => {
    const b = 'Rzecz', H = 6.6, R0 = 2.7, m = 9, q = 30, C = ['#FF4F93', '#FFD23A'];
    for (let c = 0; c < 2; c++) for (let p = 0; p < 3; p++) { const P = [], F = []; for (let j = 0; j <= m; j++) { const v = j / m, r = R0 * (1 - v) + .12, y = .1 + H * v; for (let i = 0; i <= 5; i++) { const a = ((p + c / 2) / 3 + i / 30 + v * .55) * PI * 2; P.push(sin(a) * r, y, cos(a) * r); } } for (let j = 0; j < m; j++) for (let i = 0; i < 5; i++) { const a = j * 6 + i; F.push(a, a + 1, a + 7, a, a + 7, a + 6); } k.add(b, siatka(P, F), C[c], 0, 0, 0, { ...G, g: .06 }); }
    k.add(b, tor(2.72, .4, 24, 7), W, 0, .35, 0, { rx: 90, mat: 'fur', g: 0 }); for (let i = 0; i < 9; i++) { const a = i / 9 * PI * 2; k.add(b, kulka(.95), W, sin(a) * 2.9, .4, cos(a) * 2.9, { mat: 'fur', g: 0 }); }
    k.add(b, bryla((x, y, z) => { let d = hypot(x, y, z) - .95; for (let i = 0; i < 12; i++) { const h = 1 - (i + .5) / 6, r = sqrt(1 - h * h), a = i * 2.4; d = zlej(d, hypot(x - cos(a) * r * .72, y - h * .72, z - sin(a) * r * .72) - .5, .12); } return d; }, [-1.5, -1.5, -1.5], [1.5, 1.5, 1.5], .5), '#46C8D8', 0, 7, 0, { mat: 'fur', g: .2 });
  }, { Rzecz: ['', 0, 0, 0] }),
  /* ================ p_kosc: kość dla psa, wzdłuż Y (koziołkuje) */
  p_kosc: () => n(k => k.add('Rzecz', bryla((x, y, z) => { let d = kaps(x, y, z, [0, -1.2, 0], [0, 1.2, 0], .48); d = zlej(d, hypot(abs(x) - .52, abs(y) - 1.6, z) - .62, .35); return d; }, [-1.4, -2.5, -.9], [1.4, 2.5, .9], .45), '#FFF3DC', 0, 0, 0, { ...G, g: .12 }), { Rzecz: ['', 0, 0, 0] }),
  /* ================ p_lod: kostka lodu z zamarzniętą rybką */
  p_lod: () => n(k => {
    const b = 'Rzecz', c = '#8FE3FF'; k.add(b, bryla((x, y, z) => { let d = kostka(x, y, z, 1.45, 1.45, 1.45, .4); return wytnij(d, elips(x, y - 1.75, z, .85, .55, .85), .35); }, [-1.7, -1.7, -1.7], [1.7, 1.7, 1.7], .52), c, 0, 0, 0, { ...G, g: .16 });
    for (const [x, y, z, a, l] of [[-1.15, .15, 1.47, 0, 1.9], [-.72, .7, 1.47, 0, .8], [1.47, .2, .9, 90, 1.6]]) k.add(b, szpara(.24, l, .03), '#FFFFFF', x, y, z, { ry: a, ...L });
    k.add(b, kulka(1.5, .85, .2, 9), '#FF8A3D', -.05, -.45, 1.45, { ...G, g: 0, rz: 8 }).add(b, kam(.42, .5, 5), '#FF8A3D', .8, -.34, 1.46, { rz: 98, s: [1, 1, .2], ...G, g: 0 }).add(b, kulka(.22, .26, .1), '#1E1720', -.42, -.44, 1.56, { ...G, g: 0 });
    for (const [x, y, z, q] of [[-1.46, .5, .3, .3], [-1.46, -.4, -.5, .42], [.5, -.3, -1.46, .4], [-.5, .4, -1.46, .28]]) k.add(b, kulka(q, q, q), '#FFFFFF', x, y, z, L);
  }, { Rzecz: ['', 0, 0, 0] }),
  /* ================ p_pilka: piłka tenisowa z białym szwem */
  p_pilka: () => n(k => {
    const b = 'Rzecz', r = 1.4, A = .7 * r, B = .3 * r, C = 2 * sqrt(A * B); k.add(b, ball(2 * r, 2 * r, 2 * r, 15), '#8FC94A', 0, 0, 0, { mat: 'fur', g: .1 }).add(b, waz(Array.from({ length: 26 }, (_, i) => { const t = i / 24 * PI * 2; return [A * cos(t) + B * cos(3 * t), A * sin(t) - B * sin(3 * t), C * sin(2 * t)]; }), .13, 50, 4, { k: [0, 0] }), '#FFFDF6', 0, 0, 0, { mat: 'fur', g: 0 });
  }, { Rzecz: ['', 0, 0, 0] }),
  /* ================ p_popcorn: pociski bossów (środek w 0; lecące przodem patrzą na +Z) */
  p_popcorn: () => n(k => popcorn(k, 'Rzecz', MX(), 1.15, .46), { Rzecz: ['', 0, 0, 0] }),
  /* ================ p_strzykawka: strzykawka z różowym płynem, igłą do przodu (+Z) */
  p_strzykawka: () => n(k => {
    const b = 'Rzecz', o = { in: MX(0, 0, -.5, 90) }; k.add(b, lathe([[0, -1.5], [.62, -1.5], [.62, .7]], 18), '#FF6FAE', 0, 0, 0, { ...G, ...o, g: 0 }).add(b, lathe([[.62, .7], [.62, 1.3], [0, 1.3]], 18), '#EAF7FF', 0, 0, 0, { ...G, ...o, g: 0 });
    for (const y of [-1.5, 1.35]) k.add(b, cyl(.8, .8, .22, 19), '#D7E3EE', 0, y, 0, { ...M, ...o }); k.add(b, lathe([[.6, 1.4], [.5, 1.75], [.22, 2.05], [0, 2.05]], 12), '#FFC636', 0, 0, 0, { ...M, ...o }).add(b, cyl(.04, .11, 1.7, 6), '#EAF1F8', 0, 2.85, 0, { ...M, ...o });
    k.add(b, rbox(2.3, .24, .7, .1, 1), '#D7E3EE', 0, -1.65, 0, { ...M, ...o }).add(b, cyl(.24, .24, 1.1, 7), '#D7E3EE', 0, -2.2, 0, { ...M, ...o }).add(b, cyl(.74, .74, .28, 19), R, 0, -2.8, 0, { ...G, ...o });
    for (const a of [0, 180]) { const m = { in: MX(0, 0, -.5, 90).multiply(MX(0, 0, 0, 0, a)) }; for (const s of [1, -1]) k.add(b, kulka(.55, .55, .24), R, s * .19, -.05, .58, { rz: -s * 40, ...m, ...G, g: 0 }); k.add(b, kam(.42, .5, 6), R, 0, -.3, .57, { s: [1, 1, .3], ...m, ...G, g: 0 }); }
  }, { Rzecz: ['', 0, 0, 0] }),
  /* ================ p_trawa: wyrwana kępka trawy z grudą ziemi i dżdżownicą */
  p_trawa: () => n(k => {
    const b = 'Rzecz'; k.add(b, bryla((x, y, z) => zlej(zlej(elips(x, y + .7, z, 1.35, .85, 1.3), hypot(x - .7, y + 1.1, z - .3) - .6, .3), hypot(x + .6, y + 1.15, z + .3) - .65, .3), [-1.7, -2, -1.6], [1.7, .4, 1.6], .55), '#7A4A2A', 0, 0, 0, { mat: 'fur', g: .25 });
    trawa(k, b, MX(0, -.2, 0), 7, 2.7, undefined, 4); k.add(b, waz([[.9, -.9, .9], [1.5, -.7, 1.2], [1.75, -.2, 1.05], [2, .1, 1.3]], .2, 5, 5), '#FF7AC8', 0, 0, 0, { ...G, g: 0 }); stokrotka(k, b, MX(-.9, .75, .9, 40, -30), .6);
  }, { Rzecz: ['', 0, 0, 0] }),
  /* ================ zraszacz: OGRÓD, zraszacz z policzkami pełnymi wody na zwiniętym wężu. Kości jak butelka: Butla lekko się buja, Glowka obraca się i pluje */
  zraszacz: () => n(k => {
    const Z = '#FFC42E', B = '#2F8FD0', H = '#2F8743', O = '#FF6B35', A = '#7CC4E4', MO = '#FFC636', g0 = { ...G, g: 0 };
    // trawa, zwinięty wąż z mosiężną końcówką
    k.add('Podstawa', loft([[-1.3, 4.1, 4.1], [-.95, 3.95, 3.95], [-.55, 3, 3], [-.4, 0, 0]], 16), '#4FB35A', 0, 0, 0, { g: .1 });
    k.add('Podstawa', waz([[2.5, -.62, 3.9], [1.5, -.6, 3.75], ...krzywa(t => { const a = PI / 2 + t * PI * 4.7, r = mix(3.2, 2.75, t); return [cos(a) * r, -.45 + t * 2.75, sin(a) * r]; }, 19), [.4, 2.35, -1.4]], .64, 34, 7, { kr: 1 }), H, 0, 0, 0, { ...G, g: .16 });
    k.add('Podstawa', lathe([[0, -.9], [.72, -.9], [.8, -.6], [.8, -.1], [.6, .05], [.6, .55], [.5, .75], [0, .75]], 11), MO, 3, -.6, 4.02, { rz: -90, ry: -12, ...M });
    kwiatek(k, 'Podstawa', MX(-2.66, .2, 2.56, 40, -44), .66); kwiatek(k, 'Podstawa', MX(3.6, -.1, -1.6, 20, 60), .58, '#FF7AC8'); zdzbla(k, 'Podstawa', MX(-3.96, -1.1, .5, 0, 206), 4, 1.9); zdzbla(k, 'Podstawa', MX(2.6, -1.1, -3.2), 4, 1.9);
    // korpus z manometrem w czerwonym polu
    k.add('Butla', lathe([[0, -3], [1.6, -3], [1.8, -1.6], [2.4, -.4], [2.65, .6], [2.35, 1.55], [1.6, 2.1], [1.3, 2.4], [1.3, 2.8]], 22), B, 0, 0, 0, { ...G, g: .2 }).add('Butla', tor(2.62, .2, 24, 5), MO, 0, .6, 0, { rx: 90, ...M });
    { const m = { in: MX(0, .5, 2.62, -8) }; k.add('Butla', lathe([[0, -.3], [1.35, -.3], [1.5, 0], [1.42, .3], [1.18, .3], [1.15, .18], [0, .18]], 20), MO, 0, 0, 0, { rx: 90, ...m, ...M }).add('Butla', kropka(1.17, .02, 16), '#FFFFFF', 0, 0, .2, { rx: 90, ...m, ...g0 }); for (const [a, c] of [[150, '#46C878'], [90, '#FFC42E'], [30, '#F2384C']]) k.add('Butla', tor(.8, .16, 7, 4, PI * .31), c, 0, -.1, .24, { rz: a - 28, ...m, ...g0 }); k.add('Butla', waz([[0, 0, 0], [.7, .3, 0]], [.14, .05], 1, 5, { kr: 1 }), I, 0, -.15, .36, { ...m, ...g0 }); }
    k.add('Butla', cyl(.3, .36, .9, 7), MO, -2.9, .6, 0, { rz: 90, ...M }).add('Butla', tor(.72, .2, 13, 4), R, -3.35, .6, 0, { ry: 90, ...g0 }); for (const a of [0, 90]) k.add('Butla', cyl(.13, .13, 1.4, 4, true), R, -3.35, .6, 0, { rx: a, ...g0 });
    k.add('Butla', lathe([[.9, -.5], [.95, .1], [.7, .35], [0, .4]], 13), MO, 0, .3, -2.55, { rx: -90, ...M });
    // głowa: dysza zamiast ust, policzki, uszy tryskające wodą
    k.add('Glowka', ball(5.4, 5, 5, 16), Z, 0, .35, 0, G); for (const s of [1, -1]) k.add('Glowka', ball(2.6, 2.4, 2.3, 10), Z, s * 1.6, -.6, 1.5, { ...G, g: .06 }).add('Glowka', kulka(1.05, .7, .3, 8), '#FF8A5C', s * 2.2, -.4, 2.42, { ry: s * 34, ...g0 });
    k.add('Glowka', lathe([[1.05, -.2], [1.08, .5], [.82, .9], [.86, 1.25], [1.2, 1.5], [1.25, 1.8], [.95, 1.98], [.66, 1.8], [.58, 1.1]], 16), O, 0, -.55, 1.85, { rx: 90, ...G }).add('Glowka', kropka(.62, .02, 11), '#1E2A3A', 0, -.55, 3.05, { rx: 90, ...g0 }).add('Glowka', lathe([[0, -.42], [.32, -.2], [.28, .16], [0, .7]], 8), A, .35, -1.85, 3.45, g0);
    for (const s of [1, -1]) {
      galka(k, 'Glowka', MX(s * 1.16, 1.62, 1.5, 0, s * 8), s, 1.16, { te: '#2F8FD0', zez: 15, wd: 4, lid: '#E5A800', ot: 30, lt: 16, brew: '#5B3320', bk: 20, bg: 1.15 });
      k.add('Glowka', lathe([[.85, -.6], [.95, 0], [.7, .25], [.5, .75], [.62, 1], [.4, 1.05], [0, .9]], 11), MO, s * 2.45, .75, -.35, { rz: -s * 90, ...M });
      for (const [z, y, l] of [[-.75, .25, .9], [.05, .75, 1], [.8, .15, .85]]) k.add('Glowka', waz([[s * 3.3, .75, -.35], [s * 3.95, 1.25 + y * .6, -.35 + z * .5], [s * (3.3 + 1.05 * l), .9 + y * .3, -.35 + z], [s * (3.4 + 1.15 * l), -.75 + y * .5, -.35 + z * 1.4]], [.22, .24, .27, .4], 7, 5, { kr: 1 }), A, 0, 0, 0, g0);
    }
    k.add('Glowka', cyl(.34, .44, .7, 7), MO, 0, 2.95, -.4, M).add('Glowka', tor(.8, .24, 14, 5), R, 0, 3.25, -.4, { rx: 90, ...g0 }); for (const a of [45, 135]) k.add('Glowka', cyl(.15, .15, 1.5, 4, true), R, 0, 3.25, -.4, { rz: 90, ry: a, ...g0 });
    k.add('Glowka', lathe([[1.1, -.3], [1.2, .1], [.9, .3], [.45, .32], [.4, .6], [0, .65]], 12), MO, 0, .4, -2.4, { rx: -90, ...M });
  }, { Podstawa: ['', 0, 1.3, 0], Butla: ['', 0, 5, 0], Glowka: ['', 0, 9, 0] }),
  /* ================ karmnik: OGRÓD, domek na słupku, z dziury wyskakuje bezczelny ptak na sprężynie. Kości jak laser: Glowka (domek z ptakiem) obraca się i kiwa */
  karmnik: () => n(k => {
    const wys = r => r < 2.6 ? 1 - r * .077 : max(.35, .8 - (r - 2.6) * .36), D = '#A96E3C', S = '#FFE1A0', R1 = '#E2344A', R2 = '#A31D38', P = '#46B4FF', P2 = '#2F6FE0', O = '#FF8A3D', N = '#241A2C', g0 = { ...G, g: 0 }, H = 'Glowka';
    k.add('Podstawa', loft([[0, 4, 4], [.35, 3.85, 3.85], [.8, 2.6, 2.6], [1, 0, 0]], 16), '#4FB35A', 0, 0, 0, { g: .1 }).add('Podstawa', loft([[.4, 1, 1], [1, .85, .85], [4.9, .7, .7]], 10, { e: 3.4, d: 0, g: 0 }), D, 0, 0, 0, { g: .3 });
    // pnącze, tabliczka „kotom wstęp wzbroniony”, rozsypane ziarno
    k.add('Podstawa', waz(krzywa(t => { const a = 1 + t * 9.6, r = 1.02 - t * .12; return [cos(a) * r, .9 + t * 3.6, sin(a) * r]; }, 13), [.16, .16, .13], 18, 4, { kr: 1 }), '#3C9A4C', 0, 0, 0, g0); for (let i = 0; i < 6; i++) { const a = 1.3 + i * 1.75; k.add('Podstawa', ziarno(.95, .24, .7), i % 2 ? '#7BD07C' : '#46C878', cos(a) * 1.35, 1.3 + i * .6, sin(a) * 1.35, { ry: -a / RAD, rz: 24, ...g0 }); }
    { const m = { in: MX(.1, 3.05, 1.05, -8, 4, -7) }; k.add('Podstawa', pudlo(-1.6, -1.15, 1.6, 1.15, -.18, .18, .35, .1, 2, 1), Y, 0, 0, 0, { ...G, ...m, g: .1 }).add('Podstawa', kulka(1.3, 1.1, .3, 8), N, 0, -.08, .2, { ...m, ...g0 }); for (const s of [1, -1]) k.add('Podstawa', zab(.5, .6, 4), N, s * .42, .28, .2, { rz: -s * 16, ry: 45, s: [1, 1, .5], ...m, ...g0 }); k.add('Podstawa', tor(.95, .13, 16, 4), R, 0, 0, .3, { ...m, ...g0 }).add('Podstawa', cyl(.12, .12, 1.8, 4, true), R, 0, 0, .36, { rz: 45, ...m, ...g0 }); }
    for (let i = 0; i < 7; i++) { const a = i * 2.4, r = 1.5 + (i * 7 % 5) * .32; k.add('Podstawa', ziarno(.46, .3, .7), ['#5B3320', '#F1DEB4', '#8C5A33'][i % 3], cos(a) * r + .9, wys(hypot(cos(a) * r + .9, sin(a) * r * .6 + 2)) + .08, sin(a) * r * .6 + 2, { ry: i * 50, ...G }); }
    kwiatek(k, 'Podstawa', MX(-2.9, 1.1, 2, 42, -30), .74); zdzbla(k, 'Podstawa', MX(-3.1, .2, .7), 5, 2.2); zdzbla(k, 'Podstawa', MX(3, .2, -1.4), 5, 2.4);
    // domek: taca, ściany, dach z gontów, serduszko
    k.add(H, pudlo(-3.1, -2.4, 3.1, -1.9, -2.9, 2.3, .22, .16, 2, 1), D, 0, 0, 0, { g: .1 }).add(H, poly([[-2.35, 0], [2.35, 0], [2.35, 2.85], [0, 4.75], [-2.35, 2.85]], 3.7, .12, .1), S, 0, -1.95, -.7, { ...G, g: .16 });
    for (const s of [1, -1]) { const m = { in: MX(0, 2.8, -.55, 0, 0, -s * 39) }; for (const [a, b, y, z] of [[-.25, 1.75, .3, 2.35], [1.35, 3.1, .13, 2.45], [2.7, 4.35, -.04, 2.55]]) k.add(H, pudlo(s > 0 ? a : -b, y, s > 0 ? b : -a, y + .42, -z, z, .2, .13, 1, 1), R1, 0, 0, 0, { ...G, ...m, g: .22 }); }
    k.add(H, waz([[0, 3.38, -3.15], [0, 3.38, 2.05]], .56, 1, 8, { kr: 1 }), R2, 0, 0, 0, G); for (const s of [1, -1]) k.add(H, kulka(.72, .72, .34, 7), R, s * .27, 2.03, 1.22, { rz: -s * 38, ...g0 }); k.add(H, kam(.44, .5, 7), R, 0, 1.77, 1.22, { s: [1, 1, .38], ...g0 });
    // okrągła dziura, sprężyna, ptak (patrzy w górę, bo gra pochyla głowicę w dół)
    k.add(H, tor(1.75, .34, 20, 6), '#8C5A33', 0, -.1, 1.2, G).add(H, kropka(1.7, .02, 16), I, 0, -.1, 1.22, { rx: 90, ...g0 }).add(H, sprezyna(.98, 1.5, 3, .17, 7), '#D7E3EE', 0, -.1, 1, M);
    const T = { in: MX(0, .15, 3, -10, 0, 6) }; k.add(H, ball(3.7, 3.55, 3.3, 14), P, 0, 0, 0, { ...G, ...T }).add(H, ball(2.5, 2, 1.6, 9), '#FFFDF6', 0, -.72, .85, { ...G, ...T, g: 0 });
    k.add(H, kulka(1.5, 1, .9, 9), '#8E1F2E', 0, -.12, 1.4, { ...T, ...g0 }).add(H, waz([[0, .1, 1.3], [0, .26, 2], [0, 0, 2.75]], [[.34, .9], [.34, .62], [.06, .1]], 5, 8, { B: [1, 0, 0], kr: 1 }), O, 0, 0, 0, { ...G, ...T, g: 0 }).add(H, waz([[0, -.42, 1.3], [0, -.74, 1.85], [0, -.8, 2.3]], [[.2, .78], [.18, .56], [.06, .14]], 4, 7, { B: [1, 0, 0], kr: 1 }), '#FF6B35', 0, 0, 0, { ...G, ...T, g: 0 }).add(H, waz([[.1, -.35, 1.4], [.3, -.38, 2.05], [.62, -.85, 2.4], [.7, -1.35, 2.3]], [[.12, .28], [.13, .34], [.13, .36], [.1, .26]], 6, 6, { B: [1, .3, 0], kr: 1 }), '#FF7AC8', 0, 0, 0, { ...G, ...T, g: 0 });
    for (const s of [1, -1]) {
      galka(k, H, T.in.clone().multiply(MX(s * .87, .84, 1, -4, s * 14)), s, .88, { te: null, za: 33, zez: 10, wd: 8, lid: P2, ot: s > 0 ? 14 : 30, lt: -6, brew: N, bk: s > 0 ? 16 : -12, by: s > 0 ? .95 : 1.12, bg: s > 0 ? 1.1 : 1.35 });
      k.add(H, waz([[s * 1.5, -.25, 0], [s * 2.45, .1, .15], [s * 3.1, 1.15, .1]], [[.2, .5], [.24, .8], [.2, .6]], 5, 7, { B: [s * .7, -.7, 0], kr: 1 }), P2, 0, 0, 0, { ...G, ...T, g: 0 }); for (const [x, y, a] of [[3.05, 1.6, 8], [3.5, 1.2, 38], [3.55, .6, 66]]) k.add(H, kulka(.56, 1.4, .38, 6), P2, s * x, y, .1, { rz: -s * a, ...G, ...T, g: 0 });
    }
    for (const [x, a, h] of [[-.05, -14, 1.5], [.35, -40, 1.15], [-.45, 14, 1.1]]) k.add(H, kulka(.52, h, .42, 6), P2, x, 1.95, -.25, { rz: a, rx: -24, ...G, ...T, g: 0 });
    // tył: drzwiczki z gałką i wystająca słoma
    k.add(H, pudlo(-1.35, -1.6, 1.35, 1, -.14, .14, .5, .1, 2, 1), D, 0, 0, -2.6, { g: .1 }).add(H, kulka(.5), Y, .85, -.3, -2.85, M); for (const y of [-1.05, .45]) k.add(H, box(.7, .28, .3), '#8FA2B5', -1.4, y, -2.7, M); for (let i = 0; i < 4; i++) k.add(H, waz([[-1.3 + i * .8, -1.75, -2.4], [-1.5 + i * .9, -2, -3.1], [-1.7 + i * 1.05, -2.6 - i % 2 * .3, -3.35]], .1, 2, 3, { kr: 1 }), '#FFC636', 0, 0, 0, g0);
  }, { Podstawa: ['', 0, 0, 0], Glowka: ['', 0, 6.7, 0] }),
  /* ================ krasnal: OGRÓD, wściekły krasnal, z rozciętej czapki wyskakują muchomory (Tosty), Dzwignia = ręka z łopatą */
  krasnal: () => n(k => {
    const C = '#2F6FE0', R1 = '#E2344A', SK = '#FFD3BA', BR = '#5B3320', W1 = '#FFFDF6', g0 = { ...G, g: 0 }, K = 'Korpus';
    for (const s of [1, -1]) k.add(K, ball(2.5, 1.75, 3.4, 10), BR, s * 1.5, .82, 1, { ry: s * 12, ...G, g: .15 }).add(K, kulka(1.05, .95, 1.05, 8), Y, s * 1.9, 1.15, 2.7, G);
    k.add(K, loft([[1.15, 3.25, 2.85], [2.4, 3.35, 2.95], [3.7, 2.85, 2.6], [4.6, 2.1, 2], [4.8, 1.3, 1.25]], 18, { g: 0 }), C, 0, 0, 0, { ...G, g: .2 }).add(K, loft([[.98, 3.15, 2.75], [1.2, 3.44, 3.02], [1.44, 3.42, 3], [1.49, 3.1, 2.7]], 18, { d: 0, g: 0 }), W1, 0, 0, 0, { g: 0 });
    k.add(K, loft([[1.9, 3.15, 2.75], [2.1, 3.5, 3.1], [2.55, 3.48, 3.08], [2.78, 3.05, 2.68]], 18, { d: 0, g: 0 }), I, 0, 0, 0, g0).add(K, pudlo(-.85, -.65, .85, .65, -.2, .2, .25, .12, 2, 1), Y, 0, 2.3, 3.1, M).add(K, box(.8, .55, .2), I, 0, 2.3, 3.25, g0);
    // głowa: nos, krzyk, broda z loków i zakręcone wąsy
    k.add(K, ball(4.9, 4.7, 4.3, 14), SK, 0, 5.85, .2, G);
    const lok = [[0, 4.6, 2, .15, 2.9, 3.5, 1.25, .2], [1.05, 4.6, 1.8, 1.35, 3.1, 3.05, 1.05, .2], [-1.05, 4.6, 1.8, -1.3, 3.2, 3.1, 1.05, .2], [1.9, 5, 1.1, 2.5, 3.7, 2, .95, .2], [-1.9, 5, 1.1, -2.5, 3.7, 2, .95, .2]], br = (x, y, z) => wytnij(lok.reduce((d, [a, b, c, e, f, g, r, s]) => zlej(d, kaps(x, y, z, [a, b, c], [e, f, g], r, s), .3), 9), elips(x, y - 4.5, z - 3.2, .95, .55, .8), .2);
    k.add(K, bryla(br, [-3.5, 2.4, -.4], [3.5, 6.4, 4.2], .62), W1, 0, 0, 0, { ...G, g: .16 }).add(K, kulka(2, 1.2, 1.1, 9), '#8E1F2E', 0, 4.5, 2.5, g0).add(K, box(.95, .36, .3), W1, 0, 4.84, 3, g0);
    for (const s of [1, -1]) {
      k.add(K, waz([[s * .15, 5.1, 2.85], [s * 1.1, 4.95, 3.15], [s * 2.2, 4.85, 2.6], [s * 3, 5.45, 1.9], [s * 2.75, 6, 1.75]], [.3, .5, .42, .26, .1], 9, 6, { kr: 1 }), W1, 0, 0, 0, { ...G, g: 0 });
      galka(k, K, MX(s * 1.05, 6.6, 1.72, 0, s * 8), s, 1.08, { te: '#3C9A4C', za: 27, zez: 10, wd: 10, lid: '#FFB5A0', ot: 26, lt: 18, brew: W1, bk: 24, bg: 1.75, by: 1, bz: .9 });
      k.add(K, waz([[s * 2.3, 5.8, .2], [s * 2.95, 6.1, .05], [s * 3.6, 6.8, -.1]], [[.35, .65], [.3, .6], [.06, .1]], 4, 6, { B: [0, 1, .3], kr: 1 }), SK, 0, 0, 0, { ...G, g: 0 });
    }
    k.add(K, ball(1.85, 1.55, 1.7, 10), '#FF9F87', 0, 5.5, 2.75, G);
    // czapka z obciętym czubkiem, odchylona do tyłu: czubek z dzwonkiem wisi na nitkach
    { const m = { in: MX(0, 7.3, -.35, -9) }; k.add(K, lathe([[2.4, 0], [2.75, .05], [2.8, .5], [2.5, 1.5], [2.3, 2], [2.5, 2.35], [2.4, 2.55], [2.15, 2.5], [2, 1.9], [1.8, 1.5]], 21), R1, 0, 0, 0, { ...G, ...m, g: .16 }).add(K, kropka(1.95, .02, 15), '#2A0713', 0, 1.75, 0, { ...m, ...g0 }).add(K, tor(2.72, .4, 22, 6), Y, 0, .2, 0, { rx: 90, ...G, ...m, g: 0 }); kwiatek(k, K, m.in.clone().multiply(MX(1.75, .85, 2.15, 78, 34)), .64);
      k.add(K, waz([[-1.1, 2.1, -1.5], [-1.9, 3.1, -2.3], [-3, 2.5, -2.7], [-3.5, 1, -2.4]], [1.35, 1, .55, .22], 7, 8, { kr: 1 }), R1, 0, 0, 0, { ...G, ...m, g: .1 }).add(K, kulka(1, 1, 1, 8), Y, -3.55, .6, -2.35, { ...M, ...m }); }
    // lewa ręka na biodrze
    k.add(K, waz([[-2.2, 4.1, .2], [-3.9, 3.6, .3], [-3.4, 2.5, 1.7]], [.95, .85, .75], 6, 8, { kr: 1 }), C, 0, 0, 0, { ...G, g: .06 }).add(K, ball(1.5, 1.35, 1.5, 8), Y, -2.95, 2.35, 2.3, G).add(K, tor(.72, .26, 11, 4), W1, -3.2, 2.42, 1.95, { ry: 25, g: 0 });
    // muchomory i kurka; kropki to płaskie kopułki na kapeluszu
    const grzyb = (m, r, h, c, kr) => { const o = { in: m }; k.add('Tosty', lathe([[.5 * r, -.9], [.4 * r, h * .5], [.34 * r, h]], 9), '#FFF3DC', 0, 0, 0, { ...G, ...o, g: .1 }).add('Tosty', lathe([[0, h + .02], [.8 * r, h - .1], [1.02 * r, h + .1], [.98 * r, h + .42 * r], [.68 * r, h + .78 * r], [.3 * r, h + .92 * r], [0, h + .94 * r]], 16), c, 0, 0, 0, { ...G, ...o, g: .06 }); for (let i = 0; i < kr; i++) { const a = i * 2.4 + .5, t = i ? .55 + (i % 3) * .2 : 0; k.add('Tosty', kropka(.33 * r, .23 * r), '#FFFFFF', 0, 0, 0, { in: m.clone().multiply(MX(sin(a) * sin(t) * r, h + .1 + cos(t) * r * (i ? .84 : .865), cos(a) * sin(t) * r, t * 52, a / RAD)).multiply(MX(0, -.12 * r, 0)), ...g0 }); } };
    grzyb(MX(.1, .05, -.4, 4, 0, -5), 1.8, 1.15, '#F2384C', 9); grzyb(MX(-1.2, -.1, .65, 16, 0, 20), 1, .95, '#FFB81F', 0); grzyb(MX(1.25, -.15, .6, 14, 0, -20), 1.08, .75, '#8A4FD0', 6);
    // prawa ręka z łopatą
    k.add('Dzwignia', waz([[-.5, .1, -.1], [.95, -.35, .55], [1.35, .1, 1.75]], [.95, .85, .75], 6, 8, { kr: 1 }), C, 0, 0, 0, { ...G, g: .06 }).add('Dzwignia', tor(.72, .26, 11, 4), W1, 1.35, .15, 1.85, { rx: -20, g: 0 }).add('Dzwignia', ball(1.5, 1.4, 1.4, 8), Y, 1.35, .4, 2.3, G);
    k.add('Dzwignia', cyl(.2, .2, 5.2, 6), '#B9773F', 1.4, .1, 2.55, { rz: -4, ...G }).add('Dzwignia', waz([[1.55, 2.3, 2.55], [1.6, 3.1, 2.6], [1.68, 4.1, 2.6], [1.72, 4.8, 2.6]], [[.14, .32], [.16, .98], [.13, .86], [.05, .2]], 6, 8, { B: [1, 0, 0], kr: 1 }), '#D7E3EE', 0, 0, 0, M);
  }, { Korpus: ['', 0, 0, 0], Tosty: ['', 0, 9.1, -.6], Dzwignia: ['', 2.7, 4.1, .3] }),
  /* ================ dyniarka: OGRÓD, armata na dynie: strach na wróble z wyszczerzoną dynią zamiast głowy. Kości jak ogorek: Lufa (głowa z lufą w paszczy) obraca się, unosi o 24° i cofa przy strzale */
  dyniarka: () => n(k => {
    const O = '#FF7A2A', ST = '#FFC636', K1 = '#C22640', K2 = '#A31D38', D = '#8C5A33', D2 = '#5B3320', C = '#241A2C', g0 = { ...G, g: 0 }, U = 'Podstawa', H = 'Lufa';
    // laweta: koła, belka z tyłu, sterta słomy
    k.add(U, loft([[0, 3.2, 2.9], [.5, 2.9, 2.6], [1.1, 1.9, 1.7], [1.5, 0, 0]], 14), '#E8A33C', 0, 0, .2, { g: .16 }); for (let i = 0; i < 9; i++) { const a = i * .7 + .35, r = 2.2; k.add(U, waz([[cos(a) * r * .6, .7, sin(a) * r * .55], [cos(a) * r * 1.15, .75, sin(a) * r], [cos(a) * r * 1.5, .25 + i % 3 * .3, sin(a) * r * 1.35]], [.2, .17, .05], 2, 4, { kr: 1 }), i % 2 ? ST : '#F2B91E', 0, 0, .2, g0); }
    for (const s of [1, -1]) koloWozu(k, U, s * 2.95, 1.75, -.2, 1.75, D, D2, s); k.add(U, cyl(.3, .3, 5.6, 7), D2, 0, 1.75, -.2, { rz: 90, ...g0 }); belka(k, U, [0, 2.1, -.6], [0, .45, -4.3], .5, .4, D, { g: .1 }, 8); k.add(U, rbox(1.6, .6, .8, .2, 1), D2, 0, .35, -4.3, g0);
    // tułów w kraciastej koszuli, rękawy i słomiane dłonie
    k.add(U, loft([[1.2, 1.5, 1.2], [1.7, 1.95, 1.6], [2.7, 2.05, 1.7], [3.5, 1.75, 1.45], [4, 1, .9]], 15, { d: 0 }), K1, 0, 0, 0, { ...G, g: .16 }); for (const y of [1.95, 2.85]) k.add(U, loft([[y - .2, 1.85, 1.5], [y - .1, 2.1, 1.75], [y + .1, 2.1, 1.75], [y + .2, 1.85, 1.5]], 15, { d: 0, g: 0 }), K2, 0, 0, 0, g0); for (const x of [-1.05, 0, 1.05]) k.add(U, waz([[x, 1.5, sqrt(1 - (x / 2) ** 2) * 1.62], [x, 2.5, sqrt(1 - (x / 2) ** 2) * 1.76], [x * .9, 3.45, sqrt(1 - (x / 2) ** 2) * 1.55]], [[.06, .15]], 3, 5, { kr: 1, B: [1, 0, 0] }), x ? K2 : ST, 0, 0, 0, g0);
    for (const s of [1, -1]) {
      k.add(U, waz([[s * 1, 3.25, 0], [s * 2.6, 3.95, .15], [s * 4, 3.85, .45]], [.62, .6, .72], 5, 8, { kr: 1 }), K1, 0, 0, 0, { ...G, g: .08 }); for (const t of [.3, .62]) k.add(U, tor(.66, .1, 11, 4), K2, s * mix(1.4, 4, t), 3.55 + sin(t * 3) * .38, .1 + t * .3, { ry: 90, rz: s * (22 - t * 34), ...g0 });
      for (const [a, b, l] of [[-34, .1, 1.05], [-8, .45, 1.25], [20, .2, 1.15], [48, -.2, .95]]) k.add(U, waz([[s * 3.9, 3.85, .45], [s * (4.2 + cos(a * RAD) * .3), 3.85 + sin(a * RAD) * .4, .5 + b * .5], [s * (4.2 + cos(a * RAD) * l * .75), 3.85 + sin(a * RAD) * l, .5 + b]], [.2, .19, .06], 3, 4, { kr: 1 }), ST, 0, 0, 0, g0);
    }
    // głowa z dyni: świecące, wściekłe oczy i zęby wycięte w skórce, w paszczy lufa z małą dynią
    const DY = [6.3, 5, 5.6, 10], f = dyniaZ(6.3, 5, 5.6, 10, 0), y0 = 1.45, T = { in: MX(0, y0, 0) }; k.add(H, dynia(...DY, 4, 10), O, 0, 0, 0, { ...G, ...T, g: .14 });
    for (const s of [1, -1]) {
      const P = [[.32, .28], [1.05, .12], [1.85, .3], [2.2, .95], [2.05, 1.6], [1.35, 1.32], [.6, .85]], m = (P, q) => gladko(P.map(([x, y]) => [s * x, y]), q, .35);
      k.add(H, latka(m(P.map(([x, y]) => [mix(1.3, x, 1.16), mix(.8, y, 1.2)]), 16), f, .1, 3), D2, 0, 0, 0, { ...T, ...g0 }).add(H, latka(m(P, 16), f, .17, 3), '#FFD23A', 0, 0, 0, { ...T, ...L }).add(H, kropka(.15, .06, 7), '#FFFFFF', s * 1.1 + .16, .92, f(s * 1.1 + .16, .92) + .22, { rx: 74, ...T, ...L }).add(H, latka(elipsa(s * 1.1, .7, .44, .5, 12), f, .22, 1), C, 0, 0, 0, { ...T, ...g0 });
      for (const [Z, c] of [[[[.7, -.35], [1.2, -.4], [1.42, -.85], [1.78, -1.05], [1.5, -1.75], [.7, -2]], [1.1, -1.15]], [[[1.42, -.85], [1.7, -.35], [2.45, .02], [2.35, -.8], [2.02, -1.4], [1.78, -1.05]], [1.95, -.6]]]) k.add(H, latka(Z.map(([x, y]) => [s * x, y]), f, .04, 2, [s * c[0], c[1]]), C, 0, 0, 0, { ...T, ...g0 });
    }
    k.add(H, lathe([[1.3, 1.4], [1.35, 2.9], [1.65, 3.05], [1.72, 3.75], [1.5, 3.95], [1.2, 3.9], [1.12, 3], [0, 2.9]], 22), '#3A3745', 0, .45, 0, { rx: 90, ...M }).add(H, dynia(2, 1.75, 2, 7, 2, 5), '#FF8A3D', 0, .45, 3.55, { rx: 20, ...G }).add(H, waz([[0, 1.2, 3.75], [.1, 1.55, 3.95], [.35, 1.7, 4]], .13, 3, 4, { kr: 1 }), '#2F8743', 0, 0, 0, g0);
    // słomiany kapelusz na bakier, łata i ogonek dyni; słoma zamiast włosów
    { const m = { in: MX(.1, y0 + 2.12, -.45, -14, 0, -7) }; k.add(H, lathe([[0, -.1], [1.8, -.12], [3, -.42], [3.15, -.28], [3, -.12], [1.85, .2], [1.72, 1.2], [1.35, 1.6], [0, 1.65]], 20), ST, 0, 0, 0, { ...G, ...m, g: .14 }).add(H, lathe([[1.92, .14], [1.95, .4], [1.86, .62], [1.8, .62]], 20), K1, 0, 0, 0, { ...G, ...m, g: 0 }).add(H, waz([[0, 1.5, 0], [.05, 2.1, 0], [.35, 2.5, .05]], [.34, .26, .3], 4, 6, { kr: 1 }), '#2F8743', 0, 0, 0, { ...m, ...g0 }).add(H, rbox(.85, .7, .2, .08, 1), '#2F6FE0', .75, .95, 1.5, { ry: 26, rx: -10, ...m, ...g0 }); }
    for (const s of [1, -1]) for (const [x, y, z, a] of [[2.1, 1.85, .7, .5], [2.35, 1.5, -.1, .15], [2.2, 1.6, -.9, -.4]]) k.add(H, waz([[s * x, y0 + y, z], [s * (x + .65), y0 + y - .15, z + a * .6], [s * (x + 1), y0 + y - .8, z + a]], [.17, .16, .04], 3, 4, { kr: 1 }), '#F2B91E', 0, 0, 0, g0);
  }, { Podstawa: ['', 0, 0, 0], Lufa: ['', 0, 4.2, 0] }),
  /* ================ dmuchawa: OGRÓD, dmuchawa do liści na stercie jesiennych liści. Kości jak wiatrak: Glowka obraca się, Smigla kręci się w paszczy (oś Z) */
  dmuchawa: () => n(k => {
    const F = '#8A4FD0', F2 = '#4A46A8', C = '#241A2C', g0 = { ...G, g: 0 }, U = 'Podstawa', H = 'Glowka', LI = ['#FF8A3D', '#FFC42E', '#E4483F', '#B9773F', '#FF7A2A', '#F2B91E'];
    // sterta liści i harmonijkowa szyja
    k.add(U, loft([[0, 4.3, 4.2], [.45, 4.1, 4], [1.2, 3.1, 3], [1.9, 1.9, 1.9], [2.2, 0, 0]], 15), '#C98A4B', 0, 0, 0, { ...G, g: .2 });
    for (let i = 0; i < 26; i++) { const a = i * 2.4, r = 1.35 + (i / 26) * 2.75, y = r > 3.1 ? mix(1.1, .35, (r - 3.1) / 1.1) : mix(2, 1.15, (r - 1.35) / 1.75); k.add(U, lisc(1.02 + (i * 7 % 5) * .09, .3), LI[i % 6], cos(a) * r, y + .12, sin(a) * r, { ry: i * 77, rx: sin(a) * 30 + (i * 13 % 9 - 4) * 4, rz: -cos(a) * 30 + (i * 11 % 9 - 4) * 4, ...g0 }); }
    k.add(U, lathe([[1.5, 1.2], [1.2, 1.7], [1.62, 2.05], [1.2, 2.4], [1.62, 2.75], [1.2, 3.1], [1.62, 3.45], [1.2, 3.8], [1.62, 4.15], [1.25, 4.5], [1.3, 5.4]], 16), '#2A2F3E', 0, 0, 0, { ...G, g: 0 });
    // głowa: silnik z oczami jak u żaby, żółte wargi, śmigło w gardle
    k.add(H, ball(6.2, 5.9, 4.6, 20), F, 0, .45, -2.15, { ...G, g: .16 }).add(H, lathe([[2.1, -1.6], [2.55, .1], [2.75, 1.55], [2.8, 1.9]], 28), F, 0, 0, 0, { rx: 90, ...G, g: .1 }).add(H, tor(2.62, .48, 30, 9), '#FFC42E', 0, 0, 2.05, { ...G, g: .08 }).add(H, lathe([[0, .12], [1.7, .12], [2.2, .5], [2.3, 1.2], [2.38, 2]].reverse(), 25), C, 0, 0, 0, { rx: 90, ...g0 });
    k.add('Smigla', lathe([[0, .75], [.36, .55], [.62, .1], [.62, -.4]].reverse(), 13), '#FFC636', 0, 0, 0, { rx: 90, ...G, g: 0 }); for (let i = 0; i < 5; i++) { const a = i * PI * .4, c = cos(a), s = sin(a); k.add('Smigla', waz([[c * .4, s * .4, 0], [c * 1.15 - s * .15, s * 1.15 + c * .15, 0], [c * 1.95 - s * .5, s * 1.95 + c * .5, 0]], [[.08, .3], [.09, .62], [.07, .5]], 4, 6, { B: [-s * .82, c * .82, .57], kr: 1 }), i ? '#FFFDF6' : '#F2384C', 0, 0, 0, g0); }
    for (const s of [1, -1]) k.add(H, rbox(1.05, 1.35, .5, .22, 2), '#FFFDF6', s * .56, 1.95, 2.2, { rz: -s * 4, rx: 8, ...G, g: .04 });
    for (const s of [1, -1]) galka(k, H, MX(s * 1.42, 3.02, .55, 0, s * 6), s, 1.32, { te: '#8FC94A', zez: 9, wd: 12, lid: F2, ot: 30, lt: 17, brew: C, bk: 21, bg: 1.15 });
    // policzki nadęte od dmuchania
    for (const s of [1, -1]) k.add(H, ball(1.9, 2, 2.3, 10), F, s * 2.8, -.15, -.2, { ...G, g: .06 }).add(H, kulka(.4, .95, .95, 8), '#FF7AC8', s * 3.66, -.1, .05, { ry: -s * 12, ...g0 });
    // rączka jak kucyk, rozrusznik z linką, korek paliwa, wlot powietrza z tyłu
    k.add(H, waz([[0, 3, -2.8], [0, 4.1, -3.5], [0, 3.6, -4.9], [0, 1.6, -5.2], [0, .5, -4.2]], [.42, .46, .46, .44, .4], 13, 7, { kr: 1 }), C, 0, 0, 0, g0).add(H, rbox(.5, 1.1, .5, .16, 1), '#F2384C', 0, 2.6, -4.72, { rx: -8, ...g0 });
    k.add(H, lathe([[0, -.3], [1.4, -.3], [1.45, .1], [1.2, .35], [.5, .4], [0, .55]], 15), '#FFC42E', 2.7, 1, -2.3, { rz: -90, ry: 8, ...G }).add(H, waz([[3.15, 1, -2.35], [3.75, .4, -2.2], [3.7, -.8, -2]], .1, 5, 4, { kr: 1 }), '#FFFDF6', 0, 0, 0, g0).add(H, waz([[3.7, -.95, -2.6], [3.7, -.95, -1.4]], .27, 1, 6, { kr: 1 }), '#F2384C', 0, 0, 0, g0);
    k.add(H, lathe([[.8, -.3], [.85, .3], [.6, .45], [0, .45]], 9), '#F2384C', -2.6, 1.6, -2.4, { rz: 68, ry: -8, ...g0 }); k.add(H, lathe([[1.25, -.3], [1.3, .1], [1.05, .22], [1, .1], [0, .1]], 17), '#FFC42E', 0, -1.15, -3.95, { rx: -90 - 24, ...G }); for (const x of [-.55, 0, .55]) k.add(H, szpara(.3, 1.7 - abs(x) * .9, .06), C, x, -1.24, -4.05, { ry: 180, rx: 24, ...g0 });
    k.add(H, lisc(1.05, .25), '#FF8A3D', 1.93, -1.73, 2.5, { rx: 80, ry: 24, rz: 14, ...g0 });
  }, { Podstawa: ['', 0, 0, 0], Glowka: ['', 0, 7.4, 0], Smigla: ['Glowka', 0, 0, .95] }),
  /* ================ grill: OGRÓD, zrzędliwy grill: paszcza z żarem między misą a uchyloną pokrywą, kiełbasa zamiast języka. Kości jak czajnik: Pokrywka podskakuje */
  grill: () => n(k => {
    const R1 = '#E2344A', R2 = '#A31D38', S = '#C4D0DE', N = '#2A2F3E', WD = '#B9773F', T = '#FFF3DC', g0 = { ...G, g: 0 }, U = 'Korpus', H = 'Pokrywka';
    // nogi: z przodu buty, z tyłu kółka; popielnik
    for (const s of [1, -1]) { belka(k, U, [s * 1.9, 3.6, 1.3], [s * 3, .5, 2.5], .27, .25, S, M, 8); k.add(U, ball(1.5, 1, 1.9, 9), N, s * 3.05, .46, 2.75, { ry: s * 22, ...G }); belka(k, U, [s * 1.9, 3.6, -1.4], [s * 2.6, 1.1, -2.7], .27, .25, S, M, 8); k.add(U, tor(.78, .3, 16, 6), N, s * 3.05, 1.1, -2.75, { ry: 90, ...g0 }).add(U, lathe([[0, -.22], [.62, -.2], [.62, .2], [0, .34]], 12), '#FFC636', s * 3.05, 1.1, -2.75, { rz: -s * 90, ...M }); }
    k.add(U, cyl(.2, .2, 6.4, 6), S, 0, 1.1, -2.75, { rz: 90, ...M }).add(U, lathe([[0, 1.15], [1.5, 1.2], [1.95, 1.75], [1.8, 1.8], [1.4, 1.45], [0, 1.4]], 16), S, 0, 0, 0, M).add(U, cyl(.3, .3, 1.4, 7), S, 0, 2, 0, M);
    // misa z żarem, rusztem i dolnymi zębami
    k.add(U, lathe([[0, 2.35], [1.5, 2.45], [2.9, 3.1], [3.8, 4.35], [4.1, 5.7], [4.32, 5.85], [4.32, 6.15], [4.1, 6.25], [3.8, 6.1], [3.6, 5.5]], 34), R1, 0, 0, 0, { ...G, g: .24 }).add(U, kropka(3.65, .1, 18), '#2A0713', 0, 5.5, 0, g0);
    for (let i = 0; i < 11; i++) { const a = i * 2.4 + .4, r = .6 + sqrt(i / 11) * 2.7, c = ['#FF6A12', '#FFB45C', '#FF8A1E', '#E4541C'][i % 4]; k.add(U, ziarno(1.35, .95, 1.2, 6), c, sin(a) * r, 5.75, cos(a) * r, { ry: i * 50, rx: 14, ...L }); }
    for (const x of [-2.4, -1.2, 0, 1.2, 2.4]) belka(k, U, [x, 6.18, -sqrt(14.8 - x * x)], [x, 6.18, sqrt(14.8 - x * x)], .11, .11, S, M, 5);
    for (const [a, h] of [[-52, 1], [-33, 1.35], [-14, 1.1], [8, 1.35], [52, 1.05]]) k.add(U, zab(1.15, h, 7), T, sin(a * RAD) * 4.02, 6, cos(a * RAD) * 4.02, { ry: a, ...G, g: .05 });
    // kiełbasa wywalona jak język
    k.add(U, waz([[.9, 6.6, .4], [1.5, 6.75, 2.6], [1.95, 6.75, 4.2], [2.2, 6, 5]], [.55, .62, .64, .6], 8, 9, { kr: 2 }), '#B9312B', 0, 0, 0, { ...G, g: .05 }); for (const P of [...[[1.55, 7.38, 2.9], [1.8, 7.37, 3.75]].map(([x, y, z]) => [[x - .5, y - .16, z + .12], [x, y + .02, z], [x + .5, y - .2, z - .12]]), [[1.62, 6.8, 4.92], [2.1, 6.93, 4.99], [2.58, 6.66, 4.72]]]) k.add(U, waz(P, .1, 3, 4, { kr: 1 }), '#5B3320', 0, 0, 0, g0);
    for (const s of [1, -1]) k.add(U, waz([[s * 4.05, 5.3, -1.1], [s * 5, 5.25, -.8], [s * 5, 5.25, .8], [s * 4.05, 5.3, 1.1]], [.2, .3, .3, .2], 9, 6, { kr: 1 }), WD, 0, 0, 0, g0);
    // łopatka na uchwycie
    belka(k, U, [-5, 5.4, 0], [-4.95, 2.9, .1], .13, .13, S, M, 5); k.add(U, waz([[-4.95, 3, .1], [-4.9, 2.4, .12], [-4.85, 1.3, .15]], [[.09, .3], [.1, .72], [.08, .66]], 4, 7, { B: [0, 0, 1], kr: 1 }), S, 0, 0, 0, M); for (const z of [-.28, .28]) k.add(U, szpara(.16, .8, .06), N, -5, 1.9, z + .12, { ry: -90, ...g0 });
    // pokrywa uchylona do tyłu na zawiasie: górne zęby, oczy, rączka, wywietrznik
    const TT = MX(0, .2, -4, -15).multiply(MX(0, 0, 4)), t = { in: TT }; k.add(H, lathe([[4.12, 0], [4.32, .1], [4.32, .4], [4.12, .5], [3.95, 1.4], [3.2, 2.6], [1.9, 3.35], [0, 3.6]], 34), R1, 0, 0, 0, { ...G, ...t, g: .12 }).add(H, lathe([[0, 2.9], [2.5, 2.2], [3.6, 1], [4.12, 0]], 26), '#2A0713', 0, 0, 0, { ...t, ...g0 });
    for (const [a, h] of [[-58, .9], [-38, 1.3], [-19, 1.05], [0, 1.35], [19, 1.05], [40, 1.3], [58, .9]]) k.add(H, zab(1.15, h, 7), T, sin(a * RAD) * 3.98, .16, cos(a * RAD) * 3.98, { rx: 180, ry: 0, ...G, ...t, g: .05 });
    for (const s of [1, -1]) galka(k, H, TT.clone().multiply(MX(s * 1.42, 2.15, 2.6, 0, s * 12)), s, 1.3, { te: '#FFC42E', zez: 11, wd: 0, lid: R2, ot: 16, lt: 17, brew: N, bk: 22, bg: 1.4, by: .9, bz: .75 });
    for (const s of [1, -1]) k.add(H, cyl(.18, .22, .9, 6), S, s * 1.15, 3.75, -.35, { ...M, ...t }); k.add(H, waz([[-1.5, 4.25, -.35], [1.5, 4.25, -.35]], .34, 2, 7, { kr: 2 }), WD, 0, 0, 0, { ...G, ...t, g: 0 });
    { const m = { in: TT.clone().multiply(MX(0, 2.1, -3.05, -42)) }; k.add(H, lathe([[1.15, -.2], [1.2, .1], [1, .25], [0, .3]], 15), S, 0, 0, 0, { ...M, ...m }); for (let i = 0; i < 4; i++) k.add(H, kropka(.24, .02, 7), N, cos(i * 1.571) * .62, .3, sin(i * 1.571) * .62, { ...m, ...g0 }); }
    k.add(H, rbox(1.8, .7, .5, .16, 1), S, 0, -.02, -4.25, M);
  }, { Korpus: ['', 0, 0, 0], Pokrywka: ['', 0, 6.1, 0] }),
  /* ================ strzykawka: GABINET, strzykawka z igłą zamiast nosa i lusterkiem lekarza, stoi w misce z watą. Kości jak butelka */
  strzykawka: () => n(k => {
    const P = '#FF6FAE', Z = '#FFC42E', S = '#D7E3EE', N = '#241A2C', g0 = { ...G, g: 0 }, U = 'Podstawa', B = 'Butla', H = 'Glowka';
    // metalowa miska, wata, plaster i tłok
    k.add(U, loft([[-1.3, 3, 2.7], [-1.2, 3.4, 3.1], [-.45, 4.15, 3.85], [-.25, 4.45, 4.15], [-.18, 4.3, 4], [-.9, 3.4, 3.1], [-.95, 0, 0]], 22, { d: 0 }), S, 0, 0, 0, M); for (const [x, z, r] of [[-2.7, 1.5, 1.7], [2.6, 1.7, 1.9], [2.9, -1.3, 1.6], [-2.4, -1.9, 1.8], [-.4, 2.8, 1.5]]) k.add(U, ball(r, r * .85, r, 7), '#FFFFFF', x, -.45, z, { g: .25 });
    { const m = { in: MX(1.1, .05, 3.5, -38, 14, 12) }; k.add(U, rbox(2.3, .8, .16, .07, 1), '#FFB5A0', 0, 0, 0, { ...m, ...g0 }).add(U, box(.8, .62, .2), '#FFD3BA', 0, 0, .03, { ...m, ...g0 }); }
    k.add(U, lathe([[1.5, -1.1], [2.3, -.95], [2.45, -.6], [2.3, -.3], [.95, -.15], [.85, .1], [.85, 2]], 20), R, 0, 0, 0, { ...G, g: .1 });
    // szklany korpus z różowym lekiem, skrzydełka jak ręce na biodrach, podziałka i łapka
    k.add(B, pudlo(-3.75, -2.65, 3.75, -2.1, -1.25, 1.25, .26, .2, 2, 2), S, 0, 0, 0, M).add(B, lathe([[2.3, -2.2], [2.65, -2.1], [2.65, -1.8], [2.4, -1.7], [2.12, -1.68]], 24), S, 0, 0, 0, M).add(B, cyl(2.36, 2.36, 4.2, 34, true), '#D9FBFF', 0, .3, 0, { mat: 'szklo', g: 0 });
    k.add(B, lathe([[2.18, -1.45], [2.18, 1.75], [0, 1.75]], 34), P, 0, 0, 0, { ...G, g: .1 }).add(B, lathe([[2.22, -1.9], [2.22, -1.4], [0, -1.4]], 34), N, 0, 0, 0, g0); for (let i = 0; i < 5; i++) k.add(B, box(i % 2 ? .55 : .95, .16, .12), N, sin(-.72) * 2.4, -1.15 + i * .68, cos(-.72) * 2.4, { ry: -41, ...g0 });
    lapka(k, B, MX(0, .1, 0, 0, 6), 1.25, '#FFFFFF', .22, 2.36); for (const [a, y, r] of [[.9, 1.1, .5], [1.25, .3, .36], [.75, -.9, .42], [2.7, .6, .5], [3.5, -.6, .4]]) k.add(B, kulka(r, r, r, 6), '#FFFFFF', sin(a) * 2.2, y, cos(a) * 2.2, L);
    k.add(B, lathe([[2.35, 2.3], [2.7, 2.4], [2.7, 2.8], [2, 3], [1.4, 3.4]], 24), S, 0, 0, 0, M);
    // głowa: nos z igły, złośliwy uśmiech, lusterko na opasce
    const e = [2.65, 2.4, 2.45], f = (x, y) => e[2] * sqrt(max(.02, 1 - (x / e[0]) ** 2 - ((y - .3) / e[1]) ** 2)); k.add(H, ball(2 * e[0], 2 * e[1], 2 * e[2], 18), Z, 0, .3, 0, G);
    { const m = { in: MX(0, .2, 2.1, -9) }; k.add(H, lathe([[1.05, 0], [.95, .5], [.62, .85], [.5, 1.35], [0, 1.4]], 13), '#46B4FF', 0, 0, 0, { rx: 90, ...G, ...m }).add(H, cyl(.14, .2, 1.7, 7), '#E9EFF5', 0, 0, 2.15, { rx: 90, ...m, ...M }).add(H, lathe([[0, -.4], [.34, -.16], [.3, .2], [0, .75]], 8), '#FF7AC8', 0, -.25, 3, { ...m, ...L }); }
    { const V = [], F = [], n = 14; for (let i = 0; i <= n; i++) { const x = mix(-2.05, 2.05, i / n), g = -.82 + .14 * x * x, w = sqrt(max(0, 1 - (x / 2.05) ** 2)); for (const t of [0, .5, 1]) { const y = g - w * t; V.push(x, y, f(x, y) + .05); } } for (let i = 0; i < n; i++) for (const j of [0, 1]) { const a = i * 3 + j; F.push(a, a + 1, a + 4, a, a + 4, a + 3); } k.add(H, siatka(V, F), '#8E1F2E', 0, 0, 0, g0); } for (const [x, h] of [[-1.25, .5], [-.72, .62], [-.2, .5], [.32, .66], [.84, .5], [1.3, .55]]) k.add(H, zab(.52, h, 5), W, x, -.6 - (1.4 - abs(x)) * .1, f(x, -.7) + .02, { rx: 172, ...G, g: 0 });
    for (const s of [1, -1]) galka(k, H, MX(s * 1.18, 1.4, 1.42, 0, s * 10), s, 1.14, { te: '#8A4FD0', zez: 10, wd: 12, lid: '#E5A800', ot: 30, lt: 16, brew: '#5B3320', bk: 20, bg: 1.15 });
    k.add(H, waz(krzywa(t => { const a = t * PI * 2, y = 1.65 + .75 * cos(a), q = sqrt(1 - ((y - .3) / e[1]) ** 2); return [e[0] * q * sin(a), y, e[2] * q * cos(a)]; }, 18), [[.1, .24]], 24, 5, { k: [0, 0], B: [0, 1, 0] }), N, 0, 0, 0, g0); { const m = { in: MX(0, 2.62, 1.45, -34) }; k.add(H, lathe([[0, -.12], [.85, -.1], [.98, .08], [.88, .2], [.45, .06], [0, 0]], 22), S, 0, 0, 0, { rx: 90, ...m, ...M }).add(H, kropka(.19, .04, 7), N, 0, 0, .03, { rx: 90, ...m, ...g0 }); }
    k.add(H, lathe([[1, -.3], [1.05, .1], [.8, .3], [0, .34]], 12), '#46B4FF', 0, .4, -2.3, { rx: -90, ...G });
  }, { Podstawa: ['', 0, 1.3, 0], Butla: ['', 0, 5, 0], Glowka: ['', 0, 9, 0] }),
  /* ================ lampa: GABINET, lampa zabiegowa: dwie wielkie żarówki to oczy, małe żarówki to zęby, uchwyt to nos. Kości jak laser */
  lampa: () => n(k => {
    const T = '#2A8FA6', T2 = '#1D3B33', S = '#D7E3EE', N = '#241A2C', Z = '#FFC42E', g0 = { ...G, g: 0 }, U = 'Podstawa', H = 'Glowka';
    // podstawa na pięciu kółkach, słup z kablem i pudełko z guzikiem
    for (let i = 0; i < 5; i++) { const a = i * PI * .4 + PI / 2, c = cos(a), s = sin(a); k.add(U, waz([[c * .5, 1.25, s * .5], [c * 2.2, 1.1, s * 2.2], [c * 3.7, .95, s * 3.7]], [[.36, .55], [.32, .46], [.26, .36]], 3, 7, { B: [-s, 0, c], kr: 1 }), T, 0, 0, 0, { ...G, g: .15 }).add(U, tor(.32, .2, 11, 5), N, c * 3.75, .5, s * 3.75, { ry: i * 40, ...g0 }).add(U, kulka(.4, .4, .5, 6), Z, c * 3.75, .5, s * 3.75, { ry: i * 40, ...M }); }
    k.add(U, lathe([[1.5, .75], [1.6, 1.1], [1.2, 1.6], [.6, 1.9], [.46, 2.2], [.46, 3.7]], 16), S, 0, 0, 0, M).add(U, lathe([[.7, 3.5], [.95, 3.7], [.95, 4.1], [.7, 4.3], [0, 4.3]], 14), T, 0, 0, 0, G);
    k.add(U, waz(krzywa(t => { const a = t * 15, r = .72; return [cos(a) * r, 1.7 + t * 1.9, sin(a) * r]; }, 16), .14, 26, 4, { kr: 1 }), N, 0, 0, 0, g0);
    { const m = { in: MX(0, 2.7, 1.05, -8) }; k.add(U, pudlo(-.95, -.75, .95, .75, -.35, .35, .3, .14, 2, 1), Z, 0, 0, 0, { ...G, ...m }).add(U, lathe([[.42, .3], [.42, .5], [.25, .6], [0, .6]], 10), R, -.35, .05, 0, { rx: 90, ...m, ...G }); for (const y of [.25, -.2]) k.add(U, kropka(.17, .06, 6), y > 0 ? '#5DBB74' : '#FF5A2E', .45, y, .36, { rx: 90, ...m, ...L }); }
    // czasza na widełkach
    k.add(H, waz([[3.5, .1, -.25], [3.8, -1.5, -.45], [2.5, -3, -.5], [0, -3.55, -.35], [-2.5, -3, -.5], [-3.8, -1.5, -.45], [-3.5, .1, -.25]], [.26, .32, .34, .42, .34, .32, .26], 20, 7), S, 0, 0, 0, M); for (const s of [1, -1]) k.add(H, lathe([[0, -.38], [.7, -.4], [.75, .1], [.5, .35], [0, .4]], 12), Z, s * 3.6, .1, -.25, { rz: -s * 90, ...G });
    const TT = MX(0, 0, 0, -15), t = { in: TT }; k.add(H, lathe([[0, -1.9], [1, -1.82], [2.2, -1.25], [3.1, -.2], [3.45, .65], [3.55, .95], [3.4, 1.15], [3.1, 1.05], [2.95, .7]], 32), T, 0, 0, 0, { rx: 90, ...G, ...t, g: .1 }).add(H, kropka(3.05, .06, 26), '#EAF7FF', 0, 0, .78, { rx: 90, ...t, ...g0 }).add(H, tor(3.3, .22, 32, 6), Z, 0, 0, 1.08, { ...t, ...G, g: 0 });
    // uśmiech z żarówek
    k.add(H, tor(1.95, .56, 22, 6, PI * .82), N, 0, .55, .84, { rz: -164, s: [1, 1, .22], ...t, ...g0 }); for (const s of [1, -1]) k.add(H, kulka(1.12, 1.12, .24, 9), N, s * 1.87, 0, .84, { ...t, ...g0 }); for (let i = 0; i < 7; i++) { const a = (i - 3) * 20.5 * RAD; k.add(H, kulka(.62, .78, .6, 8), i === 5 ? '#FFB45C' : '#FFF3B0', sin(a) * 1.95, .55 - cos(a) * 1.95, 1, { rz: (i - 3) * 20.5, ...t, ...L }); }
    for (const s of [1, -1]) galka(k, H, TT.clone().multiply(MX(s * 1.2, .98, .88, 0, s * 4)), s, 1.18, { bialko: '#FFF6D8', sw: 1, te: '#FF8A3D', zez: 9, wd: 6, lid: T, ot: 28, lt: 15, brew: N, bk: 20, bg: 1.15 });
    k.add(H, lathe([[.62, 0], [.5, .35], [.42, 1.1], [.55, 1.45], [.5, 1.75], [0, 1.85]], 13), '#FF6B5E', 0, -.12, .8, { rx: 90, ...t, ...G }).add(H, kulka(.95, .95, .55, 10), '#FF1F38', 0, -.12, 2.58, { ...t, ...L });
    // tył: żebra chłodzenia i śruba
    for (let i = 0; i < 6; i++) { const a = i * PI / 3 + .3; const m = TT.clone().multiply(new THREE.Matrix4().makeRotationZ(a)).multiply(new THREE.Matrix4().makeBasis(new THREE.Vector3(0, 1, 0), new THREE.Vector3(.88, 0, .475), new THREE.Vector3(.475, 0, -.88)).setPosition(1.75, 0, -1.45)); k.add(H, szpara(.34, 1.1, .1), T2, 0, 0, 0, { in: m, ...g0 }); } k.add(H, lathe([[.8, -.2], [.85, .15], [.55, .35], [0, .38]], 12), Z, 0, 0, -1.85, { rx: -90, ...t, ...G });
  }, { Podstawa: ['', 0, 0, 0], Glowka: ['', 0, 7.8, 0] }),
  /* ================ stozkarka: GABINET, wyrzutnia kołnierzy „cone of shame”: maszyna sama siedzi obrażona w kołnierzu, zapas czeka z tyłu. Kości jak laser */
  stozkarka: () => n(k => {
    const F = '#8A4FD0', F2 = '#4A46A8', O = '#FF8A3D', O2 = '#B9773F', S = '#D7E3EE', N = '#241A2C', Z = '#FFC42E', g0 = { ...G, g: 0 }, U = 'Podstawa', H = 'Glowka';
    // szafka na kółkach: tabliczka z kotem w kołnierzu, czerwony guzik, korba, taśma ostrzegawcza
    k.add(U, pudlo(-2.9, .8, 2.9, 4, -2.3, 2.3, .8, .4, 3, 2), F, 0, 0, 0, { ...G, g: .2 }); for (const s of [1, -1]) for (const z of [1, -1]) k.add(U, tor(.36, .22, 12, 5), N, s * 2.3, .56, z * 1.7, { ry: 90, ...g0 }).add(U, kulka(.7, .45, .45, 7), Z, s * 2.3, .56, z * 1.7, M);
    for (let i = 0; i < 7; i++) k.add(U, box(.8, .5, .12), i % 2 ? N : Z, -2.4 + i * .8, 1.28, 2.3, g0);
    { const m = { in: MX(-.75, 2.75, 2.32) }; k.add(U, pudlo(-1.35, -.95, 1.35, .95, -.08, .1, .35, .07, 2, 1), '#FFFDF6', 0, 0, 0, { ...m, ...g0 }).add(U, latka([[-.95, .62], [.95, .62], [.42, -.62], [-.42, -.62]], () => 0, .13, 1), '#8FE3FF', 0, 0, 0, { ...m, ...g0 }).add(U, kulka(.95, .8, .2, 8), N, 0, -.05, .16, { ...m, ...g0 }); for (const s of [1, -1]) k.add(U, zab(.36, .44, 4), N, s * .3, .2, .16, { rz: -s * 14, ry: 45, s: [1, 1, .5], ...m, ...g0 }).add(U, kropka(.09, .03, 5), '#FFC636', s * .18, 0, .25, { rx: 90, ...m, ...L }); }
    k.add(U, lathe([[.85, -.1], [.9, .15], [.68, .2]], 15), S, 1.75, 2.75, 2.3, { rx: 90, ...M }).add(U, lathe([[.66, 0], [.66, .3], [.4, .46], [0, .48]], 14), R, 1.75, 2.75, 2.35, { rx: 90, ...G });
    k.add(U, cyl(.24, .24, .9, 7), S, 3.2, 2.5, -.3, { rz: 90, ...M }).add(U, waz([[3.6, 2.5, -.3], [3.65, 3.2, .3], [3.65, 3.9, .75]], .2, 3, 6, { kr: 1 }), S, 0, 0, 0, M).add(U, waz([[3.6, 3.9, .75], [4.5, 3.9, .75]], .33, 1, 7, { kr: 1 }), R, 0, 0, 0, g0); for (const y of [1.6, 2.3, 3]) k.add(U, szpara(.34, 3.2, .06), F2, 0, y, -2.3, { ry: 180, rz: 90, ...g0 });
    k.add(U, lathe([[2, 3.9], [2.05, 4.2], [1.3, 4.4], [1.1, 4.9]], 18), S, 0, 0, 0, M);
    // głowa kota-maszyny obrażona na cały świat, uszy przygniecione kołnierzem
    const TT = MX(0, 0, 0, -14), t = { in: TT }, f = (x, y) => .25 + 1.9 * sqrt(max(.02, 1 - (x / 2.2) ** 2 - (y / 2) ** 2)); k.add(H, ball(4.4, 4, 3.8, 16), O, 0, 0, .25, { ...G, ...t });
    for (const x of [-.55, 0, .55]) k.add(H, latka(elipsa(x, 1.5 - abs(x) * .15, .15, .42, 8, -x * 14), f, .05, 1), O2, 0, 0, 0, { ...t, ...g0 }); k.add(H, latka(elipsa(0, -.85, 1.05, .72, 14), f, .06, 2), '#FFF3DC', 0, 0, 0, { ...t, ...g0 }).add(H, kulka(.62, .42, .4, 7), '#FF4F93', 0, -.32, f(0, -.32) + .12, { ...t, ...g0 });
    k.add(H, waz([[-.75, -1.28, f(-.75, -1.28) + .06], [-.35, -.98, f(-.35, -.98) + .08], [0, -.9, f(0, -.9) + .08], [.35, -.98, f(.35, -.98) + .08], [.75, -1.28, f(.75, -1.28) + .06]], .1, 8, 5, { kr: 1 }), N, 0, 0, 0, { ...t, ...g0 }).add(H, zab(.34, .5, 5), W, .42, -.98, f(.42, -1) + .08, { rx: 178, ...t, ...G, g: 0 });
    for (const s of [1, -1]) { galka(k, H, TT.clone().multiply(MX(s * .98, .55, 1.32, 0, s * 10)), s, .98, { te: '#8FC94A', zez: 9, wd: 9, lid: O2, ot: 17, lt: 13, brew: N, bk: 19, bg: 1.15 }); for (const [y, a] of [[-.55, 8], [-.95, -10]]) k.add(H, waz([[s * .9, y, 1.88], [s * 1.6, y + a * .012, 2.12], [s * 2.4, y + a * .035, 2.05]], [.07, .06, .02], 3, 4, { kr: 1 }), N, 0, 0, 0, { ...t, ...g0 }); k.add(H, waz([[s * 1, 1.25, .75], [s * 1.6, 1.85, 1.05], [s * 2.05, 1.95, 1.75]], [[.28, .72], [.24, .55], [.07, .12]], 4, 7, { B: [s * .6, -.6, .5], kr: 1 }), O, 0, 0, 0, { ...t, ...g0 }); }
    // kołnierz z niebieskim brzegiem i zatrzaskami
    k.add(H, lathe([[1.75, -1.15], [3.65, 2.35], [3.72, 2.5], [3.55, 2.52], [1.6, -1.0]], 30), '#F4F7FB', 0, 0, 0, { rx: 90, ...G, ...t, g: 0 }).add(H, tor(3.62, .2, 32, 6), '#46B4FF', 0, 0, 2.45, { ...t, ...g0 }).add(H, tor(1.95, .26, 20, 5), '#46B4FF', 0, 0, -.95, { ...t, ...g0 });
    for (const [a, z] of [[62, 1.6], [62, .4], [50, 1], [180, 1.2]]) { const r = 1.75 + (z + 1.15) * .543 + .04; k.add(H, kulka(.42, .42, .3, 7), a > 90 ? '#46B4FF' : Z, cos(a * RAD) * r, sin(a * RAD) * r, z, { ...t, ...g0 }); }
    // zapas kołnierzy nadziany na podajnik
    for (let i = 0; i < 3; i++) k.add(H, lathe([[1.3, -1.75 - i * .72], [2.45, -.35 - i * .72], [2.32, -.3 - i * .72], [1.2, -1.6 - i * .72], [1.3, -1.75 - i * .72]].map(([a, b]) => [a, b - .55]), 20), i % 2 ? '#8FE3FF' : '#F4F7FB', 0, 0, 0, { rx: 90, ...G, ...t, g: 0 }); k.add(H, cyl(.95, .95, 3.2, 14), S, 0, 0, -2.3, { rx: 90, ...t, ...M }).add(H, lathe([[0, -.02], [1.2, 0], [1.25, .3], [.9, .5], [0, .55]], 14), F, 0, 0, -3.8, { rx: -90, ...t, ...G }); k.add(H, lathe([[1.15, -2.2], [1.2, -1.6]], 14), S, 0, 0, 0, M);
  }, { Podstawa: ['', 0, 0, 0], Glowka: ['', 0, 6.9, 0] }),
  /* ================ termometr: GABINET, przeziębiona armata z termometrem w ustach, szalikiem i okładem z lodu; dookoła zużyte chusteczki. Kości jak ogorek */
  termometr: () => n(k => {
    const F = '#8FE3C8', F2 = '#5CC4A6', K = '#2F6FE0', S = '#D7E3EE', N = '#241A2C', Z = '#FFC42E', g0 = { ...G, g: 0 }, U = 'Podstawa', H = 'Lufa';
    // laweta z sercem, koła, zgniecione chusteczki
    k.add(U, loft([[.75, 1.5, 1.7], [1, 1.95, 2.1], [2.2, 2, 2.1], [2.9, 1.7, 1.7], [3.2, .9, .9]], 16, { e: 3 }), K, 0, 0, -.1, { ...G, g: .2 }); belka(k, U, [0, 1.9, -1.4], [0, .5, -4.1], .5, .42, K, { ...G, g: .1 }, 9); k.add(U, ball(1.1, 1, 1.1, 8), Z, 0, .5, -4.1, G);
    for (const s of [1, -1]) { k.add(U, tor(1.32, .42, 22, 7), N, s * 2.55, 1.74, 0, { ry: 90, ...g0 }).add(U, lathe([[0, -.3], [1.05, -.35], [1.05, .15], [.7, .3], [.55, .55], [0, .7]], 17), Z, s * 2.55, 1.74, 0, { rz: -s * 90, ...G, g: .06 }).add(U, kulka(.7, .35, .7, 8), '#F2384C', s * 3.2, 1.74, 0, { rz: 90, ...g0 }); for (let i = 0; i < 5; i++) k.add(U, kropka(.17, .1, 6), W, s * 2.88, 1.74 + cos(i * 1.257) * .78, sin(i * 1.257) * .78, { rz: -s * 90, ...M }); }
    { const m = { in: MX(0, 1.95, 2.02, 4) }; k.add(U, lathe([[0, -.1], [.95, -.1], [1, .08], [.85, .2], [0, .2]], 18), '#FFFDF6', 0, 0, 0, { rx: 90, ...m, ...g0 }).add(U, kulka(.62, .62, .3, 7), '#F2384C', .23, .17, .22, { rz: -38, ...m, ...g0 }).add(U, kulka(.62, .62, .3, 7), '#F2384C', -.23, .17, .22, { rz: 38, ...m, ...g0 }).add(U, kam(.4, .45, 7), '#F2384C', 0, -.07, .22, { s: [1, 1, .38], ...m, ...g0 }); }
    for (const [x, z, r, a] of [[-3.3, 2.6, .85, 0], [2.6, 3.1, .7, 2], [-1.7, 3.6, .55, 4]]) k.add(U, bryla((x, y, z) => hypot(x, y, z) - .9 - .16 * sin(4.3 * x + a) * sin(4.7 * y + 1) * sin(4.1 * z + a), [-1.3, -1.3, -1.3], [1.3, 1.3, 1.3], .62), '#FFFFFF', x, r * .8, z, { s: [r, r * .85, r], g: .3 });
    // lufa: pękata, z ustami; w środku gardło i język
    k.add(H, lathe([[0, -3.3], [1.2, -3.15], [2.1, -2.4], [2.5, -1.1], [2.42, .4], [2.15, 1.5], [2.2, 2.05]], 28), F, 0, 0, 0, { rx: 90, ...G, g: .12 }).add(H, tor(2, .46, 28, 8), F2, 0, 0, 2.15, { ...G, g: .08 }).add(H, lathe([[1.72, 2.2], [1.45, 1.5], [0, 1.2]], 22), '#8E1F2E', 0, 0, 0, { rx: 90, ...g0 });
    k.add(H, waz([[-.2, -1.05, 1.4], [-.35, -1.15, 2.4], [-.5, -1.75, 3], [-.55, -2.5, 2.95]], [[.2, .7], [.24, .8], [.22, .8], [.15, .5]], 7, 9, { B: [1, .1, 0], kr: 2 }), '#FF7AC8', 0, 0, 0, { ...G, g: 0 });
    // wielki termometr w kąciku ust: czerwona bańka, słupek i podziałka
    { const m = { in: MX(.7, .1, 1.7, -6, 36) }; k.add(H, waz([[0, 0, 0], [0, 0, 3.1]], .46, 1, 11, { kr: 2 }), '#FFFFFF', 0, 0, 0, { ...m, ...g0 }).add(H, ball(1.5, 1.5, 1.5, 12), '#F2384C', 0, 0, 3.55, { ...m, ...g0 }).add(H, waz([[0, .4, .6], [0, .4, 3.2]], [.14, .16], 1, 5, { kr: 1 }), '#F2384C', 0, 0, 0, { ...m, ...g0 }); for (let i = 0; i < 5; i++) k.add(H, box(i % 2 ? .28 : .42, .08, .1), N, .27, .37, .75 + i * .5, { rz: -36, ...m, ...g0 }); }
    // chore oczy, gorące policzki, krople potu
    for (const s of [1, -1]) { galka(k, H, MX(s * 1.25, 2.42, 1.12, 0, s * 6), s, 1.36, { te: '#FF6B5E', tyl: s > 0, za: 21, zez: 11, wd: s > 0 ? 0 : 9, lid: F2, ot: s > 0 ? 8 : 24, lt: -10, brew: N, bk: -21, bg: 1.1, by: .99 }); k.add(H, kulka(1.2, .95, .4, 9), '#FF5A4E', s * 2.02, .15, 1.22, { ry: s * 62, ...g0 }).add(H, lathe([[0, -.4], [.32, -.16], [.26, .2], [0, .7]], 8), '#7CC4E4', s * 2.32, 1.0 + s * .2, -.1 + s * .3, { rz: s * 24, ...g0 }); }
    // okład z lodu i szalik w paski
    k.add(H, lathe([[1.1, 0], [1.6, .2], [1.68, .6], [1.25, 1.05], [.6, 1.2], [.55, 1.45], [.8, 1.55], [.75, 1.8], [0, 1.85]], 20), '#46B4FF', 0, 2.25, -1.25, { rx: -14, rz: 7, ...G, g: .1 }).add(H, lathe([[.62, 1.2], [.85, 1.3], [.85, 1.75], [.7, 1.88], [0, 1.9]], 14), W, 0, 2.25, -1.25, { rx: -14, rz: 7, ...g0 });
    k.add(H, tor(2.42, .52, 26, 7), '#F2384C', 0, 0, -1.65, { ...G, g: .06 }); for (let i = 0; i < 7; i++) if (i !== 5) k.add(H, tor(2.42, .56, 3, 6, .22), W, 0, 0, -1.65, { rz: i * 51.4 + 12, ...g0 }); k.add(H, ball(1.15, 1.1, 1.3, 8), '#F2384C', -2.35, .95, -1.75, { ...G, g: .06 }); for (const P of [[[-2.4, 1.05, -1.8], [-2.85, 1.6, -2.35], [-3.2, 1.5, -2.95], [-3.65, 2, -3.45]], [[-2.4, .8, -1.8], [-2.95, .85, -2.3], [-3.15, .42, -2.8], [-3.55, .4, -3.25]]]) k.add(H, waz(P, [[.2, .4], [.2, .6], [.18, .64], [.16, .62]], 6, 6, { B: [.45, 1, .1], kr: 1 }), '#F2384C', 0, 0, 0, g0);
    k.add(H, lathe([[.75, -.2], [.8, .1], [.5, .35], [0, .4]], 11), Z, 0, 0, -3.2, { rx: -90, ...M });
  }, { Podstawa: ['', 0, 0, 0], Lufa: ['', 0, 4.3, 0] }),
  /* ================ pigularka: GABINET, buteleczka na tabletki: zęby z kapsułek, wielkie pigułki wyskakują górą (Tosty), Dzwignia = ręka z zakrętką zdjętą jak kapelusz */
  pigularka: () => n(k => {
    const O = '#FF8A3D', O2 = '#FF6B35', N = '#241A2C', V = '#8A4FD0', g0 = { ...G, g: 0 }, K = 'Korpus', RR = 3.12;
    for (const s of [1, -1]) k.add(K, ball(2.3, 1.5, 3.2, 10), W, s * 1.5, .75, .95, { ry: s * 14, ...G, g: .1 }).add(K, loft([[0, 1.12, 1.55], [.42, 1.18, 1.65], [.5, 1, 1.4]], 13, { d: 0 }), V, s * 1.5, 0, .95, { ry: s * 14, ...g0 });
    // butelka z szyjką i etykietą
    k.add(K, lathe([[0, .75], [2.4, .75], [2.95, .95], [RR, 1.4], [RR, 5.9], [2.95, 6.55], [2.45, 6.85], [2.45, 7.1], [2.65, 7.2], [2.65, 7.45], [2.45, 7.55], [2.65, 7.7], [2.65, 7.95], [2.3, 8.05], [2.2, 7.3]], 32), O, 0, 0, 0, { ...G, g: .18 }).add(K, kropka(2.3, .02, 18), '#8E1F2E', 0, 7.42, 0, g0);
    k.add(K, etykieta(RR + .07, 78, 1.75, 6, .55, 24), '#FFFDF6', 0, 0, 0, g0).add(K, etykieta(RR + .09, 79, 1.62, 1.9, .13, 16), V, 0, 0, 0, g0).add(K, etykieta(RR + .09, 79, 5.85, 6.13, .13, 16), V, 0, 0, 0, g0);
    // mina: szeroki uśmiech, zęby to kapsułki
    const na = (a, y, d = 0) => MX(sin(a * RAD) * (RR + .1 + d), y, cos(a * RAD) * (RR + .1 + d), 0, a), f = (x, y) => sqrt(max(.1, (RR + .1) ** 2 - x * x));
    k.add(K, latka(gladko([[-1.95, 3.6], [0, 3.35], [1.95, 3.6], [1.75, 2.75], [.95, 2.2], [0, 2.05], [-.95, 2.2], [-1.75, 2.75]], 22, .4), f, .03, 3), '#8E1F2E', 0, 0, 0, g0).add(K, latka(elipsa(.1, 2.42, .85, .3, 12), f, .07, 2), '#FF7AC8', 0, 0, 0, g0);
    [-30, -18, -6, 6, 18, 30].forEach((a, i) => pigulka(k, K, .32, 1.05, ['#F2384C', '#46B4FF', '#FFC42E'][i % 3], '#FFFFFF', { in: na(a, 3.2 + abs(a) * .006, .02), g: 0 }, 0, 0, 0, 9));
    for (const s of [1, -1]) galka(k, K, MX(s * 1.2, 4.85, 2.42, 0, s * 13), s, 1.16, { te: '#46C878', zez: 9, wd: 14, lid: O2, ot: 32, lt: 15, brew: N, bk: 20, bg: 1.15 }); k.add(K, kulka(.8, .6, .5, 8), O, 0, 4.05, 3.3, g0);
    // tył: dwie etykietki i łapka
    k.add(K, etykieta(RR + .07, 42, 2.2, 5.4, .4, 14), '#FFFDF6', 0, 0, 0, { ry: 180, ...g0 }); lapka(k, K, MX(0, 4.2, 0, 0, 180), 1.25, V, .16, RR + .07); for (const [y, w] of [[3, 34], [2.55, 26]]) k.add(K, etykieta(RR + .1, w, y - .1, y + .1, .1, 8), N, 0, 0, 0, { ry: 180, ...g0 });
    // lewa ręka na biodrze
    k.add(K, waz([[-2.9, 3.6, .3], [-4.5, 3.1, .5], [-3.9, 1.9, 1.7]], [.46, .44, .42], 7, 7, { kr: 1 }), O2, 0, 0, 0, { ...G, g: 0 }).add(K, ball(1.4, 1.25, 1.4, 8), W, -3.5, 1.75, 2.1, G).add(K, tor(.55, .2, 11, 5), W, -3.8, 1.92, 1.75, { ry: 35, ...g0 });
    // pigułki
    pigulka(k, 'Tosty', .98, 3.6, '#FFFFFF', '#F2384C', { rz: 28, rx: -10, g: .06 }, -.95, .75, .25); pigulka(k, 'Tosty', .9, 3.2, '#FFC42E', '#46B4FF', { rz: -34, rx: 16, g: .06 }, 1.05, .45, -.2); k.add('Tosty', lathe([[0, -.46], [.85, -.42], [1.12, -.28], [1.12, .28], [.85, .42], [0, .46]], 18), '#FF7AC8', .35, 1.35, .95, { rx: 62, rz: -14, ...G }).add('Tosty', box(1.5, .1, .16), '#FF4F93', .38, 1.53, 1.38, { rx: 62, rz: -14, ry: 0, ...g0 }).add('Tosty', ball(1.7, 1.7, 1.7, 9), '#46C878', -.1, .2, -1.25, G);
    // prawa ręka unosi zakrętkę
    k.add('Dzwignia', waz([[-.3, 0, 0], [1, -.35, .5], [1.1, .5, 1.45]], [.46, .44, .42], 7, 7, { kr: 1 }), O2, 0, 0, 0, { ...G, g: 0 }).add('Dzwignia', tor(.55, .2, 11, 5), W, 1.1, .58, 1.5, { rx: 80, ...g0 }).add('Dzwignia', ball(1.4, 1.25, 1.35, 8), W, 1.12, 1.05, 1.65, G);
    { const m = { in: MX(1.08, 1.62, 1.7, 14, 0, -14) }; k.add('Dzwignia', lathe([[1.25, 0], [1.34, .12], [1.34, 1], [1.2, 1.2], [0, 1.25]], 22), W, 0, 0, 0, { ...m, ...G, g: .1 }).add('Dzwignia', kropka(1.26, -.3, 16), '#C4D0DE', 0, .02, 0, { rx: 180, ...m, ...M }); for (let i = 0; i < 12; i++) k.add('Dzwignia', box(.16, .8, .14), '#D7E3EE', sin(i * PI / 6) * 1.35, .56, cos(i * PI / 6) * 1.35, { ry: i * 30, ...m, ...g0 }); }
  }, { Korpus: ['', 0, 0, 0], Tosty: ['', 0, 8, 0], Dzwignia: ['', 3, 3.9, .2] }),
  /* ================ sprej: GABINET, spray na pchły, który sam nie może wytrzymać własnego smrodu: klamerka na nosie, łzy, zielone opary. Kości jak czajnik: Pokrywka (przycisk) podskakuje */
  sprej: () => n(k => {
    const F = '#8FC94A', V = '#8A4FD0', V2 = '#33307A', S = '#D7E3EE', N = '#241A2C', P = '#FF4F93', g0 = { ...G, g: 0 }, K = 'Korpus', H = 'Pokrywka', RR = 3.02;
    // puszka: metalowe obręcze, kopuła, fioletowy pas z przekreśloną pchłą
    k.add(K, lathe([[2.6, 0], [2.95, .1], [3.12, .3], [3.12, .55], [RR, .7]], 30), S, 0, 0, 0, M).add(K, lathe([[RR, .65], [RR, 6.75], [2.95, 6.85]], 30), F, 0, 0, 0, { ...G, g: .16 }).add(K, lathe([[2.95, 6.75], [3.1, 6.9], [3.1, 7.15], [2.85, 7.3], [2.3, 7.85], [1.65, 8.1], [1.6, 8.4], [0, 8.4]], 30), S, 0, 0, 0, M);
    k.add(K, lathe([[RR + .02, .55], [RR + .08, .64], [RR + .08, 2.72], [RR + .02, 2.8]], 30), V, 0, 0, 0, g0).add(K, lathe([[RR + .06, 2.72], [RR + .13, 2.8], [RR + .13, 2.98], [RR + .06, 3.06]], 30), '#FFC42E', 0, 0, 0, g0);
    { const m = { in: MX(0, 1.82, RR + .1) }; k.add(K, lathe([[0, -.1], [1, -.1], [1.05, .05], [0, .1]], 20), '#FFFDF6', 0, 0, 0, { rx: 90, ...m, ...g0 }).add(K, kulka(.78, 1.05, .3, 9), N, .06, -.04, .1, { rz: -18, ...m, ...g0 }).add(K, kulka(.5, .42, .3, 7), N, -.14, .5, .1, { ...m, ...g0 }); for (const s of [1, -1]) for (const [y, q] of [[.2, 24], [-.25, -18]]) k.add(K, box(.5, .13, .1), N, s * .5, y, .12, { rz: s * q, ...m, ...g0 }); k.add(K, tor(.88, .13, 20, 5), '#F2384C', 0, 0, .16, { ...m, ...g0 }).add(K, cyl(.11, .11, 1.7, 5, true), '#F2384C', 0, 0, .24, { rz: 45, ...m, ...g0 }); }
    // mina: łzawiące oczy, nos ściśnięty klamerką, wstrzymany oddech
    for (const s of [1, -1]) {
      galka(k, K, MX(s * 1.2, 5.65, 2.3, 0, s * 13), s, 1.2, { te: '#FF6FAE', za: 23, zez: 13, wd: 10, lid: '#4FB35A', ot: s > 0 ? 18 : 34, lt: s > 0 ? 16 : 6, brew: V2, bk: s > 0 ? 24 : 4, bg: 1.25, by: s > 0 ? .98 : 1.16 });
      k.add(K, ball(1.75, 1.6, 1.3, 9), F, s * 1.6, 3.95, 2.35, { ry: s * 34, ...G, g: .05 }).add(K, kulka(.85, .6, .26, 8), '#FF8A5C', s * 1.98, 3.95, 2.86, { ry: s * 38, ...g0 }).add(K, lathe([[0, -.42], [.34, -.16], [.28, .2], [0, .72]], 8), '#7CC4E4', s * 2.32, 4.95, 2.3, { rz: s * 8, ry: s * 40, ...g0 });
    }
    k.add(K, waz([[-.7, 3.45, 2.98], [-.35, 3.62, 3.06], [0, 3.42, 3.08], [.35, 3.62, 3.06], [.7, 3.45, 2.98]], .11, 8, 5, { kr: 1 }), N, 0, 0, 0, g0).add(K, ball(1.35, 1.5, 1.5, 10), '#FF9F87', -.12, 4.6, 3.05, G);
    // klamerka w poprzek: dwie deseczki i sprężyna
    { const m = { in: MX(.35, 4.62, 3.85, 0, 13, -13) }; for (const s of [1, -1]) k.add(K, waz([[-.75, s * .2, 0], [.2, s * .27, 0], [.75, s * .22, 0], [2.3, s * .58, 0]], [[.2, .36], [.24, .4], [.24, .4], [.19, .36]], 5, 7, { B: [0, 0, 1], kr: 1 }), '#DDA05E', 0, 0, 0, { ...m, ...g0 }).add(K, waz([[.62, s * .3, .45], [-.1, s * .52, .45], [-.45, s * .5, .1]], .1, 4, 4, { kr: 1 }), S, 0, 0, 0, { ...m, ...M }); k.add(K, tor(.36, .13, 14, 6), S, .62, 0, .42, { ...m, ...M }); }
    // opary: kłęby u podstawy i wijące się smugi
    for (const [x, z, r] of [[-2.9, 1.9, 2.1], [3, 1.7, 1.9], [2.4, -2.5, 2.2], [-2.4, -2.4, 2], [-3.7, .1, 1.7], [3.7, -.4, 1.6]]) k.add(K, ball(r, r * .8, r, 7), r > 1.75 ? '#7BD07C' : '#46C878', x, r * .32, z, { ...G, g: .15 });
    for (const [x, z, h, s] of [[-3.95, .3, 6.2, 1], [4, -.2, 7, -1], [1.6, -3.6, 6.4, 1]]) k.add(K, waz(krzywa(t => [x + s * sin(t * 8) * .55 * (.4 + t * .6), .7 + t * h, z + cos(t * 6) * .16], 9), [[.16, .5], [.22, .8], [.22, .76], [.18, .66], [.14, .5], [.05, .1]], 13, 6, { B: [1, 0, .3], kr: 1 }), '#7BD07C', 0, 0, 0, g0);
    // różowy przycisk z dyszą
    k.add(H, lathe([[1.75, 0], [1.9, .15], [1.85, .9], [1.6, 1.75], [1.35, 1.95], [.6, 1.85], [0, 1.8]], 26), P, 0, 0, 0, { ...G, g: .12 }).add(H, lathe([[.62, -.3], [.62, .35], [.48, .5], [.32, .5], [.28, .3], [0, .3]], 13), W, 0, 1, 1.62, { rx: 90, ...G, g: 0 }).add(H, kropka(.3, .02, 8), N, 0, 1, 1.95, { rx: 90, ...g0 });
    for (let i = 0; i < 3; i++) k.add(H, waz([[-.75, 1.96, -.5 + i * .5], [0, 1.88, -.5 + i * .5], [.75, 1.96, -.5 + i * .5]], .09, 3, 4, { kr: 1 }), '#A31D38', 0, 0, 0, g0);
  }, { Korpus: ['', 0, 0, 0], Pokrywka: ['', 0, 8.35, 0] }),
  /* ================ mrowka: OGRÓD, złodziejka z pikniku: serwetka w kratkę na głowie, plastikowy widelec zamiast włóczni */
  mrowka: () => n(k => {
    const B = '#C22640', B2 = '#8E1F2E', N = '#241A2C', O = '#FF8A3D', F = '#FFC42E', WI = '#2F6FE0', g0 = { ...G, g: 0 }, C = 'Cialo';
    // odwłok uniesiony do tyłu, tułów, nogi w butach
    k.add(C, lathe([[0, -1.6], [.42, -1.42], [.92, -.7], [1.06, .05], [.84, .8], [.4, 1.15], [0, 1.2]], 14), B2, 0, 1.45, -1.65, { rx: 108, ...G, g: .1 }).add(C, lathe([[.82, -.82], [1.02, -.74], [1.12, -.34], [.94, -.22]], 14), B, 0, 1.45, -1.65, { rx: 108, ...g0 }).add(C, lathe([[.98, .08], [1.12, .2], [1.03, .56], [.8, .66]], 14), B, 0, 1.45, -1.65, { rx: 108, ...g0 }).add(C, ball(1.2, 1.15, 1.4, 9), B2, 0, 1.3, -.3, G);
    for (const s of [1, -1]) for (const [z0, z1, z2] of [[-.1, .35, .75], [-.55, -.8, -1.1]]) k.add(C, waz([[s * .35, 1.2, z0], [s * 1.25, 1.75, z1], [s * 1.85, .3, z2]], [.17, .16, .12], 6, 5, { kr: 1 }), B2, 0, 0, 0, g0).add(C, kulka(.52, .36, .7, 6), N, s * 1.88, .17, z2 + .08, g0);
    // głowa: serwetka w kratkę z węzłem, szczypce, zawadiacki uśmiech
    k.add(C, ball(2.8, 2.45, 2.4, 14), B, 0, 2.4, .95, { ...G, g: .08 }); const S = { in: MX(0, 2.46, .9, -15) }; for (const s of [0, 1]) k.add(C, czepek(1.47, 1.3, 1.27, 74, 10, 3, s), s ? '#F2384C' : W, 0, 0, 0, { ...S, ...g0 });
    k.add(C, kulka(.55, .5, .5, 6), W, -1.18, 2.9, .3, g0); for (const [x, y, z, a] of [[-1.85, 3.35, .15, 1], [-1.92, 2.55, -.05, 0]]) k.add(C, waz([[-1.18, 2.9, .3], [(x - 1.18) / 2, (y + 2.9) / 2 + .1, z], [x, y, z]], [[.08, .12], [.09, .3], [.07, .34]], 3, 6, { B: [0, .5, 1], kr: 1 }), a ? '#F2384C' : W, 0, 0, 0, g0);
    for (const s of [1, -1]) {
      galka(k, C, MX(s * .64, 2.62, 1.62, 0, s * 9), s, .72, { te: null, za: 34, zez: 12, wd: 14, brew: N, bk: 24, bg: 1.3, by: 1, bz: .55, n: 16 });
      k.add(C, waz([[s * .5, 1.75, 1.75], [s * .92, 1.42, 2.25], [s * .3, 1.2, 2.72]], [.24, .2, .05], 5, 6, { kr: 1 }), O, 0, 0, 0, g0);
      k.add(C, waz([[s * .5, 3.4, .95], [s * .85, 4.35, .8], [s * 1.6, 4.55, 1.2]], .13, 5, 5, { kr: 1 }), F, 0, 0, 0, g0).add(C, kulka(.55, .55, .55, 6), F, s * 1.65, 4.56, 1.23, g0);
    }
    k.add(C, kulka(.95, .42, .5, 7), N, 0, 1.78, 1.98, g0).add(C, box(.3, .24, .2), W, 0, 1.9, 2.18, g0);
    // ręce: jedna na biodrze, druga trzyma widelec
    k.add(C, waz([[-.45, 1.4, .1], [-1.35, 1.35, .45], [-.95, .85, .95]], .15, 5, 5, { kr: 1 }), B2, 0, 0, 0, g0).add(C, kulka(.5, .46, .5, 6), N, -.92, .84, .98, g0);
    k.add(C, waz([[.45, 1.4, .1], [1.35, 1.1, .6], [1.95, 1.75, 1.2]], .15, 5, 5, { kr: 1 }), B2, 0, 0, 0, g0).add(C, kulka(.56, .5, .56, 6), N, 1.98, 1.82, 1.28, g0);
    { const m = { in: MX(1.98, 2.05, 1.3, 4, 0, -9) }; k.add(C, waz([[0, -1.7, 0], [0, 1.1, 0]], [.15, .13], 1, 6, { kr: 1 }), WI, 0, 0, 0, { ...m, ...g0 }).add(C, waz([[0, .85, 0], [0, 1.2, 0], [0, 1.55, 0], [0, 1.9, 0]], [[.12, .14], [.13, .36], [.13, .54], [.11, .53]], 4, 7, { B: [1, 0, 0], kr: 1 }), WI, 0, 0, 0, { ...m, ...g0 }); for (const x of [-.38, 0, .38]) k.add(C, waz([[x, 1.75, 0], [x, 2.75, .04]], [.13, .06], 1, 5, { kr: 1 }), WI, 0, 0, 0, { ...m, ...g0 }); }
    zmniejsz(k, .82);
  }, { Cialo: ['', 0, 0, 0] }),
  /* ================ pchla: GABINET, pchła-skoczek: dwie sprężyny w trampkach zamiast nóg, kły, słomka w paski i pelerynka hrabiego */
  pchla: () => n(k => {
    const B = '#C98A4B', B2 = '#7A4A2A', N = '#241A2C', R1 = '#E2344A', g0 = { ...G, g: 0 }, C = 'Cialo';
    // tułów jak jajko, na brzuchu ciemne pierścienie
    k.add(C, ball(2.5, 2.9, 2.4, 15), B, 0, 2.75, 0, { ...G, g: .12 }); for (const y of [1.78, 2.2]) { const r = sqrt(1 - ((y - 2.75) / 1.45) ** 2); k.add(C, lathe([[1.25 * r, -.17], [1.31 * r, -.1], [1.36 * r, .08], [1.3 * r, .15]], 15), B2, 0, y, 0, { s: [1, 1, .96], ...g0 }); }
    // sprężyny i trampki
    for (const s of [1, -1]) { k.add(C, sprezyna(.36, 1.15, 3, .1, 6), '#C4D0DE', s * .62, 1.75, 0, { rx: 90, ...M }).add(C, ball(1.05, .85, 1.7, 9), R1, s * .68, .44, .22, { ry: s * 12, ...G }).add(C, loft([[0, .56, .88], [.22, .58, .9], [.27, .48, .8]], 10, { d: 0 }), W, s * .68, 0, .22, { ry: s * 12, ...g0 }).add(C, kulka(.62, .36, .5, 6), W, s * .8, .56, .86, { ry: s * 12, rx: 24, ...g0 }); }
    // oczy szalone (każde inne), kły i słomka
    for (const s of [1, -1]) {
      galka(k, C, MX(s * .6, 3.2, .85, 0, s * 9), s, s > 0 ? .8 : .66, { te: s > 0 ? '#FFD23A' : null, za: s > 0 ? 17 : 22, ta: 38, zez: 12, wd: 13, brew: N, bk: 22, bg: 1.35, by: 1.02, n: 16, tyl: 1 }); k.add(C, zab(.32, .6, 5), W, s * .42, 2.36, 1.14, { rx: 172, ...G, g: 0 });
      k.add(C, waz([[s * .4, 3.95, .3], [s * .62, 4.75, .1], [s * 1.2, 4.95, .5]], .1, 5, 5, { kr: 1 }), B2, 0, 0, 0, g0).add(C, kulka(.42, .42, .42, 6), R1, s * 1.24, 4.95, .53, g0);
      // łapki: górne straszą, dolne na biodrach
      k.add(C, waz([[s * 1.05, 2.5, .3], [s * 1.7, 2.3, .7], [s * 1.95, 3.1, .95]], .13, 5, 5, { kr: 1 }), B2, 0, 0, 0, g0); for (const a of [30, 0, -30]) k.add(C, zab(.2, .5, 4), N, s * (1.95 - a * .006), 3.08, .97, { rz: s * a, rx: 14, ...g0 }); k.add(C, waz([[s * .95, 1.95, .45], [s * 1.6, 1.75, .6], [s * 1.15, 1.45, .95]], .11, 4, 5, { kr: 1 }), B2, 0, 0, 0, g0);
    }
    k.add(C, kulka(1.15, .52, .5, 8), '#8E1F2E', 0, 2.36, 1.02, g0).add(C, waz([[.05, 2.32, 1.1], [.3, 2.05, 1.8], [.95, 1.95, 2.3]], .18, 5, 7, { kr: 1 }), W, 0, 0, 0, g0); for (const [x, y, z, a] of [[.17, 2.15, 1.53, 20], [.56, 1.99, 2.05, 48]]) k.add(C, cyl(.21, .21, .2, 8), '#F2384C', x, y, z, { rx: 90, ry: a, ...g0 });
    // pelerynka: wierzch czarny, podszewka czerwona, wysokie rogi kołnierza
    { const q = 8, p = 4, w = s => { const V = [], F = [], K = [[1.24, 3.7, .75], [1.3, 3, .1], [1.55, 2.2, -.12], [2.05, 1.2, -.25], [2.15, .95, -.28]]; for (let i = 0; i <= q; i++) { const u = i / q * 2 - 1, a = PI + u * (1.35 + (i % 2) * .06); for (const [r, y, d] of K) { const t = r + (s ? .06 : -.02) + (y < 1.5 ? (i % 2) * .16 : 0); V.push(sin(a) * t, y + abs(u) ** 3 * d, cos(a) * t); } } for (let i = 0; i < q; i++) for (let j = 0; j < p; j++) { const x = i * (p + 1) + j, y = x + p + 1; s ? F.push(x, y + 1, y, x, x + 1, y + 1) : F.push(x, y, y + 1, x, y + 1, x + 1); } return siatka(V, F); }; k.add(C, w(1), N, 0, 0, 0, g0).add(C, w(0), R1, 0, 0, 0, g0); }
    zmniejsz(k, .88);
  }, { Cialo: ['', 0, 0, 0] }),
  /* ================ kapsulka: GABINET, wściekła pigułka na krótkich nóżkach, garda jak u boksera */
  kapsulka: () => n(k => {
    const R1 = '#F2384C', R2 = '#A31D38', N = '#241A2C', B = '#46B4FF', g0 = { ...G, g: 0 }, C = 'Cialo', r = 1.85, f = (x, y) => { const h = 3.15, q = y < 2.75 ? sqrt(max(.02, (r * 1.05) ** 2 - (y - 2.75) ** 2)) : r * 1.05; return sqrt(max(.02, q * q - x * x)); };
    for (const s of [1, -1]) k.add(C, cyl(.42, .42, .8, 8), N, s * .85, .95, 0, g0).add(C, ball(1.35, 1, 1.95, 9), B, s * .92, .46, .3, { ry: s * 12, ...G }).add(C, loft([[0, .7, 1], [.26, .72, 1.03], [.32, .6, .9]], 11, { d: 0 }), W, s * .92, 0, .3, { ry: s * 12, ...g0 });
    pigulka(k, C, r, 4.9, R1, '#FFFFFF', { g: .12 }, 0, 3.2, 0, 20);
    // zaciśnięte zęby w białej połowie
    k.add(C, latka(gladko([[-1.2, 2.72], [0, 2.86], [1.2, 2.72], [1.3, 2.25], [.95, 1.82], [0, 1.74], [-.95, 1.82], [-1.3, 2.25]], 18, .4), f, .05, 3), N, 0, 0, 0, g0); for (const [y, h] of [[2.56, .4], [2.06, .38]]) for (let i = 0; i < 5; i++) { const x = (i - 2) * .43, w = y < 2.3 && abs(i - 2) === 2 ? .74 : 1; k.add(C, box(.36 * w, h * w, .22), W, x * (w < 1 ? .9 : 1), y + (w < 1 ? .06 : 0), f(x, y) + .02, { ry: x * 30, ...g0 }); }
    for (const s of [1, -1]) {
      galka(k, C, MX(s * .8, 3.95, 1.42, 0, s * 13), s, .92, { te: '#FFC42E', za: 25, zez: 12, wd: 13, lid: R2, ot: 28, lt: 16, brew: N, bk: 24, bg: 1.35, n: 17 });
      // rękawice bokserskie
      k.add(C, waz(s > 0 ? [[1.75, 2.7, .1], [2.5, 2.2, .7], [2.35, 2.75, 1.6]] : [[-1.75, 2.7, .1], [-2.6, 2.6, .5], [-2.45, 3.5, 1.1]], .24, 6, 6, { kr: 1 }), N, 0, 0, 0, g0); const [x, y, z] = s > 0 ? [2.2, 3.1, 1.95] : [-2.35, 3.95, 1.35]; k.add(C, ball(1.3, 1.3, 1.35, 10), B, x, y, z, G).add(C, ball(.62, .8, .7, 7), B, x - s * .55, y + .1, z + .28, { rz: s * 20, ...G }).add(C, tor(.42, .17, 11, 5), W, x + s * .06, y - .55, z - .22, { rx: 72, ...g0 });
    }
    zmniejsz(k, .92);
  }, { Cialo: ['', 0, 0, 0] }),
  /* ================ slimak: OGRÓD, zrzędliwy ślimak: idzie bokiem, więc od razu widać muszlę z zawijasem; ciężkie powieki, wąsy pod nosem */
  slimak: () => n(k => {
    const B = '#8FC94A', B2 = '#4FB35A', S = '#8A4FD0', S2 = '#FFC42E', N = '#241A2C', BR = '#7A4A2A', g0 = { ...G, g: 0 }, C = 'Cialo', KA = 52 * RAD, os = (d, y, b = 0) => [-sin(KA) * d + cos(KA) * b + .55, y, cos(KA) * d + sin(KA) * b - .35]; // os = punkt w układzie ciała: d do przodu, b w bok (ku muszli)
    // miękkie ciało: stopa z ogonem, szyja i głowa patrząca na wprost
    const [gx, , gz] = os(2.75, 0), f = (x, y, z) => { const u = x - .55, v = z + .35, d = -sin(KA) * u + cos(KA) * v, b = cos(KA) * u + sin(KA) * v; return max(.03 - y, zlej(zlej(elips(b, y - .25, d + .3, 1.35, .95, 4), kaps(x, y, z, os(1.9, .9), [gx, 2.55, gz + .1], 1.05, 1.1), .9), elips(x - gx, y - 2.3, z - gz - .3, 1.4, .95, 1.05), .4)); };
    k.add(C, bryla(f, [-3.6, -.4, -3.9], [4.6, 3.9, 3.9], .62), B, 0, 0, 0, { ...G, g: .18 });
    // muszla: rura zwinięta w spiralę, żółty zawijas na boku
    { const m = { in: MX(.85, 2.95, -.75, 0, -52, 22) }, D = t => 1.62 * (1 - t) ** .95, r = t => 1.32 * (1 - t) + .3, a = t => -1.15 + t * PI * 3.9, P = (t, d = 0, s = 0) => [t * 1.15 + s, sin(a(t)) * (D(t) + d), cos(a(t)) * (D(t) + d)];
      k.add(C, waz(krzywa(t => P(t), 17), Array.from({ length: 18 }, (_, i) => r(i / 17)), 24, 9, { B: [1, 0, 0], kr: 2 }), S, 0, 0, 0, { ...m, ...G, g: .1 }).add(C, ball(1.7, 2.6, 2.6, 8), S, -.45, 0, 0, { ...m, ...G });
      k.add(C, waz(krzywa(t => P(t * .97, 0, r(t * .97) * .98), 17), [.08, .3, .3, .24, .18, .12], 25, 5, { kr: 1 }), S2, 0, 0, 0, { ...m, ...g0 }); }
    // oczy na długich szypułkach
    for (const s of [1, -1]) {
      k.add(C, waz([[gx + s * .45, 3, gz], [gx + s * .7, 3.9, gz + .1], [gx + s * .98, 4.75, gz + .25]], [.36, .24, .28], 4, 6, { k: [0, 0] }), B, 0, 0, 0, g0);
      galka(k, C, MX(gx + s * 1.0, 5, gz + .4, 0, s * 5), s, .92, { te: '#FFC42E', za: 27, zez: 13, wd: 15, lid: B2, ot: 17, lt: 11, brew: BR, bk: 17, bg: 1.5, by: 1.02, n: 16, tyl: 1 });
    }
    // nos, wąsy, skrzywione usta
    { const z0 = gz + 1.35; k.add(C, kulka(.62, .5, .5, 7), '#FF8A5C', gx, 2.78, z0, g0); for (const s of [1, -1]) k.add(C, waz([[0, 2.45, z0 + .05], [s * .6, 2.4, z0], [s * 1.25, 1.85, z0 - .5]], [.26, .32, .08], 5, 6, { kr: 1 }), BR, gx, 0, 0, g0); k.add(C, waz([[-.6, 1.6, z0 - .45], [0, 1.82, z0 - .15], [.6, 1.6, z0 - .45]], .11, 5, 5, { kr: 1 }), N, gx, 0, 0, g0); }
    zmniejsz(k, .84);
  }, { Cialo: ['', 0, 0, 0] }),
  /* ================ kret: OGRÓD, kret-budowlaniec: kask z lampką, okulary jak denka od słoików, łapy do kopania */
  kret: () => n(k => {
    const B = '#7A4A2A', P = '#F2728C', Y1 = '#FFC42E', N = '#241A2C', T = '#FFF3DC', g0 = { ...G, g: 0 }, C = 'Cialo';
    // futro: gruszkowate ciało z ryjkiem
    const f = (x, y, z) => zlej(zlej(elips(x, y - 1.95, z + .1, 2.35, 1.95, 2.05), elips(x, y - 3.7, z - .1, 1.9, 1.7, 1.75), 1), kaps(x, y, z, [0, 3.05, 1.2], [0, 2.95, 2.6], .85, .5), .7);
    k.add(C, bryla(f, [-2.6, -.2, -2.4], [2.6, 5.6, 3.4], .73), B, 0, 0, 0, { g: .22 }).add(C, ball(3.1, 2.7, 1.5, 9), '#D29A57', 0, 1.65, 1.35, { g: .1 });
    for (const s of [1, -1]) { k.add(C, ball(1.5, .8, 2.1, 7), P, s * 1.15, .4, 1, { ry: s * 18, ...G }); for (const x of [-.4, 0, .4]) k.add(C, kulka(.44, .42, .62, 4), T, s * 1.4 + x, .34, 1.95, { ry: s * 18, ...g0 }); }
    // ryjek: nos, wąsiki, dwa zęby
    k.add(C, ball(1.15, .95, .95, 8), P, 0, 3.12, 3.15, G).add(C, rbox(.85, .8, .24, .1, 1), W, 0, 2.2, 2.66, { rx: -8, ...G }).add(C, box(.08, .66, .06), N, 0, 2.12, 2.8, { rx: -8, ...g0 }); for (const s of [1, -1]) for (const [y, e] of [[2.95, .25], [2.7, -.3]]) k.add(C, waz([[s * .36, y, 2.6], [s * 1.6, y + e, 2.75]], [.08, .03], 1, 4, { kr: 1 }), N, 0, 0, 0, g0);
    // okulary: grube oprawki, za szkłami wielkie oczy
    for (const s of [1, -1]) { const m = MX(s * .92, 3.95, 1.62, -6, s * 12); galka(k, C, m, s, .86, { te: '#46B4FF', za: 25, zez: 13, wd: 10, lid: '#5B3320', ot: 26, lt: 15, brew: N, bk: 24, bg: 1.5, by: 1.28, bz: .5, n: 16 }); k.add(C, tor(.98, .2, 14, 5), R, 0, 0, .16, { in: m, ...g0 }); } k.add(C, waz([[-.25, 4.05, 2.12], [0, 4.2, 2.2], [.25, 4.05, 2.12]], .15, 3, 5, { kr: 1 }), R, 0, 0, 0, g0);
    // kask z żebrem i lampką
    { const m = { in: MX(0, 4.75, -.15, -10) }; k.add(C, lathe([[2.05, -.3], [2.5, -.28], [2.52, -.08], [2.08, .06], [1.98, .55], [1.5, 1.2], [.8, 1.55], [0, 1.65]], 18), Y1, 0, 0, 0, { ...m, ...G, g: .1 }).add(C, waz([[0, .5, 1.98], [0, 1.35, 1.3], [0, 1.7, 0], [0, 1.35, -1.3], [0, .5, -1.98]], [[.14, .3]], 9, 6, { B: [1, 0, 0], kr: 1 }), '#E5A800', 0, 0, 0, { ...m, ...g0 }).add(C, lathe([[.5, -.35], [.62, .1], [.6, .3], [.48, .32], [.44, .1]], 12), '#8FA2B5', 0, .72, 1.95, { rx: 74, ...m, ...M }).add(C, kropka(.5, .16, 11), '#FFF0C8', 0, .76, 2.24, { rx: 74, ...m, ...L }); }
    // wielkie łapy z pazurami, uniesione do kopania
    for (const s of [1, -1]) {
      k.add(C, waz([[s * 1.6, 2.5, .3], [s * 2.6, 2.1, .7], [s * 2.75, 2.75, 1.35]], [.72, .62, .55], 5, 7, { kr: 1 }), B, 0, 0, 0, { g: .05 }); const m = { in: MX(s * 2.75, 3.15, 1.6, -18, s * 6, -s * 12) }; k.add(C, ball(1.75, 1.7, .9, 8), P, 0, 0, 0, { ...m, ...G }); for (const [x, y, a] of [[-.62, .5, 24], [-.22, .72, 8], [.22, .72, -8], [.62, .5, -24]]) k.add(C, zab(.44, 1.15, 5), T, x, y, .05, { rz: a, ...m, ...g0 });
    }
    zmniejsz(k, .88);
  }, { Cialo: ['', 0, 0, 0] }),
  /* ================ p_grzyb: pocisk krasnala, muchomor z wrzaskiem na trzonku */
  p_grzyb: () => n(k => {
    const g0 = { ...G, g: 0 }, Z = 'Rzecz', f = (x, y) => sqrt(max(.02, (.92 + (-.5 - y) * .12) ** 2 - x * x));
    k.add(Z, lathe([[0, -1.75], [.7, -1.7], [1.02, -1.3], [.94, -.5], [.84, .25]], 14), '#FFF3DC', 0, 0, 0, { ...G, g: .1 }).add(Z, lathe([[.7, .12], [1.42, .02], [1.6, .16], [1.54, .52], [1.15, 1.04], [.55, 1.34], [0, 1.42]], 18), '#F2384C', 0, 0, 0, { ...G, g: .06 });
    for (const [a, y, r, q] of [[0, 1.37, 0, .42], [20, .84, 1.27, .36], [90, .96, 1.17, .3], [160, .78, 1.32, .38], [235, .96, 1.17, .32], [305, .82, 1.29, .3]]) k.add(Z, kropka(q * 1.36, .34, 8), '#FFFFFF', 0, 0, 0, { in: MX(sin(a * RAD) * r, y, cos(a * RAD) * r, r ? 50 : 0, a).multiply(MX(0, -.19, 0)), ...g0 });
    for (const s of [1, -1]) k.add(Z, kulka(.4, .52, .22, 7), I, s * .37, -.55, f(.37, -.55) + .02, { ry: s * 22, ...g0 }).add(Z, box(.54, .14, .14), '#5B3320', s * .38, -.18, f(.38, -.2) + .06, { rz: s * 24, ry: s * 22, ...g0 }).add(Z, kropka(.09, .05, 5), '#FFFFFF', s * .32, -.46, f(.32, -.46) + .13, { rx: 90, ...L });
    k.add(Z, kulka(.5, .56, .24, 8), '#8E1F2E', 0, -1.17, f(0, -1.17) - .02, g0).add(Z, box(.26, .14, .12), W, 0, -.99, f(0, -.99) + .08, g0);
  }, { Rzecz: ['', 0, 0, 0] }),
  /* ================ p_dynia: pocisk dyniarki, dynia z wyszczerzoną gębą i ogonkiem */
  p_dynia: () => n(k => {
    const g0 = { ...G, g: 0 }, Z = 'Rzecz', f = dyniaZ(3.2, 2.6, 3, 8, 0); k.add(Z, dynia(3.2, 2.6, 3, 8, 4, 8), '#FF7A2A', 0, 0, 0, { ...G, g: .12 });
    k.add(Z, waz([[0, .9, 0], [.05, 1.45, 0], [.4, 1.75, .1]], [.3, .22, .24], 4, 6, { kr: 1 }), '#2F8743', 0, 0, 0, g0).add(Z, waz([[.1, 1.1, .1], [-.55, 1.35, .5], [-.95, 1.05, .8]], [[.06, .12], [.07, .42], [.05, .1]], 4, 6, { B: [.6, 0, .8], kr: 1 }), '#46C878', 0, 0, 0, g0);
    for (const s of [1, -1]) k.add(Z, latka([[.2, .15], [.95, .3], [.72, .78], [.42, .6]].map(([x, y]) => [s * x, y]), f, .03, 2), '#FFD23A', 0, 0, 0, L).add(Z, kropka(.13, .06, 6), I, s * .54, .42, f(.54, .42) + .05, { rx: 82, ...g0 });
    for (const [P, c] of [[[[-.95, -.12], [-.5, -.32], [-.32, -.12], [0, -.4], [0, -.95], [-.55, -.78]], [-.42, -.5]], [[[.95, -.12], [.5, -.32], [.32, -.12], [0, -.4], [0, -.95], [.55, -.78]], [.42, -.5]]]) k.add(Z, latka(P, f, .05, 2, c), '#FFD23A', 0, 0, 0, L);
  }, { Rzecz: ['', 0, 0, 0] }),
  /* ================ p_ptak: pocisk karmnika, ten sam bezczelny ptak w locie nurkowym, dziobem w +Z */
  p_ptak: () => n(k => {
    const P = '#46B4FF', P2 = '#2F6FE0', O = '#FF8A3D', N = '#241A2C', g0 = { ...G, g: 0 }, Z = 'Rzecz';
    k.add(Z, lathe([[0, -1.75], [.5, -1.45], [1.05, -.45], [1.12, .3], [.75, 1.15], [0, 1.52]], 16), P, 0, 0, 0, { rx: 90, ...G, g: .12 }).add(Z, ball(1.6, 1.15, 2.1, 8), '#FFFDF6', 0, -.42, .3, { ...G, g: 0 });
    k.add(Z, waz([[0, .02, 1.2], [0, .06, 1.8], [0, -.12, 2.35]], [[.26, .5], [.22, .36], [.05, .08]], 3, 7, { B: [1, 0, 0], kr: 1 }), O, 0, 0, 0, g0).add(Z, waz([[0, -.3, 1.2], [0, -.42, 1.75]], [[.14, .4], [.05, .1]], 1, 5, { B: [1, 0, 0], kr: 1 }), '#FF6B35', 0, 0, 0, g0);
    for (const s of [1, -1]) {
      galka(k, Z, MX(s * .5, .55, .78, -30, s * 22), s, .5, { te: null, za: 32, zez: 10, wd: 0, brew: N, bk: 22, bg: 1.25, by: .95, bz: .55, n: 12 });
      k.add(Z, waz([[s * .8, .1, .2], [s * 1.55, .42, -.4], [s * 2.3, .5, -1.25]], [[.16, .5], [.15, .68], [.05, .2]], 4, 6, { B: [s * .69, 0, .72], kr: 1 }), P2, 0, 0, 0, g0).add(Z, kulka(.32, .3, .5, 4), O, s * .35, -.8, -.75, { rx: -20, ...g0 });
    }
    k.add(Z, waz([[0, .05, -1.35], [0, .22, -2.05], [0, .42, -2.7]], [[.2, .3], [.12, .55], [.05, .72]], 3, 6, { B: [1, 0, 0], kr: 1 }), P2, 0, 0, 0, g0).add(Z, waz([[0, .95, .35], [.05, 1.5, 0], [0, 1.7, -.7]], [.16, .2, .04], 3, 5, { kr: 1 }), P2, 0, 0, 0, g0);
  }, { Rzecz: ['', 0, 0, 0] }),
  /* ================ p_stozek: pocisk stożkarki, kołnierz „cone of shame” z niebieskim brzegiem i zatrzaskami */
  p_stozek: () => n(k => {
    const Z = 'Rzecz', g0 = { ...G, g: 0 }, S = [[.8, -1.15], [2, 1.1]], q = (a, y) => .8 + (y + 1.15) * .533 + a;
    k.add(Z, lathe([[.74, -1.15], [q(.03, -1.15), -1.15], [q(.03, 1.05), 1.05], [q(-.06, 1.05), 1.1], [q(-.07, 1), 1], [q(-.07, -1.1), -1.1], [.74, -1.15]], 26), '#F4F7FB', 0, 0, 0, { ...G, g: .06 }).add(Z, tor(1.98, .15, 26, 6), '#46B4FF', 0, 1.08, 0, { rx: 90, ...g0 }).add(Z, tor(.82, .13, 16, 5), '#46B4FF', 0, -1.12, 0, { rx: 90, ...g0 });
    // zakładka z zatrzaskami i odciśnięta łapka
    for (const [y, a] of [[-.5, 0], [.1, 0], [.7, 0]]) k.add(Z, kulka(.32, .32, .16, 7), '#FFC42E', 0, y, q(.05, y), { rx: 28, ...g0 }); k.add(Z, waz([[.34, -1, q(.02, -1) - .07], [.44, 1, q(.02, 1) - .05]], .06, 1, 4, { kr: 1 }), '#8FE3FF', 0, 0, 0, g0);
    for (const [x, y, w] of [[0, -.1, .62], [-.36, .34, .25], [-.13, .52, .25], [.13, .52, .25], [.36, .34, .25]]) { const r = q(.03, y), a = PI + x / r; k.add(Z, kulka(w, w * .92, .14, 7), '#FF7AC8', sin(a) * r, y, cos(a) * r, { ry: a / RAD, rx: -28, ...g0 }); }
  }, { Rzecz: ['', 0, 0, 0] }),
  /* ================ p_termometr: pocisk armaty na termometry: szklana rurka z czerwonym słupkiem, bańka ma złą minę */
  p_termometr: () => n(k => {
    const Z = 'Rzecz', g0 = { ...G, g: 0 }, N = '#241A2C';
    k.add(Z, lathe([[.4, -1.3], [.52, -1.1], [.52, 1.75], [.4, 2.1], [.18, 2.28], [0, 2.32]], 13), '#FFFFFF', 0, 0, 0, { ...G, g: 0 }).add(Z, ball(1.7, 1.7, 1.7, 13), '#F2384C', 0, -1.75, 0, { ...G, g: .1 });
    k.add(Z, waz([[0, -1.1, .46], [0, 1.05, .46]], [[.12, .19]], 1, 6, { B: [1, 0, 0], kr: 1 }), '#F2384C', 0, 0, 0, g0).add(Z, tor(.53, .12, 13, 5), '#46B4FF', 0, 1.72, 0, { rx: 90, ...g0 }); for (let i = 0; i < 6; i++) k.add(Z, box(i % 2 ? .22 : .36, .09, .1), N, .3 - (i % 2 ? .05 : 0), -.7 + i * .38, .42, { ry: 38, ...g0 });
    for (const s of [1, -1]) galka(k, Z, MX(s * .36, -1.55, .66, -12, s * 14), s, .33, { te: null, za: 34, zez: 10, wd: 0, brew: N, bk: 24, bg: 1.3, n: 13 }); k.add(Z, waz([[-.3, -2.16, .68], [0, -2.04, .8], [.3, -2.16, .68]], .07, 3, 4, { kr: 1 }), N, 0, 0, 0, g0);
  }, { Rzecz: ['', 0, 0, 0] }),
  /* ================ p_pigula: wielka kapsułka, oś wzdłuż X, długość 9, promień 2,2; toczy się po torze */
  p_pigula: () => n(k => {
    const Z = 'Rzecz', g0 = { ...G, g: 0 }, r = 2.09, h = 4.5, P = [[0, h], [r * .4, h - r * .083], [r * .72, h - r * .306], [r * .93, h - r * .632], [r, h - r], [r, 0]];
    k.add(Z, lathe(P.slice().reverse(), 29), '#FF4F93', 0, 0, 0, { rz: -90, ...g0 }).add(Z, lathe([...P.map(([a, v]) => [a === 0 ? 0 : a + .11, -v]), [r - .06, 0]], 29), '#FFFDF6', 0, 0, 0, { rz: -90, ...g0 });
    // tłoczenia: łapki z obu stron białej połowy, na różowej jasne kropki i paski
    for (const o of [0, 180]) lapka(k, Z, MX(-2.1, 0, 0, 0, 0, 0).multiply(new THREE.Matrix4().makeRotationX(o * RAD)).multiply(new THREE.Matrix4().makeRotationZ(-PI / 2)), 1.25, '#FF7AC8', .16, 2.17);
    for (let i = 0; i < 3; i++) { const a = i * 2.094 + .5; k.add(Z, waz([[.9, cos(a) * 2.09, sin(a) * 2.09], [2.3, cos(a) * 2.09, sin(a) * 2.09]], .13, 1, 5, { kr: 1 }), '#FFB5A0', 0, 0, 0, g0); }
  }, { Rzecz: ['', 0, 0, 0] }),
};
