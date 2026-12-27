// Trzeci i czwarty świat: OGRÓD (przyrostek _o) i GABINET WETERYNARZA (_w). Meble, ozdoby toru i graty; wymiary i otwory jak w łazience.
// Każda rzecz to jedna bryła „Rzecz”, przód = +Z. Liczby boków podane wprost (nie zależą od jakosc), bo każda siatka ma tu swój budżet.
import { THREE, RAD, clamp, mix, sin, cos, PI, abs, Kit, rnd, box, G, M, L } from './bryly.js';
const W = '#FFFDF6', I = '#2B1A24', R = '#F2384C', Y = '#FFC636', G0 = { ...G, g: 0 }, M0 = { ...M, g: 0 }, F0 = { g: 0 };
const X3 = new THREE.Vector3(), Q4 = new THREE.Quaternion(), E3 = new THREE.Euler(), S3 = new THREE.Vector3();

/* ------------------------------------------------------------------ pomocnicze */
// część modelu we własnym układzie: miejsce, obrót w stopniach, skala
const grupa = (a, x, y, z, o = {}) => { const m = new THREE.Matrix4().compose(X3.set(x, y, z), Q4.setFromEuler(E3.set((o.rx || 0) * RAD, (o.ry || 0) * RAD, (o.rz || 0) * RAD, o.kol || 'XYZ')), S3.setScalar(o.s || 1)); return (g, c, u = 0, v = 0, w = 0, q = {}) => a(g, c, u, v, w, { ...q, in: q.in ? m.clone().multiply(q.in) : m }); };
// dx, dz: wyśrodkowanie, żeby rzecz nie sięgała toru
const j = (fn, dx = 0, dz = 0) => { const k = new Kit(), a = (...q) => k.add('Rzecz', ...q); fn(dx || dz ? grupa(a, dx, 0, dz) : a, k); return { k, kosci: { Rzecz: ['', 0, 0, 0] } }; };
const obrot = (n, fn, od = 0) => { for (let i = 0; i < n; i++) fn(od + i * PI * 2 / n, i); };
const geo = (P, F, N) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(F); N ? g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)) : g.computeVertexNormals(); return g; };
const pot = (x, e) => Math.sign(x) * abs(x) ** e;
// skóra z pierścieni punktów (od dołu do góry): [punkt] = biegun, null = ostra krawędź; normalne ważone polem, więc duże ściany zostają płaskie
const skora = K => {
  const P = [], F = [], v = []; for (const r of K) { v.push(P.length / 3); if (r) for (const p of r) P.push(...p); }
  for (let q = 0; q < K.length - 1; q++) { const A = K[q], B = K[q + 1]; if (!A || !B) continue; const a = v[q], b = v[q + 1], n = Math.max(A.length, B.length); for (let i = 0; i < n; i++) { const k = (i + 1) % n; A.length > 1 && B.length > 1 ? F.push(a + i, b + i, b + k, a + i, b + k, a + k) : A.length > 1 ? F.push(a + i, b, a + k) : B.length > 1 && F.push(a, b + i, b + k); } }
  return geo(P, F);
};
// bryła toczona: p = [[promień, y, środek x, środek z], …] od dołu do góry; o.s = [sx, sz], o.e > 2 = zaokrąglony prostokąt, o.f(kąt, y) = mnożnik promienia
const tocz = (p, n, o = {}) => { const [sx, sz] = o.s || [1, 1], e = 2 / (o.e || 2); return skora(p.map(q => { if (!q) return null; const [r, y, x = 0, z = 0] = q; return r < 1e-3 ? [[x, y, z]] : Array.from({ length: n }, (_, i) => { const t = i / n * PI * 2 + (o.od || 0), k = o.f ? o.f(t, y, r) : 1; return [x + pot(cos(t), e) * r * sx * k, y, z + pot(sin(t), e) * r * sz * k]; }); })); };
// bryła z owalnych przekrojów: [y, promień x, promień z, środek x, środek z]
const loft = (S, n, o = {}) => { const e = 2 / (o.e || 2); return skora(S.map(q => { if (!q) return null; const [y, rx, rz, x = 0, z = 0] = q; return rx < 1e-3 ? [[x, y, z]] : Array.from({ length: n }, (_, i) => { const t = i / n * PI * 2 + (o.od || 0); return [x + pot(cos(t), e) * rx, y, z + pot(sin(t), e) * rz]; }); })); };
// walec o ściętych krawędziach (r1 góra, r2 dół), kula z a × b pól, gładka kula z dwudziestościanu, kopułka twarzą ku +Z
const wal = (r1, r2, h, n, f = Math.min(r1, r2, h) * .14) => tocz([[0, -h / 2], [r2 - f, -h / 2], [r2, -h / 2 + f], [r1, h / 2 - f], [r1 - f, h / 2], [0, h / 2]], n);
const kul = (w, h = w, d = w, a = 10, b = 6) => { const g = new THREE.SphereGeometry(.5, a, b); g.deleteAttribute('uv'); g.scale(w, h, d); return g; };
const iko = (w, h = w, d = w, det = 1) => {
  const s = new THREE.IcosahedronGeometry(1, det).attributes.position, m = new Map(), P = [], N = [], F = [], v = new THREE.Vector3(), k0 = det ? .5 : .53;
  for (let i = 0; i < s.count; i++) { v.fromBufferAttribute(s, i).normalize(); const k = [v.x, v.y, v.z].map(q => Math.round(q * 1e3)).join(); let q = m.get(k); if (q === undefined) { m.set(k, q = P.length / 3); P.push(v.x * w * k0, v.y * h * k0, v.z * d * k0); v.set(v.x / w, v.y / h, v.z / d).normalize(); N.push(v.x, v.y, v.z); } F.push(q); }
  return geo(P, F, N);
};
const kopulka = (w, h, d, n = 10) => { const P = [], N = [], F = [], v = new THREE.Vector3(); for (const [r, z] of [[1, 0], [.8, .6]]) for (let i = 0; i < n; i++) { const t = i / n * PI * 2, x = cos(t) * r, y = sin(t) * r; P.push(x * w / 2, y * h / 2, z * d); v.set(x / w * 2, y / h * 2, (z + .12) / d).normalize(); N.push(v.x, v.y, v.z); } P.push(0, 0, d); N.push(0, 0, 1); for (let i = 0; i < n; i++) { const k = (i + 1) % n; F.push(i, k, n + k, i, n + k, n + i, n + i, n + k, 2 * n); } return geo(P, F, N); };
// klocek o ściętych krawędziach z normalnymi dużych ścian: 44 trójkąty, a wygląda na zaokrąglony; o.t = zwężenie góry [x, z]
const kloc = (w, h, d, r = .3, o = {}) => {
  const H = [w / 2, h / 2, d / 2], P = [], N = [], F = [], id = (a, s) => a * 8 + (s[0] > 0 ? 1 : 0) + (s[1] > 0 ? 2 : 0) + (s[2] > 0 ? 4 : 0), t = o.t || [1, 1]; r = Math.min(r, ...H.map(x => x * .98));
  for (let a = 0; a < 3; a++) for (let b = 0; b < 8; b++) { const s = [b & 1 ? 1 : -1, b & 2 ? 1 : -1, b & 4 ? 1 : -1], p = s.map((q, i) => q * (H[i] - (i === a ? 0 : r))), u = (p[1] / h + .5); P.push(p[0] * mix(1, t[0], u), p[1], p[2] * mix(1, t[1], u)); N.push(...[0, 1, 2].map(i => i === a ? s[i] : 0)); }
  const g = q => [P[q * 3], P[q * 3 + 1], P[q * 3 + 2]], tr = (a, b, c) => { const A = g(a), B = g(b), C = g(c), u = B.map((x, i) => x - A[i]), v = C.map((x, i) => x - A[i]), n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], k = n.reduce((q, x, i) => q + x * (A[i] + B[i] + C[i]), 0); k > 0 ? F.push(a, b, c) : F.push(a, c, b); };
  for (let a = 0; a < 3; a++) { const b = (a + 1) % 3, c = (a + 2) % 3, S = (x, y, z) => { const s = [0, 0, 0]; s[a] = x; s[b] = y; s[c] = z; return s; }; for (const x of [1, -1]) { const q = [[1, 1], [1, -1], [-1, -1], [-1, 1]].map(([y, z]) => id(a, S(x, y, z))); tr(q[0], q[1], q[2]); tr(q[0], q[2], q[3]); for (const y of [1, -1]) { const e = [id(a, S(x, y, 1)), id(a, S(x, y, -1)), id(b, S(x, y, -1)), id(b, S(x, y, 1))]; tr(e[0], e[1], e[2]); tr(e[0], e[2], e[3]); } } }
  for (let b = 0; b < 8; b++) { const s = [b & 1 ? 1 : -1, b & 2 ? 1 : -1, b & 4 ? 1 : -1]; tr(id(0, s), id(1, s), id(2, s)); } return geo(P, F, N);
};
// płyta o zarysie P (punkty XY przeciwnie do ruchu zegara), gruba na d, krawędzie ścięte na r; o.rog = ścięte narożniki, o.t = 0: bez tyłu, o.gl = próg gładkiego narożnika
const plyta = (P, d, r = .3, o = {}) => {
  const n = P.length, V = [], N = [], F = [], O = [], nor = i => { const a = P[(i + n) % n], b = P[(i + 1) % n], x = b[0] - a[0], y = b[1] - a[1], l = Math.hypot(x, y) || 1; return [y / l, -x / l]; };
  P.forEach(([x, y], i) => { const A = nor(i - 1), B = nor(i), c = A[0] * B[0] + A[1] * B[1], k = 1 / Math.max(.35, 1 + c), mx = (A[0] + B[0]) * k, my = (A[1] + B[1]) * k, ix = x - mx * r, iy = y - my * r; if (c > (o.gl ?? .7)) { const l = Math.hypot(mx, my); O.push([x, y, ix, iy, mx / l, my / l]); } else { const wyp = A[0] * B[1] - A[1] * B[0] > 0, q = o.rog && wyp ? r : 0; O.push([x + A[1] * q, y - A[0] * q, ix, iy, A[0], A[1]], [x - B[1] * q, y + B[0] * q, ix, iy, B[0], B[1]]); } });
  const m = O.length, dod = (z, w, nz) => O.forEach(q => { V.push(w ? q[2] : q[0], w ? q[3] : q[1], z); nz ? N.push(0, 0, nz) : N.push(q[4], q[5], 0); });
  dod(d / 2, 1, 1); dod(d / 2 - r, 0, 0); dod(-d / 2 + r, 0, 0); if (o.t !== 0) dod(-d / 2, 1, -1);
  const roz = (a, b) => abs(V[a * 3] - V[b * 3]) + abs(V[a * 3 + 1] - V[b * 3 + 1]) + abs(V[a * 3 + 2] - V[b * 3 + 2]) > 1e-5, tr = (a, b, c) => roz(a, b) && roz(b, c) && roz(a, c) && F.push(a, b, c), kw = (a, b) => { for (let i = 0; i < m; i++) { const k = (i + 1) % m; tr(a + i, b + i, b + k); tr(a + i, b + k, a + k); } };
  kw(0, m); if (d - 2 * r > 1e-4) kw(m, 2 * m); if (o.t !== 0) kw(2 * m, 3 * m);
  const ob = [], nr = []; O.forEach((q, i) => { const p = ob[ob.length - 1]; if (!p || abs(p.x - q[2]) + abs(p.y - q[3]) > 1e-5) { ob.push(new THREE.Vector2(q[2], q[3])); nr.push(i); } }); if (ob.length > 1 && ob[0].distanceTo(ob[ob.length - 1]) < 1e-5) { ob.pop(); nr.pop(); }
  for (const [a, b, c] of THREE.ShapeUtils.triangulateShape(ob, [])) { const q = (ob[b].x - ob[a].x) * (ob[c].y - ob[a].y) - (ob[b].y - ob[a].y) * (ob[c].x - ob[a].x) > 0 ? [a, b, c] : [a, c, b]; F.push(nr[q[0]], nr[q[1]], nr[q[2]]); if (o.t !== 0) F.push(3 * m + nr[q[0]], 3 * m + nr[q[2]], 3 * m + nr[q[1]]); }
  return geo(V, F, N);
};
// sam przód płyty: płaski zarys twarzą ku +Z, bez grubości
const zarys = P => { const s = P.map(p => new THREE.Vector2(p[0], p[1])), F = [], V = []; P.forEach(p => V.push(p[0], p[1], p[2] || 0)); for (const [a, b, c] of THREE.ShapeUtils.triangulateShape(s, [])) (s[b].x - s[a].x) * (s[c].y - s[a].y) - (s[b].y - s[a].y) * (s[c].x - s[a].x) > 0 ? F.push(a, b, c) : F.push(a, c, b); return geo(V, F, V.map((_, i) => i % 3 === 2 ? 1 : 0)); };
// listwa wzdłuż linii w płaszczyźnie XY: szerokość w, grubość d, ścięcie r; o.z = zamknięta, o.t = 0 bez tyłu
const listwa = (P, w, d, r = .3, o = {}) => {
  const n = P.length, V = [], N = [], F = [], K = [[w / 2, -d / 2 + r, 1, 0], [w / 2, d / 2 - r, 1, 0], [w / 2 - r, d / 2, 0, 1], [-w / 2 + r, d / 2, 0, 1], [-w / 2, d / 2 - r, -1, 0], [-w / 2, -d / 2 + r, -1, 0], [-w / 2 + r, -d / 2, 0, -1], [w / 2 - r, -d / 2, 0, -1]], q = o.t === 0 ? 6 : 8;
  const nor = i => { const a = P[(i + n) % n], b = P[(i + 1) % n], x = b[0] - a[0], y = b[1] - a[1], l = Math.hypot(x, y) || 1; return [y / l, -x / l]; };
  P.forEach((p, i) => { const A = i || o.z ? nor(i - 1) : nor(i), B = i < n - 1 || o.z ? nor(i) : nor(i - 1), k = 1 / Math.max(.4, 1 + A[0] * B[0] + A[1] * B[1]), x = (A[0] + B[0]) * k, y = (A[1] + B[1]) * k, l = Math.hypot(x, y); for (let e = 0; e < q; e++) { const [u, v, a, b] = K[e]; V.push(p[0] + x * u, p[1] + y * u, (p[2] || 0) + v); N.push(x / l * a, y / l * a, b); } });
  for (let i = 0; i < n - (o.z ? 0 : 1); i++) for (let e = 0; e < (q < 8 ? 5 : 8); e++) { const a = i * q + e, b = i * q + (e + 1) % q, k = (i + 1) % n * q - i * q; F.push(a, b + k, b, a, a + k, b + k); }
  if (!o.z) for (const e of [0, n - 1]) { const v = V.length / 3, A = nor(e ? n - 2 : 0), s = e ? 1 : -1; for (let i = 0; i < q; i++) { V.push(V[(e * q + i) * 3], V[(e * q + i) * 3 + 1], V[(e * q + i) * 3 + 2]); N.push(-A[1] * s, A[0] * s, 0); } for (let i = 1; i < q - 1; i++) e ? F.push(v, v + i + 1, v + i) : F.push(v, v + i, v + i + 1); }
  return geo(V, F, N);
};
// gładka rurka przez punkty; r = promień albo lista promieni, o.k = 0: otwarte końce, o.z = pętla, o.f(kąt, u) = mnożnik promienia, o.pl = spłaszczenie [n, b]
const rurka = (P, r, seg = 12, m = 7, o = {}) => {
  const C = new THREE.CatmullRomCurve3(P.map(p => new THREE.Vector3(...p)), !!o.z, 'centripetal'), K = C.computeFrenetFrames(seg, !!o.z), r0 = Array.isArray(r) ? r : [r, r], T = [], [pn, pb] = o.pl || [1, 1];
  const pr = u => { const f = clamp(u) * (r0.length - 1), i = Math.min(r0.length - 2, Math.floor(f)); return mix(r0[i], r0[i + 1], f - i); };
  for (let i = 0; i <= seg; i++) { const u = i / seg, c = C.getPointAt(u), a = K.normals[i], b = K.binormals[i], q = pr(u), w = []; for (let s = 0; s < m; s++) { const t = -s / m * PI * 2 + (o.sk || 0) * u, d = q * (o.f ? o.f(t, u) : 1), x = cos(t) * d * pn, y = sin(t) * d * pb; w.push([c.x + a.x * x + b.x * y, c.y + a.y * x + b.y * y, c.z + a.z * x + b.z * y]); } T.push(w); }
  if (!o.z && o.k !== 0) { const e = (u, s) => { const c = C.getPointAt(u), t = C.getTangentAt(u), q = pr(u) * .45 * s; return [[c.x + t.x * q, c.y + t.y * q, c.z + t.z * q]]; }; T.unshift(e(0, -1)); T.push(e(1, 1)); } return skora(T);
};
// pręt od punktu do punktu (proste końce o ściętych krawędziach)
const pret = (a, p, q, r1, r2, c, o = {}, n = 8) => { const A = new THREE.Vector3(...p), B = new THREE.Vector3(...q), d = B.clone().sub(A), l = d.length(); const m = new THREE.Matrix4().compose(A.add(B).multiplyScalar(.5), new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()), new THREE.Vector3(1, 1, 1)); a(o.k === 0 ? skora([[...Array(n).keys()].map(i => [cos(i / n * PI * 2) * r1, -l / 2, sin(i / n * PI * 2) * r1]), [...Array(n).keys()].map(i => [cos(i / n * PI * 2) * r2, l / 2, sin(i / n * PI * 2) * r2])]) : wal(r2, r1, l, n, Math.min(r1, r2) * .22), c, 0, 0, 0, { ...o, in: m }); };
// obwarzanek: a × b pól, łuk w stopniach
const obw = (R0, r, a = 18, b = 7, luk = 360) => { const g = new THREE.TorusGeometry(R0, r, b, a, luk * RAD); g.deleteAttribute('uv'); return g; };
// powierzchnia z punktów fn(u, v); zamk = brzegi u się stykają, odw = druga strona, gr = arkusz o grubości
const pole = (fn, nu, nv, o = {}) => {
  const V = [], F = [], id = (i, q) => q * (nu + 1) + i, n = (nu + 1) * (nv + 1); for (let q = 0; q <= nv; q++) for (let i = 0; i <= nu; i++) V.push(...fn(i / nu, q / nv));
  for (let q = 0; q < nv; q++) for (let i = 0; i < nu; i++) { const a = id(i, q), b = id(i + 1, q), c = id(i + 1, q + 1), d = id(i, q + 1); o.odw ? F.push(a, c, b, a, d, c) : F.push(a, b, c, a, c, d); }
  const g = geo(V, F), N = g.attributes.normal, a3 = new THREE.Vector3(), b3 = new THREE.Vector3(); if (o.zamk) for (let q = 0; q <= nv; q++) { const a = id(0, q), b = id(nu, q); a3.fromBufferAttribute(N, a).add(b3.fromBufferAttribute(N, b)).normalize(); N.setXYZ(a, a3.x, a3.y, a3.z); N.setXYZ(b, a3.x, a3.y, a3.z); }
  if (!o.gr) return g; const P = [], Q = [], T = [], h = o.gr / 2; for (const s of [1, -1]) for (let i = 0; i < n; i++) { const x = [N.getX(i), N.getY(i), N.getZ(i)]; for (let c = 0; c < 3; c++) { P.push(V[i * 3 + c] + x[c] * h * s); Q.push(x[c] * s); } }
  T.push(...F); for (let t = 0; t < F.length; t += 3) T.push(n + F[t], n + F[t + 2], n + F[t + 1]);
  const ob = [], ii = [...Array(nu + 1).keys()], jj = [...Array(nv + 1).keys()]; ob.push(ii.map(i => id(i, 0)), [...ii].reverse().map(i => id(i, nv))); if (!o.zamk) ob.push(jj.map(q => id(nu, q)), [...jj].reverse().map(q => id(0, q)));
  for (const l0 of ob) { const l = o.odw ? [...l0].reverse() : l0; for (let i = 0; i < l.length - 1; i++) { const a = l[i], b = l[i + 1], v = P.length / 3; a3.set(V[b * 3] - V[a * 3], V[b * 3 + 1] - V[a * 3 + 1], V[b * 3 + 2] - V[a * 3 + 2]).cross(b3.fromBufferAttribute(N, a)); if (a3.lengthSq() < 1e-12) continue; a3.normalize(); for (const q of [a, n + a, n + b, b]) { P.push(P[q * 3], P[q * 3 + 1], P[q * 3 + 2]); Q.push(a3.x, a3.y, a3.z); } T.push(v, v + 1, v + 2, v, v + 2, v + 3); } }
  return geo(P, T, Q);
};
// jedna gładka siatka w kilku kolorach: fn(środek trójkąta x, y, z, numer) → numer koloru; kolor null = wycięte
const dziel = (a, g, C, fn, x = 0, y = 0, z = 0, o = {}) => {
  const P = g.attributes.position, N = g.attributes.normal, F = g.index, gr = C.map(() => ({ m: new Map(), p: [], n: [], i: [] }));
  for (let t = 0; t < F.count; t += 3) { const w = [0, 1, 2].map(i => F.getX(t + i)), s = q => (P.array[w[0] * 3 + q] + P.array[w[1] * 3 + q] + P.array[w[2] * 3 + q]) / 3, q = gr[fn(s(0), s(1), s(2), t / 3)]; for (const v of w) { let k = q.m.get(v); if (k === undefined) { q.m.set(v, k = q.p.length / 3); q.p.push(P.getX(v), P.getY(v), P.getZ(v)); q.n.push(N.getX(v), N.getY(v), N.getZ(v)); } q.i.push(k); } }
  gr.forEach((q, i) => q.i.length && C[i] && a(geo(q.p, q.i, q.n), C[i], x, y, z, o));
};
// wygięcie bryły funkcją punktu; normalne liczone od nowa (wspólne na szwach) albo zostawione (o = 1)
const wyg = (g, fn, o) => {
  const p = g.attributes.position, q = g.attributes.normal; for (let i = 0; i < p.count; i++) p.setXYZ(i, ...fn(p.getX(i), p.getY(i), p.getZ(i))); g.boundingBox = null; if (o) return g;
  const zb = new Map(), kl = []; g.computeVertexNormals(); for (let i = 0; i < p.count; i++) { const k = kl[i] = [p.getX(i), p.getY(i), p.getZ(i)].map(v => Math.round(v * 400)).join(), v = zb.get(k) || [0, 0, 0]; v[0] += q.getX(i); v[1] += q.getY(i); v[2] += q.getZ(i); zb.set(k, v); }
  for (let i = 0; i < p.count; i++) { const v = zb.get(kl[i]), l = Math.hypot(...v) || 1; q.setXYZ(i, v[0] / l, v[1] / l, v[2] / l); } return g;
};
const luk = (cx, cy, r, a0, a1, n) => Array.from({ length: n + 1 }, (_, i) => { const t = mix(a0, a1, i / n) * RAD; return [cx + cos(t) * r, cy + sin(t) * r]; });
const elipsa = (cx, cy, rx, ry, n, od = 0) => Array.from({ length: n }, (_, i) => { const t = i / n * PI * 2 + od; return [cx + cos(t) * rx, cy + sin(t) * ry]; });
// prostokąt o okrągłych rogach (k punktów na róg)
const ramka = (x, y, w, h, r, k = 3) => [[1, -1, -90], [1, 1, 0], [-1, 1, 90], [-1, -1, 180]].flatMap(([a, b, t]) => luk(x + a * (w / 2 - r), y + b * (h / 2 - r), r, t, t + 90, k));

/* ------------------------------------------------------------------ drobiazgi wspólne dla obu światów */
// odcisk łapki z pięciu kopułek; z(u, v) = cofnięcie na wypukłej powierzchni
const lapa = (a, c, x, y, z, s, o = {}) => { const b = grupa(a, x, y, z, o), q = { mat: o.mat || 'gloss', g: 0 }, d = o.gr || .3, h = o.z || (() => 0), n = o.n || 12; b(kopulka(1.5 * s, 1.24 * s, d, n), c, 0, -.34 * s, h(0, -.34 * s), q); for (const [u, v, r] of [[-.92, .5, 14], [-.34, 1.02, 4], [.34, 1.02, -4], [.92, .5, -14]]) b(kopulka(.52 * s, .68 * s, d, n - 4), c, u * s, v * s, h(u * s, v * s), { ...q, rz: r }); };
// pękate serce szerokie na 2r
const serce = (r, d, n = 16, pr = [.55, .88, 1, .88, .55], zz = [.86, .5, 0, -.5, -.86]) => { const O = Array.from({ length: n }, (_, i) => { const t = i / n * PI * 2; return [16 * sin(t) ** 3 / 17 * r, (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 17 * r]; }); return skora([[[0, 0, -d / 2]], ...pr.map((q, i) => O.map(([x, y]) => [x * q, y * q, -zz[i] * d / 2])), [[0, 0, d / 2]]]); };
const serceP = (r, n = 16, x = 0, y = 0) => Array.from({ length: n }, (_, i) => { const t = i / n * PI * 2; return [x + 16 * sin(t) ** 3 / 17 * r, y + (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 17 * r]; });
// płaska rybka głową w lewo, długa na 2r: [korpus, ogon]
const rybaP = (r, x = 0, y = 0) => [elipsa(x - r * .28, y, r * .72, r * .46, 14), [[x + r * .3, y], [x + r, y - r * .5], [x + r * .82, y], [x + r, y + r * .5]]];
// liść: nasada w 0, czubek w +Y, wypukły ku +Z, o.c = opadanie czubka, o.t = 0 sam przód, o.w = wąski (domyślnie szeroki u nasady jak liść bluszczu)
const lisc = (l, w, d = .3, o = {}) => { const K = o.w ? [[0, 0], [.22, .72], [.5, 1], [.78, .66], [1, 0]] : [[0, 0], [.07, .66], [.3, 1], [.58, .84], [.83, .4], [1, 0]], m = K.length - 1, P = [], F = [], c = o.c || 0; for (const s of o.t === 0 ? [1] : [1, -1]) { const v = P.length / 3; K.forEach(([t, q]) => { const y = t * l * (1 - abs(c) * t * .25), z = -c * t * t * l * .5; for (const e of [-1, 0, 1]) P.push(e * q * w / 2, y, z + (e ? 0 : d * (s > 0 ? 1 : .4) * Math.sqrt(q))); }); for (let i = 0; i < m; i++) for (const e of [0, 1]) { const a = v + i * 3 + e, b = a + 1, k = a + 4, f = a + 3, T = (x, y, z) => s > 0 ? F.push(x, y, z) : F.push(x, z, y); if (i) T(a, b, k); if (i < m - 1) T(a, k, f); } } return geo(P, F); };
// kwiatek twarzą ku +Z: pękate płatki i środek; o.m = mały, w jednej siatce
const platki = (r, n = 5, d = .3, gl = .56) => { const K = 4 * n, O = Array.from({ length: K }, (_, i) => { const t = PI / 2 - (Math.floor(i / 4) + [0, .17, .5, .83][i % 4] - .5) * PI * 2 / n, q = [gl, .9, 1.06, .9][i % 4] * r; return [cos(t) * q, sin(t) * q, 0]; }); return skora([[[0, 0, -d * .4]], O, [[0, 0, d]]]); };
const kwiat = (a, x, y, z, r, c, cs, o = {}) => { const b = grupa(a, x, y, z, o), n = o.n || 5; if (o.m) b(platki(r, n, r * .3, o.gl), c, 0, 0, 0, G0); else obrot(n, t => b(iko(r * (o.sz || 4.4 / n), r * 1.02, r * .36, 0), c, sin(t) * r * .56, cos(t) * r * .56, 0, { ...G0, rz: -t / RAD })); b(iko(r * .7, r * .7, r * .56, 0), cs, 0, 0, r * .2, G0); };
// oczko i kawaii buzia: oczy, nosek, kocie usta, rumieńce; z(u, v) = cofnięcie na wypukłej powierzchni
const oko = (a, x, y, z, w, h, o = {}) => { const b = grupa(a, x, y, z, o); b(kopulka(w, h, w * .34, 10), o.kol2 || I, 0, 0, 0, G0); b(kopulka(w * .4, h * .36, w * .1, 7), '#FFFFFF', -w * .14, h * .2, w * .28, L); b(kopulka(w * .2, h * .16, w * .08, 6), '#FFFFFF', w * .18, -h * .2, w * .26, L); };
const buzia = (a, x, y, z, s, o = {}) => { const b = grupa(a, x, y, z, o), h = o.z || (() => 0), k = o.kat || 0; for (const q of [1, -1]) { oko(b, q * 1.05 * s, .35 * s, h(1.05 * s, .35 * s), .72 * s, .98 * s, { ry: q * k }); b(kopulka(.8 * s, .46 * s, .12 * s, 8), o.rum || '#FF8FA8', q * 1.7 * s, -.42 * s, h(1.7 * s, -.42 * s), { ry: q * k * 1.5, g: 0, ...(o.ruml ? L : {}) }); b(rurka(luk(q * .27 * s, -.42 * s, .27 * s, q > 0 ? 180 : 0, q > 0 ? 360 : -180, 5).map(p => [...p, h(q * .27 * s, -.5 * s) + .06 * s]), .075 * s, 5, 4), I, 0, 0, 0, F0); } b(kopulka(.42 * s, .28 * s, .16 * s, 7), o.nos || '#FF6FAE', 0, -.2 * s, h(0, -.2 * s) + .03 * s, G0); };
// tania buzia dla małych gratów: ok. 230 trójkątów
const buzka = (a, x, y, z, s, o = {}) => { const b = grupa(a, x, y, z, o), h = o.z || (() => 0), k = o.kat || 0; for (const q of [1, -1]) { const e = grupa(b, q * 1.05 * s, .35 * s, h(1.05 * s, .35 * s), { ry: q * k }); e(kopulka(.8 * s, 1.04 * s, .24 * s, 8), I, 0, 0, 0, G0); e(kopulka(.34 * s, .4 * s, .1 * s, 5), '#FFFFFF', -.1 * s, .22 * s, .2 * s, L); b(kopulka(.8 * s, .46 * s, .12 * s, 6), o.rum || '#FF8FA8', q * 1.75 * s, -.42 * s, h(1.75 * s, -.42 * s), { ry: q * k * 1.5, g: 0 }); b(rurka(luk(q * .27 * s, -.36 * s, .27 * s, q > 0 ? 180 : 0, q > 0 ? 360 : -180, 4).map(p => [...p, h(q * .27 * s, -.5 * s) + .06 * s]), .09 * s, 3, 3), I, 0, 0, 0, F0); } };
// najtańsza buzia (ok. 130 trójkątów): oczy bez błysku, nosek, usta
const mini = (a, x, y, z, s, o = {}) => { const b = grupa(a, x, y, z, o), h = o.z || (() => 0), k = o.kat || 0; for (const q of [1, -1]) { b(kopulka(.72 * s, .98 * s, .22 * s, 6), I, q * 1.05 * s, .35 * s, h(1.05 * s, .35 * s), { ...G0, ry: q * k }); b(rurka(luk(q * .27 * s, -.36 * s, .27 * s, q > 0 ? 180 : 0, q > 0 ? 360 : -180, 3).map(p => [...p, h(q * .27 * s, -.5 * s) + .06 * s]), .09 * s, 3, 3), I, 0, 0, 0, F0); } b(kopulka(.46 * s, .3 * s, .16 * s, 5), o.nos || '#FF6FAE', 0, -.16 * s, h(0, -.2 * s) + .03 * s, G0); };
const kropla = (r, n = 8) => tocz([[0, -r], [r * .62, -r * .8], [r * .86, -r * .25], [r * .64, r * .4], [r * .26, r], [0, r * 1.7]], n);
const banka = (a, x, y, z, r, o = {}) => { a(iko(r * 2, r * 2, r * 2, o.det ?? 1), o.c || '#8FE3FF', x, y, z, G0); a(kopulka(r * .7, r * .46, r * .1, 6), '#FFFFFF', x - r * .4, y + r * .52, z + r * .74, { ...L, rz: 35, rx: -34, ry: -20 }); };
// źdźbła trawy z jednego miejsca
const kepka = (a, x, y, z, h, n = 5, c = ['#4FB35A', '#6FCB74']) => { for (let i = 0; i < n; i++) { const t = (i / (n - 1) - .5) * 2, q = h * (1 - abs(t) * .35); a(wyg(tocz([[q * .13, 0], [q * .12, q * .4], [0, q]], 4), (u, v, w) => [u + t * v * v / h * .55, v, w + (i % 2 ? .22 : -.12) * v * v / h], 1), c[i % c.length], x + t * h * .16, y, z + (i % 2) * h * .06, { g: .3 }); } };
// wielokąt przycięty do koła o promieniu r (wzory na okrągłych dywanach)
const wZarysie = (P, K) => { K.forEach((k, i) => { const m = K[(i + 1) % K.length], x = m[1] - k[1], y = k[0] - m[0], f = p => (p[0] - k[0]) * x + (p[1] - k[1]) * y, Q = []; P.forEach((p, q) => { const s = P[(q + 1) % P.length], a = f(p), b = f(s); if (a <= 0) Q.push(p); if (a * b < 0) { const u = a / (a - b); Q.push([mix(p[0], s[0], u), mix(p[1], s[1], u)]); } }); P = Q; }); return P; };
const wKole = (P, r, n = 40) => wZarysie(P, elipsa(0, 0, r, r, n));
// owal o bardzo okrągłych rogach: p = [[r, y], …], dłuższy na boki o l, m > 2 = bardziej kanciasty
const owal = (p, n, l, m = 2.6) => skora(p.map(q => { if (!q) return null; const [r, y] = q, e = 2 / m; return r < 1e-3 ? [[0, y, 0]] : Array.from({ length: n }, (_, i) => { const t = (i + .5) / n * PI * 2; return [pot(cos(t), e) * (r + l), y, pot(sin(t), e) * r]; }); }));
// kulisty krzak: gładka bryła z garbkami; n × m pól, o.g = garby
const krzak = (w, h, d, n = 14, m = 8, gr = .09, faza = 0) => skora(Array.from({ length: m + 1 }, (_, q) => { const e = -PI / 2 + q / m * PI, y = sin(e) * h / 2; return q === 0 || q === m ? [[0, y, 0]] : Array.from({ length: n }, (_, i) => { const t = (i + (q % 2) * .5) / n * PI * 2, k = 1 + gr * sin(t * 5 + q * 2.1 + faza) * cos(e); return [cos(t) * cos(e) * w / 2 * k, y * (1 + gr * .5 * sin(t * 3 + q + faza)), sin(t) * cos(e) * d / 2 * k]; }); }));
// falista obwódka dywanu: ile półkoli, promień wewnętrzny, zewnętrzny, wypukłość
const obwodka = (ile, r0, r1, w, h, k = 4) => skora([[r0, h], [r1 - .3, h], [r1, h * .55], [r1, 0]].map(([r, y], q) => Array.from({ length: ile * k }, (_, i) => { const t = i / (ile * k) * PI * 2, e = q ? r + w * Math.sqrt(abs(sin(t * ile / 2))) : r; return [cos(t) * e, y, sin(t) * e]; })).reverse());
// doniczka: r = promień u góry, h = wysokość; stoi na y
const donica = (a, x, y, z, r, h, c, o = {}) => { const b = grupa(a, x, y, z, o), n = o.n || 12; b(tocz([[0, 0], [r * .62, 0], [r * .68, h * .06], [r * .88, h * .7]], n), c, 0, 0, 0, { ...G, g: .16 }); b(tocz([[r * .9, h * .68], [r * 1.02, h * .7], [r * 1.05, h * .97], [r * .97, h], [r * .84, h * .97], [r * .8, h * .84]], n), o.c2 || c, 0, 0, 0, G0); b(tocz([[r * .86, h * .86], [0, h * .92]], n), o.zie || '#5B3A2A', 0, 0, 0, F0); };
// gałązka bluszczu: łodyga przez punkty i liście na przemian; fn(i) → [kolor, skala]
const bluszcz = (a, P, r, ile, l, C, o = {}) => { const K = new THREE.CatmullRomCurve3(P.map(p => new THREE.Vector3(...p)), false, 'centripetal'); a(rurka(P, r, o.seg || ile, 4), '#3FA35C', 0, 0, 0, F0); for (let i = 0; i < ile; i++) { const u = (i + .6) / ile, p = K.getPointAt(u), t = K.getTangentAt(u), s = i % 2 ? 1 : -1, k = Math.atan2(-t.x, t.y) / RAD, q = l * (1 - u * (o.zw ?? .3)); a(lisc(q, q * .82, q * .12, { t: o.t ?? 0, c: .3 }), C[i % C.length], p.x, p.y, p.z + r + (o.dz || 0), { rz: k + s * (62 + (i * 37 % 20)), rx: 0, g: 0 }); } };
// równoległobok (błysk na szkle): lewy dolny róg, szerokość, wysokość, pochylenie
const poly4 = (x, y, w, h, d) => zarys([[x, y], [x + w, y], [x + w + d, y + h], [x + d, y + h]]);
// prosty trzonek w pionie: od y0 do y1
const pret2 = (y0, y1, r = .32, n = 6) => tocz([[0, y0 - r * .4], [r, y0], [r, y1], [0, y1 + r * .4]], n);
export const SWIAT3 = {
  /* ================================================================ OGRÓD: szopy, meble */
  // moduł na jeden tor: czerwona szopa z otwartymi wrotami, w środku ciepłe światło i narzędzia; otwór jak w łazience (44,6 × 63, nad nim niski łuk)
  sciana_o: () => j(a => {
    const lk = x => 45.9 + Math.sqrt(28.1 ** 2 - x * x), C = ['#F2384C', '#FF5A4E'], D = ['#DDA05E', '#C98A4B'], T = ['#46C8D8', '#5CE0E6'];
    a(box(46, 76, 1), '#FFD66B', 0, 38, -43.2, L); for (const s of [1, -1]) { a(box(1, 76, 42), '#FFB45C', s * 22.9, 38, -23, L); a(box(9.2, 81, 41), C[0], s * 27.3, 40.5, -23, { ...G, g: .1 }); } a(box(46, 1, 42), '#FFB45C', 0, 75.7, -23, L);
    for (let i = 0; i < 5; i++) a(kloc(8.9, 4.6, 40, .5), D[i % 2], -17.8 + i * 8.9, 2.3, -23.2, G0);
    // półka z doniczkami, łopata i grabie na tylnej ścianie, lampa
    a(kloc(44.4, 2, 9, .5), D[1], 0, 55, -37.6, G0); donica(a, -13, 56, -37.6, 4.4, 8, '#FF8A5C', { n: 9 }); kepka(a, -13, 63, -37.6, 9, 5); donica(a, 12, 56, -37.6, 4.4, 8, '#8A4FD0', { n: 9 }); pret(a, [12, 63, -37.6], [12, 69, -37], .5, .5, '#4FB35A', F0, 5); kwiat(a, 12, 69.6, -36.4, 3.4, W, Y);
    pret(a, [-15, 24, -40.6], [-15, 45, -40.6], .9, .9, D[0], G0, 6); a(obw(2.6, .8, 8, 5), R, -15, 47.4, -40.6, G0); a(plyta([[-4, 0], [-2.6, -3.6], [0, -5.4], [2.6, -3.6], [4, 0], [4, 8], [2.6, 9.4], [-2.6, 9.4], [-4, 8]], 1.2, .3), '#C4D0DE', -15, 17, -40.4, M);
    pret(a, [15, 9, -40.6], [15, 40, -40.6], .9, .9, D[0], G0, 6); a(kloc(13, 2.2, 2, .5), '#46C878', 15, 41, -40.4, G0); for (let i = -2; i < 3; i++) a(tocz([[0, -.4], [.8, 0], [.6, 3], [0, 5.4]], 5), '#46C878', 15 + i * 2.7, 42, -40.4, G0);
    pret(a, [0, 66.6, -20], [0, 75.4, -20], .35, .35, I, G0, 5); a(tocz([[4.6, 0], [5.2, .2], [3.4, 3.4], [1, 4.6], [0, 4.8]], 12), '#46C8D8', 0, 62.4, -20, G0); a(iko(5.4, 5.4, 5.4, 1), '#FFF3B0', 0, 62.2, -20, L);
    // ściana z desek, biała listwa wokół otworu
    for (const s of [1, -1]) for (const i of [0, 1]) a(kloc(4.76, 82, 3.6, .6), C[i], s * (24.7 + i * 4.8), 41, -.6, { ...G, g: .1 });
    for (let i = 0; i < 8; i++) { const x = -22.3 + i * 5.575, w = 5.575; a(plyta([[x, lk(x)], [x + w / 2, lk(x + w / 2)], [x + w, lk(x + w)], [x + w, 82], [x, 82]], 3.6, .5, { t: 0 }), C[(i >> 2) ^ i & 1 ? 0 : 1], 0, 0, -.6, G0); }
    a(listwa([[-23.6, 0], [-23.6, 63.6], ...luk(0, 45.9, 29.6, 142.6, 37.4, 8).slice(1, -1), [23.6, 63.6], [23.6, 0]], 3.4, 5, .8, { t: 0 }), W, 0, 0, .2, G0);
    // wrota otwarte na zewnątrz: deski, białe zastrzały, łapka i kółko
    for (const s of [1, -1]) { const b = grupa(a, s * 22.7, 0, 2.6, { ry: -s * 72 }), lu = P => s > 0 ? P : P.map(([x, y]) => [-x, y]).reverse(), g = x => lk(22.3 - x) - 1.2;
      for (let i = 0; i < 4; i++) { const x = .3 + i * 5.4, w = 5.4; b(plyta(lu([[x, 1.4], [x + w, 1.4], [x + w, g(x + w)], [x, g(x)]]), 2, .45), C[i % 2], 0, 0, 0, { ...G, g: .1 }); }
      for (const y of [9, 51]) b(kloc(21, 4.6, 1.1, .35), W, s * 11.1, y, 1.5, G0); b(kloc(4.6, 40.6, 1.1, .35), W, s * 11.1, 30, 1.5, { ...G0, rz: -s * 25.4 }); lapa(b, W, s * 12.4, 60, 1.05, 2.9, { gr: .7, n: 10 }); b(obw(1.9, .5, 9, 5), Y, s * 18.4, 30, 2, M0); }
    // okap z zaokrąglonych gontów, deska pod spodem, blat i szczyt z łapką
    for (let q = 0; q < 2; q++) for (let i = 0; i < 8 + q; i++) { const x = -28 + (i - q / 2) * 8, k0 = q && !i ? 0 : -3.9, k1 = q && i === 8 ? 0 : 3.9; a(plyta([[k0, 7], ...(k0 ? [[-3.9, 2.2], [-2.7, .6]] : []), [0, 0], ...(k1 ? [[2.7, .6], [3.9, 2.2]] : []), [k1, 7]], 1.1, .3, { t: 0, gl: .5 }), T[(i + q) % 2], x, 75.4 + q * 4.6, 9.2 - q * 3.9, { ...G0, rx: -46 }); }
    a(kloc(64, 1.4, 11, .4), W, 0, 79.4, 3.2, { ...G0, rx: 44 }); a(kloc(64.2, 4.8, 47, 1), '#F1DEB4', 0, 84.6, -20.8, { ...G, g: .06 });
    a(plyta([[-10.4, 74], [10.4, 74], [10.4, 79.4], [0, 88.6], [-10.4, 79.4]], 3, .5), W, 0, 0, 9, G0); for (const s of [1, -1]) a(kloc(16.4, 2.6, 6, .8), '#FF8A3D', s * 6.4, 85.2, 8.6, { ...G0, rz: -s * 41.5 }); lapa(a, R, 0, 79.2, 10.4, 2.5, { gr: .7, n: 10 });
  }),
  // wiszące kosze kwiatów pod daszkiem w pasy
  gorna_o: () => j(a => {
    const P = '#FF6FAE', K = ['#4FB35A', '#6FCB74'];
    for (let i = 0; i < 8; i++) { const x = -28 + i * 8, c = i % 2 ? W : P; a(pole((u, v) => [x + (u - .5) * 8.06, 58 - v * 9.4 - sin(v * PI) * 1.6, -26.4 + v * 29], 1, 3, { gr: 1, odw: 1 }), c, 0, 0, 0, G0); a(plyta([[-4, 6.4], [-4, 2.2], [-2.7, .6], [0, 0], [2.7, .6], [4, 2.2], [4, 6.4]], 1.1, .3, { gl: .5 }), c, x, 42.2, 2.7, G0); }
    pret(a, [-31, 46.6, .4], [31, 46.6, .4], 1.1, 1.1, W, G0, 7); for (const s of [1, -1]) { a(kloc(2.4, 2.4, 27, .6), W, s * 30.4, 46.6, -12.6, G0); a(kloc(2.4, 29, 2.4, .6), W, s * 30.4, 36, -14, { ...G0, rx: 48 }); a(kloc(3.4, 22, 2, .6), W, s * 30.4, 36, -25.6, G0); }
    for (const s of [1, -1]) { const b = grupa(a, s * 15.4, 0, -10.6), c = s > 0 ? [Y, '#FF7AC8', W] : ['#FF8A3D', W, '#C06BFF'];
      b(iko(2.6, 2.6, 2.6, 0), Y, 0, 45.4, 10.6, M0); pret(b, [0, 45, 10.6], [0, 38, 0], .3, .3, Y, { ...M0, k: 0 }, 4); obrot(3, q => pret(b, [0, 38, 0], [sin(q) * 10.4, 15.6, cos(q) * 10.4], .3, .3, Y, { ...M0, k: 0 }, 4), .5);
      b(tocz([[0, 0], [4.4, .6], [8, 3.6], [10, 8.4], [10.6, 13]], 14), '#B9773F', 0, 1.6, 0, { ...G, g: .2 }); b(tocz([[10, 12.2], [11.6, 12.8], [11.8, 14.4], [10.6, 15.4], [9.4, 14.6]], 14), '#DDA05E', 0, 1.6, 0, G0);
      b(tocz([[10, 0], [11.6, 2.4], [10.4, 6], [6.4, 9.2], [0, 10.6]], 18, { f: (t, y) => 1 + .1 * sin(t * 6 + y) }), K[0], 0, 15.4, 0, { g: .22 });
      [[0, 14, 3.9], [-52, 20, 3.5], [54, 18, 3.6], [-24, 48, 3.5], [30, 50, 3.6], [-88, 34, 3.2], [92, 40, 3.2], [2, 82, 3.3]].forEach(([t, e, r], i) => { const q = t * RAD, h = e * RAD; kwiat(b, sin(q) * cos(h) * 11.4, 17.4 + sin(h) * 9.4, cos(q) * cos(h) * 11.4, r, c[i % 3], c[i % 3] === Y ? '#FF8A3D' : Y, { ry: t, rx: -e, kol: 'YXZ', m: i > 3 }); });
      for (const [x, z, l] of [[-7.6, 8.6, 15], [6.6, 9.4, 11], [10.6, 3, 16]]) bluszcz(b, [[x, 16.4, z], [x * 1.18, 12.4, z * 1.24], [x * 1.12, 12.4 - l * .5, z * 1.2], [x * 1.02, 14 - l, z * 1.16]], .34, 5, 4.4, K); }
  }),
  // koc piknikowy w kratę; ten sam obrys i wysokości co w kuchni
  dywan_o: () => j(a => {
    a(obwodka(26, 15.4, 17, 1.3, .44), W, 0, 0, 0, F0); a(tocz([[17, 0], [16.6, .5], [15, .51]], 36), R, 0, 0, 0, F0); a(tocz([[15.6, .47], [15.5, .52], [0, .53]], 36), W, 0, 0, 0, F0);
    const d = 3.3; for (let i = -5; i < 5; i++) for (let k = -5; k < 5; k++) if (i & 1 || k & 1) { const P = wKole([[i * d, k * d], [i * d + d, k * d], [i * d + d, k * d + d], [i * d, k * d + d]], 14.5); if (P.length > 2 && Math.min(...P.map(p => Math.hypot(...p))) < 14) a(zarys(P), i & k & 1 ? R : '#FF7A8C', 0, .56, 0, { rx: -90, g: 0 }); }
    a(tocz([[7.6, .5], [7.5, .62], [0, .64]], 28), R, 0, 0, 0, F0); a(tocz([[6.9, .5], [6.8, .67], [0, .69]], 28), W, 0, 0, 0, F0); lapa(a, R, 0, .68, -.3, 3.5, { rx: -90, rz: 180, gr: .1, mat: 'fur', n: 14 });
  }),

  /* ---------------------------------------------------------------- granice torów (długość 39) */
  // biały płotek ze sztachet
  sztachety_o: () => j(a => {
    for (let i = 0; i < 11; i++) a(plyta([[-1.22, 0], [1.22, 0], [1.22, 2.2], [0, 3.1], [-1.22, 2.2]], .8, .2), i % 2 ? W : '#FFF3DC', 0, 0, -17.5 + i * 3.5, { ...G, g: .12, ry: 90 }); for (const y of [.75, 1.75]) a(kloc(1.3, .5, 38.8, .16), W, 0, y, 0, G0);
  }),
  // wąż ogrodowy z mosiężną końcówką
  waz_o: () => j(a => {
    const P = []; for (let i = 0; i <= 10; i++) P.push([sin(i * 1.26) * .75, .78, -18.8 + i * 3.3]); dziel(a, rurka(P, .74, 22, 8, { sk: 3 }), ['#46C878', '#FFD23A'], (x, y, z, n) => (n >> 1) % 8 === 3 ? 1 : 0, 0, 0, 0, G0);
    a(tocz([[0, 0], [1, 0], [1.05, 1.4], [.78, 1.8], [.72, 3.4], [1.12, 4.2], [1.12, 4.7], [.5, 4.7], [0, 4.4]], 9), Y, 0, 1.05, 14, { ...M0, rx: 90 }); a(kropla(.5, 6), '#5CE0E6', 0, .9, 19.1, { ...G0, rx: -70 });
  }),
  // małe grabie
  grabie_o: () => j(a => {
    pret(a, [0, .9, 19], [0, 1, -8.4], .72, .62, '#DDA05E', G0, 8); pret(a, [0, .92, 19.4], [0, .92, 12], .92, .86, R, G0, 8); a(tocz([[0, 0], [.9, .1], [1.1, 1.4], [.8, 3], [0, 3.2]], 8), Y, 0, 1, -7.4, { ...M0, rx: -90 });
    for (let i = -2; i < 3; i++) a(rurka([[i * .1, 1, -9.6], [i * .45, 1.25, -13], [i * .78, 1.2, -16.6], [i * .8, .75, -18.6], [i * .8, .15, -19]], .29, 6, 5), '#FF6B35', 0, 0, 0, G0); a(rurka([[-1.05, 1.52, -14.4], [0, 1.62, -14.6], [1.05, 1.52, -14.4]], .26, 3, 5), '#FF6B35', 0, 0, 0, G0);
  }),
  // dwa kije bambusa związane sznurkiem
  bambus_o: () => j(a => {
    const kij = (r, l, w, q) => { const p = [[0, 0], [r * .8, 0], [r, .3]]; for (let i = 0; i <= w; i++) { const y = .3 + (l - .6) * i / w; if (i) p.push([r * .95, y - .55]); if (i && i < w) p.push([r * 1.2, y], [r * .95, y + .55]); } p.push([r, l - .3], [r * .8, l], [0, l - .1]); return tocz(p, q); };
    a(kij(1.02, 38.8, 5, 8), '#8FC94A', -.62, 1.22, -19.4, { ...G0, rx: 90 }); a(kij(.7, 32, 4, 7), '#4FB35A', 1.15, .85, -15, { ...G0, rx: 90 }); for (const z of [-11, 10]) for (const d of [-.45, .45]) a(rurka([[-1.95, 1.2, z + d], [-.6, 2.5, z + d], [1.3, 1.75, z + d], [2.05, .8, z + d], [1, .1, z + d], [-.9, .1, z + d]], .27, 10, 4, { z: 1 }), '#F1DEB4', 0, 0, 0, F0);
    for (const [z, k, l] of [[-3.4, -58, 2.4], [-2.6, 50, 2.2], [4.4, 62, 2.4], [15.4, -40, 2.2]]) a(lisc(l, 1.2, .2, { c: .5 }), '#6FCB74', -.62, 2, z, { rx: 72, rz: 0, ry: k, g: 0 });
  }),

  /* ---------------------------------------------------------------- meble w tle */
  // słoneczne wejście: łuk z bluszczem, za nim łąka i słońce o kociej głowie
  wejscie_o: () => j(a => {
    const L1 = '#7ED08A', L2 = '#5DBB74', K = [[-67, -6], [67, -6], [67, 52], ...Array.from({ length: 13 }, (_, i) => { const t = (i + 1) / 14 * PI; return [cos(t) * 67, 52 + sin(t) * 53]; }), [-67, 52]];
    a(zarys(K), '#FFE9A8', 0, 0, -1.6, L); for (let i = 0; i < 9; i++) { const t = (i * 22.5 - 3) * RAD, s = (i * 22.5 + 8.2) * RAD, P = wZarysie([[0, 48], [cos(t) * 160, 48 + sin(t) * 160], [cos(s) * 160, 48 + sin(s) * 160]], K); P.length > 2 && a(zarys(P), '#FFF6D8', 0, 0, -1.3, L); }
    // kocie słońce
    for (const s of [1, -1]) { a(plyta([[-10, -5], [10, -5], [3.6, 14], [0, 16], [-3.6, 14]], 3, .8, { t: 0, gl: .6 }), '#FFC636', s * 15.6, 67, .6, { ...L, rz: -s * 22 }); a(zarys([[-4.8, 0], [4.8, 0], [0, 10]]), '#FF9A2E', s * 16, 67.6, 2.3, { ...L, rz: -s * 22 }); }
    a(kopulka(58, 54, 5, 24), '#FFC636', 0, 49, -.6, L); buzia(a, 0, 46, 3.6, 9, { rum: '#FF9A2E', nos: '#FF6FAE', ruml: 1, z: (u, v) => -.0016 * (u * u + v * v) }); for (const s of [1, -1]) for (const e of [4, -4]) a(box(11, 1.1, .8), '#FF9A2E', s * 25.6, 43 + e * .8, 3.2, { ...L, rz: s * e * 2 });
    for (const [x, y, s] of [[-46, 68, 1], [44, 82, .8], [49, 60, .7]]) for (const [u, v, r] of [[0, 0, 13], [-9, -2, 9], [9, -2, 9.6]]) a(kopulka(r * s * 1.3, r * s, 1.6, 10), '#FFFFFF', x + u * s, y + v * s, -.4, L);
    // wzgórza, ścieżka, kwiatki na łące
    for (const [x, y, rx, ry, z, c] of [[-40, -2, 48, 34, 1.4, L1], [42, -2, 50, 31, 1.7, L1], [-18, -12, 62, 29, 2.6, L2], [40, -14, 54, 29, 2.9, L2]]) a(zarys(wZarysie(elipsa(x, y, rx, ry, 26), K)), c, 0, 0, z, L);
    a(zarys([[-19, -6], [18, -6], [10, 5], [2, 10.4], [3, 14], [7, 17.4], [3.4, 17.6], [-3, 14.4], [-5, 10.4], [-10, 5]]), '#FFF0C8', 0, 0, 3.3, L); for (const [x, y, c] of [[-26, 6, '#FF6FAE'], [27, 2, '#FFFFFF'], [21, 10, '#FF7AC8'], [-20, 0, '#FFFFFF']]) a(kopulka(3.4, 3.4, .8, 7), c, x, y, 3.2, L);
    // biała furtka
    for (const s of [1, -1]) { for (let i = 0; i < 3; i++) a(plyta([[-4.8, 0], [4.8, 0], [4.8, 18], [0, 23.4], [-4.8, 18]], 2.4, .6, { t: 0 }), W, s * (60 - i * 12.6), -5, 6, { ...G, g: .1 }); for (const y of [0, 9]) a(box(34, 2.8, 1.6), W, s * 49, y, 4.2, G0); }
    // łuk: dwie białe listwy ze szczebelkami
    const lu = (x, ry) => [[-x, -7], [-x, 52], ...Array.from({ length: 13 }, (_, i) => { const t = PI - (i + 1) / 14 * PI; return [cos(t) * x, 52 + sin(t) * ry]; }), [x, 52], [x, -7]]; a(listwa(lu(69, 55), 5.4, 8, 1.4, { t: 0 }), W, 0, 0, 4, G0); a(listwa(lu(83.6, 65), 5.4, 8, 1.4, { t: 0 }), W, 0, 0, 4, G0);
    for (const s of [1, -1]) for (const y of [6, 22, 38, 54]) a(box(12, 2.8, 4), W, s * 76.4, y, 4, G0); for (let i = 1; i < 8; i++) { const t = i / 8 * PI; a(box(12, 2.8, 4), W, cos(t) * 76.4, 52 + sin(t) * 60, 4, { ...G0, rz: t / RAD }); }
    // bluszcz: pęd owija łuk, liście wyrastają z pędu, kwiaty na nim
    const po = t => { const q = clamp((t - .28) / .44) * PI; return t < .28 ? [-76.4, -4 + t / .28 * 56] : t > .72 ? [76.4, 52 - (t - .72) / .28 * 56] : [-cos(q) * 76.4, 52 + sin(q) * 60]; };
    const pn = (t, d) => { const [x, y] = po(clamp(t)), [u, v] = po(clamp(t) + .02), l = Math.hypot(u - x, v - y) || 1; return [x - (v - y) / l * d, y + (u - x) / l * d, (u - x) / l, (v - y) / l]; }, fala = (t, f) => sin(t * 32 + f) * 6.4, C = ['#4FB35A', '#6FCB74', '#3DAA6D'];
    for (const f of [0, 3]) { a(rurka(Array.from({ length: 27 }, (_, i) => { const t = i / 27, [x, y] = pn(t, fala(t, f)); return [x, y, 9 + cos(t * 32 + f) * 1.4]; }), .85, 25, 4), '#3FA35C', 0, 0, 0, F0);
      for (let i = 0; i < 24; i++) { const t = (i + .5) / 25, e = i % 2 ? 1 : -1, [x, y, u, v] = pn(t, fala(t, f) + e * .6), q = 9.6 + (i * 7 % 4) * .7; a(lisc(q, q * .92, q * .17, { t: 0, c: .4 }), C[(i + f) % 3], x, y, 9.6 + (i % 3) * .5, { rz: Math.atan2(-u, v) / RAD + e * (58 + (i * 31 % 34)), g: 0 }); } }
    for (const [t, r, c, m] of [[.04, 6.4, 0], [.13, 5, 1, 1], [.22, 6.4, 2], [.32, 5.4, 1, 1], [.41, 7, 0], [.52, 5.2, 1, 1], [.61, 6.6, 2], [.7, 5.4, 1, 1], [.8, 6.8, 0], [.93, 5.4, 1, 1]]) { const [x, y] = pn(t, fala(t, 0) * .8); kwiat(a, x, y, 12.4, r, ['#FF6FAE', W, '#C06BFF'][c], Y, { ry: x * .16, m }); }
    // skrzynka
    a(kloc(152, 14, 13, 2.4), '#B9773F', 0, -13, 7, { ...G, g: .16 }); a(kloc(155, 4, 15.4, 1.4), '#DDA05E', 0, -6.4, 7, G0); lapa(a, '#FFF3DC', 0, -14, 13.4, 4.4, { gr: 1, n: 11 }); for (const s of [1, -1]) a(kloc(5, 6, 9, 1), '#8C5A33', s * 58, -20, 5, G0);
  }),
  // fontanna: złota rybka pluje wodą prosto na głowę niezadowolonej żaby
  fontanna_o: () => j(a => {
    const K1 = '#D7E3EE', w = { s: [1.36, 1] }, b = grupa(a, 0, 0, -27), wo = '#BFE8FF', w2 = '#8FE3FF';
    b(tocz([[0, 0], [33.4, 0], [34, 1], [33.6, 4.6], [31.8, 6], [31.2, 8]], 26, w), W, 0, 0, 0, G0); b(tocz([[31.2, 7.6], [31, 19]], 26, w), '#46C8D8', 0, 0, 0, G0); b(tocz([[31, 18.6], [33, 19.8], [34.6, 22.4], [33, 26], [30.4, 26], [28.8, 24], [28.6, 20]], 26, w), W, 0, 0, 0, G0);
    b(tocz([[29.4, 22.2], [0, 22.8]], 26, w), '#7CE0FF', 0, 0, 0, G0); b(tocz([[20.2, 22.4], [19.4, 23], [18.2, 22.4]], 20, w), '#C9F0FF', 0, 0, 0, L);
    for (const [t, c] of [[-46, '#FF6FAE'], [0, W], [46, '#FF6FAE']]) lapa(b, c, sin(t * RAD) * 31.1 * 1.36, 13.6, cos(t * RAD) * 31.1, 3.9, { ry: Math.atan2(sin(t * RAD) / 1.36, cos(t * RAD)) / RAD, gr: 1, n: 10 });
    // słupek i górna misa
    b(tocz([[9.6, 22], [6.2, 28], [4.8, 36], [5.8, 46], [15, 52.6], [21.4, 57], [23.8, 62], [23.4, 65], [21, 65.4], [19.8, 61]], 17), K1, 0, 0, 0, { ...G, g: .1 }); b(tocz([[20.6, 62.6], [0, 63.4]], 18), '#7CE0FF', 0, 0, 0, G0); b(tocz([[6.2, 33], [7.4, 34], [7.4, 37.4], [6.2, 38.4]], 12), Y, 0, 0, 0, M0);
    // rybka wygięta w łuk: pyszczek w górę po lewej, ogon w górę po prawej
    const r = grupa(b, 1, 63, 0, { ry: -14 }), O = '#FF8A3D', Zl = '#FFB81F'; r(rurka([[-13.6, 33, 0], [-11.6, 27, 0], [-7.6, 18, 0], [0, 12, 0], [8.6, 13.4, 0], [14.4, 21, 0], [16, 28, 0]], [3.6, 7.4, 10.2, 10.8, 8.2, 4.8, 2.6], 12, 12, { pl: [1, .92] }), O, 0, 0, 0, G0);
    r(rurka([[-13, 22, 0], [-8, 11, 0], [0, 5.4, 0], [9, 8.4, 0]], [2.6, 5.4, 6.2, 2.4], 7, 9, { pl: [1, 1.24] }), '#FFE1A0', 0, 0, 0, G0); r(obw(3.4, 1.6, 12, 7), '#FF6B5E', -13.9, 33.6, 0, { ...G0, rx: -72, ry: -14 }); r(tocz([[3.4, 0], [0, .4]], 10), '#8E1F2E', -13.9, 33.6, 0, { ...G0, rz: 16 });
    for (const s of [1, -1]) { oko(r, -9.8, 24.2, s * 8, 6.4, 7.6, { ry: s > 0 ? -16 : 196, rz: s * 12 }); r(kopulka(4.2, 2.6, .8, 8), '#FF8FA8', -6.6, 17.6, s * 9.5, { ry: s > 0 ? -6 : 186, g: 0 }); r(lisc(13, 10, 1.8), Zl, 1.6, 13, s * 9.4, { ...G0, rz: -s * 118 * s, rx: s > 0 ? -34 : 34, ry: 0 }); for (const [x, y] of [[3.6, 18.4], [8.6, 14.6], [9.4, 20.6]]) r(kopulka(3.4, 3.4, .9, 8), Zl, x, y, s * (x > 9 ? 6.6 : 8.4), { ...G0, ry: s > 0 ? 10 : 170 }); }
    for (const [t, l] of [[-34, 19], [28, 21]]) r(lisc(l, 12, 1.8), Zl, 15.6, 26, 0, { ...G0, rz: t }); r(plyta([[-7, -2], [7, -2], [8.6, 5], [6.4, 9.6], [2.4, 7.6], [-2.4, 6.4], [-6, 2.6]], 2.2, .6, { gl: .2 }), Zl, 1.2, 22, 0, { ...G0, rz: -6 });
    // woda: łuk z pyszczka i kaskada z misy
    a(rurka([[-13, 97, -24], [-17.6, 107, -23], [-25, 111, -21.4], [-32.6, 104, -18.6], [-37, 82, -14.4], [-38.8, 40, -11]], [2.1, 2.6, 2.7, 2.6, 2.4, 2.1], 12, 6), w2, 0, 0, 0, L); a(rurka([[-13.6, 98, -22.4], [-18, 109, -21.4], [-25.4, 113, -19.8], [-33.8, 105, -16.8], [-38, 84, -12.6]], [.3, .8, .9, .7, .3], 8, 3), '#FFFFFF', 0, 0, 0, L);
    obrot(6, (t, i) => { const x = sin(t), z = cos(t); b(rurka([[x * 22.4, 65.2, z * 22.4], [x * 25.6, 62, z * 25], [x * 27.4, 48, z * 26], [x * 28.2, 23, z * 26.2]], [2.2, 2, 1.6, 1.3], 5, 5, { pl: [.6, 1] }), i % 2 ? w2 : wo, 0, 0, 0, L); }, .5);
    // żaba pod strumieniem
    const f = grupa(a, -38.6, 25.4, -11, { ry: -16 }), Z = '#8FC94A'; f(iko(13, 9.2, 11, 1), Z, 0, 4.2, 0, { ...G, g: .16 }); f(kopulka(9, 5.4, 1.5, 9), '#FFF3DC', 0, 3, 4.6, G0); for (const s of [1, -1]) { f(iko(4.6, 4.4, 4.4, 1), Z, s * 3.4, 8.8, 1.4, G0); for (const e of [1, -1]) f(kloc(2.2, .62, .5, .2), I, s * 3.4, 9 + e * .5, 3.5, { ...G0, rz: s * e * 26 }); f(iko(5.4, 3.2, 7.4, 0), '#7BD07C', s * 6, 1.6, .8, { ...G0, ry: s * 24 }); f(iko(3.4, 1.7, 4.4, 0), '#7BD07C', s * 3.2, .8, 5.6, G0); }
    f(rurka(luk(0, 3, 1.9, 150, 30, 5).map(([x, y]) => [x, y, 5.5 - abs(x) * .16]), .28, 5, 4), I, 0, 0, 0, F0); f(tocz([[4.6, 9.4], [5.4, 11.4], [3, 12.4], [0, 12.8]], 9, { f: t => 1 + .12 * sin(t * 5) }), w2, 0, 0, -.4, L); for (const [x, y, z, q] of [[-7.4, 13.4, 1, 1], [7, 14.6, 0, 1.1], [-3.4, 16, 4.4, .9], [4.4, 17, 4, .8]]) f(iko(q * 2, q * 2.4, q * 2, 0), wo, x, y, z, L);
    // lilie wodne
    for (const [x, z, q, k] of [[27, 13, 6, 0], [16, 20.4, 4.4, 1]]) { b(tocz([[q, .2], [q * .9, .7], [0, .5]], 10, { f: t => 1 - .2 * (abs(t - 3) < .32) }), '#4FB35A', x, 22.8, z, G0); if (!k) kwiat(b, x, 25, z, 4, '#FF7AC8', Y, { rx: -70 }); }
  }),
  // altanka: dach jak kocia czapka, w środku stolik z ciastem
  altanka_o: () => j(a => {
    const b = grupa(a, 0, 0, -35.4), w = { s: [1.36, 1] }, T = ['#46C8D8', W], SL = [-50, 50, -103, 103, -154, 154], kx = (t, r) => [sin(t * RAD) * r * 1.36, cos(t * RAD) * r];
    b(tocz([[0, 0], [35, 0], [35.2, 1], [34.8, 5.4], [33.6, 6], [32, 6]], 26, w), '#F1DEB4', 0, 0, 0, G0); b(tocz([[31.6, 5.6], [31.8, 10.6], [30.6, 11.4], [0, 11.6]], 26, w), '#DDA05E', 0, 0, 0, G0);
    for (const t of SL) { const [x, z] = kx(t, 28); b(tocz([[3.8, 11], [4, 15], [2.8, 17], [2.6, 100], [4.2, 104.4]], 8), W, x, 0, z, G0); }
    // barierka z tyłu i po bokach
    for (const [y, r] of [[37, 1.7], [18, 1.1]]) b(rurka(Array.from({ length: 13 }, (_, i) => { const [x, z] = kx(50 + i * 260 / 12, 28); return [x, y, z]; }), r, 16, 5), W, 0, 0, 0, G0); for (let i = 1; i < 21; i++) { const t = 50 + i * 260 / 21, [x, z] = kx(t, 28); pret(b, [x, 18, z], [x, 37, z], 1, 1, W, { ...G0, k: 0 }, 4); }
    // belka, falbanka, dach w pasy, złota kocia głowa na szczycie
    b(tocz([[28.6, 104], [31.6, 104], [32.4, 106], [32.4, 112]], 26, w), W, 0, 0, 0, G0); { const n = 80, K = (r, y) => Array.from({ length: n }, (_, i) => { const t = i / n * PI * 2; return [cos(t) * r * 1.36, y ? y : 106.4 - 7 * abs(sin(t * 8)) ** .55, sin(t) * r]; }); b(skora([K(34.6, 0), K(35.2, 113)]), '#FF6FAE', 0, 0, 0, G0); }
    dziel(b, tocz([[35.6, 110.8], [36.4, 112], [35.6, 114], [27, 121], [18.4, 131], [11.4, 142], [6, 151], [0, 156]], 24, { ...w, od: PI / 8 }), T, (x, y, z) => Math.floor(((Math.atan2(z, x / 1.36) + PI * 2 + PI / 24) % (PI * 2)) / (PI / 4)) % 2, 0, 0, 0, G0); b(tocz([[0, 112], [35.4, 111]], 24, w), '#7BE3EE', 0, 0, 0, F0); pret(b, [0, 88, 3], [0, 112, 3], .5, .5, Y, { ...M0, k: 0 }, 5); b(tocz([[0, 77], [4.4, 77.4], [5.6, 80], [5.4, 85], [3.6, 88.4]], 9), '#FFF3B0', 0, 0, 3, L); for (const y of [77, 88]) b(wal(4.6, 5, 2, 9), Y, 0, y, 3, M0);
    // krzaki z kwiatami przy wejściu
    for (const [x, z, s, f] of [[-41, 21, 17, 0], [-30, 29, 13, 1], [42, 20, 18, 2], [30.4, 29, 13, 3]]) b(krzak(s, s * .92, s, 10, 6, .1, f), f & 1 ? '#6FCB74' : '#4FB35A', x, s * .4, z, { g: .22 }); for (const [x, y, z, r, c] of [[-43, 10, 29, 3.4, W], [-36, 14, 26.6, 3, '#FF6FAE'], [-28.4, 9, 35, 3, Y], [43.6, 9, 28.6, 3.4, '#FF6FAE'], [37, 14.4, 26, 3, W], [29.6, 8.4, 35.4, 3, '#C06BFF']]) kwiat(b, x, y, z, r, c, c === Y ? '#FF8A3D' : Y, { m: 1, rx: -24, ry: x * .5 });
    { const g = grupa(b, 0, 158.6, 0); g(iko(17, 15, 15, 1), Y, 0, 4.6, 0, M0); for (const s of [1, -1]) g(plyta([[-4.2, 0], [4.2, 0], [0, 8]], 3, .8), Y, s * 5.2, 8.4, 0, { ...M0, rz: -s * 18 }); for (const s of [1, -1]) g(kopulka(2, 2.6, .8, 7), I, s * 3, 5.6, 7.2, { ...G0, ry: s * 20 }); g(tocz([[3, -8], [5, -5.4], [5, -3.6], [3, -1.6]], 10), Y, 0, 0, 0, M0); }
    // stolik z ciastem truskawkowym, dwa stołki
    b(tocz([[13.8, 14], [13, 18], [12.2, 31.6], [11.6, 32.6], [0, 32.6]], 20, { f: (t, y) => y < 20 ? 1 + .07 * sin(t * 7) : 1 }), '#FF7A8C', 0, 0, 3, { g: .1 }); b(tocz([[13.3, 25.4], [13, 28]], 20), W, 0, 0, 3, F0); b(tocz([[8, 32.4], [8.2, 33.4], [0, 33.6]], 14), W, 0, 0, 3, G0); b(tocz([[6.4, 33.2], [6.4, 38.6]], 14), '#FFE1A0', 0, 0, 3, F0); b(tocz([[6.6, 35.2], [6.6, 36.6]], 14), '#FF4F93', 0, 0, 3, F0); b(tocz([[6.8, 38], [7, 39.6], [5.8, 41], [0, 41.4]], 14), W, 0, 0, 3, G0);
    obrot(5, t => b(tocz([[0, 0], [1.4, .8], [1.2, 2.4], [0, 3.2]], 6), R, sin(t) * 4.2, 40.8, 3 + cos(t) * 4.2, G0)); b(tocz([[0, 0], [1.7, .8], [1.5, 2.8], [0, 4]], 7), R, 0, 41, 3, G0); for (const s of [1, -1]) { b(tocz([[4.4, 11], [5.6, 12], [4, 17], [5.8, 21.6]], 9), W, s * 21, 0, 7, G0); b(tocz([[6.2, 21], [7, 23], [6.2, 25.4], [0, 26.2]], 12), Y, s * 21, 0, 7, G0); }
  }),
  // dmuchany basen: flaming w okularach, wyspa z palmą, koło-pączek i kot z rurką do nurkowania
  basenik_o: () => j(a => {
    const lu = (y, t0, t1, n) => Array.from({ length: n + 1 }, (_, i) => { const t = mix(t0, t1, i / n) * RAD; return [31 + cos(t) * 6.8, y + sin(t) * 6.9]; });
    a(owal(lu(6.8, -90, 74, 4), 32, 77), '#46B4FF', 0, 0, 0, { ...G, g: .06 }); a(owal(lu(19.6, -74, 74, 4), 32, 77), W, 0, 0, 0, G0); a(owal(lu(32.4, -74, 214, 7), 32, 77), Y, 0, 0, 0, G0); a(owal([[27, 32.6], [0, 33.4]], 32, 77), '#5CE0E6', 0, 0, 0, G0); for (const r of [22]) a(owal([[r, 32.7], [r - .7, 33.6], [r - 1.7, 32.7]], 32, 77 * (r / 23)), '#C9F0FF', 0, 0, 0, L);
    for (const [x, c] of [[-58, '#46C8D8'], [0, '#FF6FAE'], [58, '#46C8D8']]) lapa(a, c, x, 19.4, 37.5, 5, { gr: 1.1, n: 10 });
    // flaming
    const f = grupa(a, -56, 34, 0, { ry: 8 }), P = '#FF6FAE'; f(obw(15.4, 6.6, 16, 7), P, 0, 3.4, 0, { ...G0, rx: 90 }); f(rurka([[-13, 5, 0], [-20, 16, 0], [-19, 29, 0], [-11, 39, 0], [-10, 50, 0], [-17, 56, 0]], [6.2, 5.2, 4.4, 4, 4.2, 5], 11, 8), P, 0, 0, 0, G0); f(iko(15, 13.6, 13, 1), P, -18.4, 56.4, 0, G0);
    f(rurka([[-23.6, 55.6, 0], [-29.6, 54.4, 0], [-32.6, 50.6, 0]], [3.8, 3.2, 1.6], 5, 7), W, 0, 0, 0, G0); f(rurka([[-30.6, 53.2, 0], [-33, 50.2, 0], [-33, 47, 0]], [2.9, 2.3, .8], 4, 7), I, 0, 0, 0, G0);
    for (const s of [1, -1]) { f(kopulka(8.4, 7.4, 1.6, 10), I, -20.6, 58, s * 6, { ...G0, ry: s > 0 ? -14 : 194 }); f(poly4(-1.6, -2, 1.4, 4, 1.4), '#FFFFFF', -21.4, 58, s * 7.7, { ...L, ry: s > 0 ? -14 : 194 }); f(wyg(kopulka(21, 14, 4.4, 11), (x, y, z) => [x, y + x * x * .02, z], 1), '#FF9CC6', 4, 7, s * 20.4, { g: 0, ry: s > 0 ? 6 : 174, rz: s * 10 }); } f(kloc(1.4, 1.4, 12.6, .3), I, -23.6, 59.4, 0, G0); f(tocz([[0, 0], [4.4, 1.6], [4, 5], [0, 10]], 8), '#FF9CC6', 17.4, 6, 0, { g: 0, rz: -52 });
    // wyspa z palmą
    const p = grupa(a, 64, 32, -5); p(tocz([[21, -1], [21, 3], [18.6, 6], [10, 8.6], [0, 9.4]], 16, { f: t => 1 + .05 * sin(t * 4) }), '#F1DEB4', 0, 0, 0, F0); { const S = []; for (let i = 0; i < 6; i++) { const y = 7 + i * 10.6, x = -5 + .055 * i * i * 10.6 * .5, r = 5.6 - i * .38; S.push([y, r * .78, r * .78, x], [y + 5, r * 1.08, r * 1.08, x + .6]); } S.push([72, 2.8, 2.8, 5]); p(loft(S, 9), '#B9773F', 0, 0, 0, { ...G, g: .1 }); }
    for (const [t, l, c] of [[14, 42, -1.5], [80, 40, -1.4], [140, 38, -1.5], [205, 38, -1.4], [262, 40, -1.5], [318, 43, -1.4]]) grupa(p, 5, 72, 0, { ry: t, rx: 48, kol: 'YXZ' })(wyg(lisc(l, 17, 2.6, { c, w: 1 }), (x, y, z) => [x, y, z - abs(x) * .34], 1), t % 4 ? '#46C878' : '#8FC94A', 0, 0, 0, G0); for (const [x, z] of [[-1, 4], [9, 4.6]]) p(iko(7.4, 7.4, 7.4, 1), '#8C5A33', x, 68.6, z, G0);
    // pączek z polewą
    const d = grupa(a, 2, 36.4, 7, { rx: 10, rz: -7 }); d(obw(9.6, 4.7, 15, 7), '#DDA05E', 0, 0, 0, { ...G0, rx: 90 }); d(tocz([[4.9, .4], [5.2, 3.2], [7.6, 5.4], [9.6, 5.9], [12, 5.2], [14, 3], [14.8, -.4]].reverse(), 17, { f: (t, y) => 1 + (y < 0 ? .025 * sin(t * 6) : 0) }), '#FF7AC8', 0, 0, 0, G0); for (let i = 0; i < 10; i++) { const t = i * .628 + .2, r = 8 + (i % 3) * 1.9; d(box(2.6, .9, .9), [Y, W, '#46C8D8', R][i % 4], cos(t) * r, 5.7 - (i % 3 === 2 ? .5 : 0), sin(t) * r, { ...G0, ry: i * 67 }); }
    // nurek: uszy, maska i rurka
    const n = grupa(a, 27, 32.6, 13, { ry: -10 }), O = '#F28A2E'; n(tocz([[8.8, -1], [8.8, 4], [7, 8.4], [3.4, 10.6], [0, 11]], 13, { s: [1.08, 1] }), O, 0, 0, 0, F0); for (const s of [1, -1]) { n(plyta([[-3.6, 0], [3.6, 0], [0, 7.4]], 2.6, .7), O, s * 5.4, 7.4, -.6, { g: 0, rz: -s * 20 }); n(zarys([[-1.8, 0], [1.8, 0], [0, 4]]), '#F0908A', s * 5.6, 8.2, .8, { g: 0, rz: -s * 20 }); } n(plyta(ramka(0, 0, 16, 8.4, 3.4, 2), 3.4, .9), '#46B4FF', 0, 4.4, 8.4, G0); n(plyta(ramka(0, 0, 12.6, 5.4, 2.2, 2), .8, .2, { t: 0 }), '#C9F0FF', 0, 4.4, 10.1, L); for (const s of [1, -1]) n(kopulka(2.6, 3.4, .5, 8), I, s * 2.9, 4.3, 10.4, G0); n(rurka([[9.4, .6, 6], [11, 3.4, 5], [11, 9, 4], [11, 17, 4]], 1.15, 7, 6), R, 0, 0, 0, G0); n(wal(1.5, 1.5, 3, 7), Y, 11, 16.4, 4, G0);
    a(tocz([[12.4, 33], [11.8, 33.9], [10.4, 33]], 14, { s: [1.1, 1] }), '#FFFFFF', 27, -.1, 13, L);
  }),
  // leżak z kocią poduszką
  lezak_o: () => j(a => {
    const D = '#DDA05E', D2 = '#B9773F', T = '#46C8D8'; for (const s of [1, -1]) { pret(a, [s * 19, 1.6, 25], [s * 19, 53, -23], 1.7, 1.7, D, G0, 7); pret(a, [s * 15.6, 1.6, -25], [s * 15.6, 27, 17], 1.7, 1.7, D2, G0, 7); a(wal(1.9, 1.9, 8, 7), Y, s * 17.4, 20.9, 7, { ...M0, rz: 90 }); }
    for (const [y, z, w] of [[52, -22.2, 42], [3.4, 23.4, 41], [26, 15.6, 35], [3.2, -22.4, 34]]) a(wal(1.5, 1.5, w, 7), D, 0, y, z, { ...G0, rz: 90 });
    const Q = new THREE.CatmullRomCurve3([[0, 53.4, -23], [0, 38, -16], [0, 25, -7], [0, 19, 3], [0, 21, 11], [0, 27.4, 16.4]].map(p => new THREE.Vector3(...p))); for (let i = 0; i < 5; i++) a(pole((u, v) => { const p = Q.getPoint(v); return [-14.5 + (i + u) * 5.8, p.y, p.z]; }, 1, 9, { gr: .9 }), i % 2 ? W : T, 0, 0, 0, F0);
    const b = grupa(a, 0, 47, -16.6, { rx: -22 }); b(loft([[-5.9, 6.4, 1.2], [-5, 9.8, 2.8], [-2.4, 11.4, 3.8], [2.4, 11.4, 3.8], [5, 9.8, 2.8], [5.9, 6.4, 1.2]], 14, { e: 2.6 }), '#FF9CC6', 0, 0, 0, F0); for (const s of [1, -1]) { b(plyta([[-3.6, 0], [3.6, 0], [0, 6]], 3, .9), '#FF9CC6', s * 6.4, 4.2, 0, { g: 0, rz: -s * 14 }); b(rurka(luk(s * 4, 1.4, 1.7, 200, 340, 4).map(p => [...p, 3.5]), .34, 4, 4), I, 0, 0, 0, F0); b(kopulka(2.4, 1.5, .4, 7), '#FF4F93', s * 6.6, -1.4, 2.9, { g: 0, ry: s * 20 }); } b(kopulka(1.6, 1.1, .6, 6), '#FF4F93', 0, -.6, 3.7, G0);
    // słomkowy kapelusz na rogu
    const h = grupa(a, 19.4, 53, -22, { rz: -24, rx: 10 }); h(tocz([[12.6, -1.6], [12.8, -1], [7, .2], [6.4, 5], [4.6, 7.4], [0, 8]], 16, { f: (t, y, r) => r > 10 ? 1 + .05 * sin(t * 3) : 1 }), '#FFE1A0', 0, 0, 0, F0); h(tocz([[0, -.6], [12.6, -1.6]], 16, { f: (t, y, r) => r > 10 ? 1 + .05 * sin(t * 3) : 1 }), '#F0C07A', 0, 0, 0, F0); h(tocz([[7.2, .4], [7, 2.8]], 16), R, 0, 0, 0, G0);
  }),
  // parasol ze stolikiem i lemoniadą
  parasol_o: () => j(a => {
    const C = [R, W]; a(tocz([[0, 0], [11, 0], [11.4, 1], [10.4, 4], [3.4, 5.6], [3, 7]], 14), '#D7E3EE', 0, 0, 0, G0); pret(a, [0, 5, 0], [0, 95, 0], 1.5, 1.5, W, G0, 8); a(tocz([[2.4, 28], [3.4, 30.4]], 9), W, 0, 0, 0, G0); a(tocz([[0, 30], [21, 30.4], [22, 31.4], [22, 32.8], [21, 33.8], [0, 34]], 24), '#46C8D8', 0, 0, 0, G0); a(tocz([[17.4, 33.7], [17, 34.2], [16, 34.2]], 24), W, 0, 0, 0, F0);
    const K = 48, fal = (r, y, d) => Array.from({ length: K }, (_, i) => { const t = i / K * PI * 2 + PI / 16, k = d ? abs(sin((t - PI / 16) * 8)) ** .6 * d : 0; return [cos(t) * r, y - k, sin(t) * r]; }), sek = (x, y, z) => Math.floor(((Math.atan2(z, x) - PI / 16 + PI * 4) % (PI * 2)) / (PI / 8)) % 2;
    dziel(a, skora([fal(40.6, 72, 5), fal(40.2, 74, 0), fal(35, 81, 0), fal(24, 88.6, 0), fal(11, 93.6, 0), [[0, 95.4, 0]]]), C, sek, 0, 0, 0, G0); a(skora([[[0, 94.4, 0]], fal(23.4, 87.6, 0).filter((_, i) => i % 2), fal(39.6, 72.8, 0).filter((_, i) => i % 2)]), '#FFE1E8', 0, 0, 0, F0); a(iko(6, 6, 6, 1), Y, 0, 98, 0, M0);
    for (const s of [1, -1]) { const g = grupa(a, s * 10, 34, 7 - s * 2); g(tocz([[2.8, 0], [3.6, 9.6]], 10), '#FFD93B', 0, 0, 0, G0); g(tocz([[3.6, 9], [3.9, 9.4], [3.9, 11.8], [3.4, 11.8], [3.3, 10]], 10), '#EAF7FF', 0, 0, 0, G0); g(tocz([[3.5, 10], [0, 10.4]], 10), '#FFF1B8', 0, 0, 0, M0); pret(g, [.6, 6, 0], [2.6, 18, -1], .5, .5, s > 0 ? '#FF4F93' : '#46C878', { ...G0, k: 0 }, 5); g(wal(3.2, 3.2, .9, 10), '#FFD93B', -3.4, 11.8, 1, { ...G0, rx: 90 }); g(wal(2.5, 2.5, 1.1, 9), '#FFF3DC', -3.4, 11.8, 1, { ...G0, rx: 90 }); }
    for (const [x, z, t] of [[-2, 13, 10], [-9, -7, 60]]) { const g = grupa(a, x, 34, z, { ry: t, rx: -14 }); g(plyta([[-7, 6.4], ...luk(0, 6.4, 7, 180, 360, 7).slice(1, -1), [7, 6.4]], 2.2, .3), '#2F8743', 0, 0, 0, G0); g(plyta([[-6, 6.7], ...luk(0, 6.7, 6, 180, 360, 7).slice(1, -1), [6, 6.7]], 2.8, .3), '#FF5A6E', 0, 0, 0, F0); for (const [u, v] of [[-2.6, 4.4], [0, 3], [2.6, 4.4]]) g(box(.7, 1.2, 3), I, u, v, 0, F0); }
  }),
  // półka: kaktus z buzią, tulipany, bluszcz zwisający z niebieskiej doniczki, ślimak na stosie doniczek, rozchodnik
  polka_o: () => j(a => {
    a(kloc(110, 3.4, 20, 1.1), '#DDA05E', 0, 0, 0, G0); for (const s of [1, -1]) a(plyta([[-9, -1.4], [-9, -14], [-6.4, -14], [6, -4], [7, -1.4]].map(([x, y]) => [x, y]), 3, .7, { gl: .3 }), '#B9773F', s * 42, 0, 0, { ...G0, ry: -90 });
    // kaktus
    donica(a, -44, 1.6, 0, 7, 9, '#FF8A5C', { n: 12 }); a(tocz([[5, 8], [6.6, 11], [7, 16], [6.2, 20.4], [3.6, 23.4], [0, 24]], 16, { f: t => 1 + .05 * cos(t * 8) }), '#4FB35A', -44, 1.6, 0, { ...G, g: .14 }); for (const s of [1, -1]) a(rurka([[s * 5.6, 0, 0], [s * 9.6, .4, 0], [s * 10.4, 5 + s, 0]], [1.9, 2.2, 1.9], 5, 6), '#4FB35A', -44, 14.4 + s, 0, G0); buzia(a, -44, 16, 6.7, 1.8, { kat: 16, z: u => -.08 * u * u }); kwiat(a, -44, 26.4, .6, 4, '#FF6FAE', Y, { rx: -62, m: 1 });
    // tulipany
    donica(a, -22, 1.6, 0, 6.2, 8, Y, { n: 11 }); for (const [x, z, h, c, t] of [[-3, .6, 13, '#FF4F93', 8], [0, -1, 16.4, '#FF6B5E', 0], [3.2, 1, 12.6, '#C06BFF', -9]]) { const b = grupa(a, -22 + x * .5, 9, z, { rz: t }); pret(b, [0, 0, 0], [0, h - 1, 0], .5, .5, '#4FB35A', { g: 0, k: 0 }, 5); b(tocz([[0, 0], [2.4, 1], [2.9, 3.4], [2.1, 6.4], [0, 5]], 9, { f: (q, y) => y > 6 ? 1 + .3 * cos(q * 3) : 1 }), c, 0, h - 1.4, 0, G0); } for (const [r, y] of [[36, 20], [-38, -20], [8, 0]]) a(lisc(12, 3.6, .6, { w: 1, c: .5 }), '#6FCB74', -22, 8.6, 1.4, { rz: r, g: .1 });
    // zwisający bluszcz
    donica(a, 0, 1.6, 0, 6.6, 9.4, '#46B4FF', { n: 12, c2: W }); a(krzak(13, 8.6, 13, 11, 6, .12), '#4FB35A', 0, 13.4, 0, { g: .2 }); for (const [x, z, l, i] of [[-5, 5, 26, 7], [1, 6.4, 32, 8], [6, 4.6, 22, 6]]) bluszcz(a, [[x, 13.6, z * .8], [x * 1.3, 11, z * 1.5], [x * 1.4, 3, z + 5.4], [x * 1.25 + 1, 12 - l, z + 5.2]], .4, i, 5.2, ['#6FCB74', '#4FB35A']);
    // ślimak na odwróconych doniczkach
    for (const [y, r] of [[1.6, 6.4], [7.6, 5.4]]) { a(tocz([[r, 0], [r * 1.04, .5], [r * 1.02, 2], [r * .9, 2.2], [r * .68, 6.6], [0, 6.8]], 12), y < 5 ? '#FF8A5C' : '#FF6B35', 21, y, 0, { ...G, g: .1 }); }
    { const b = grupa(a, 21, 14.4, 0, { ry: -24 }); b(rurka([[8, .6, 0], [3, 1.4, 0], [-3.4, 1.5, 0], [-6.6, 2.6, 0], [-7.4, 6, 0]], [.6, 1.6, 2, 2, 1.7], 9, 7), '#FFE1A0', 0, 0, 0, G0); const S = []; for (let i = 0; i <= 26; i++) { const t = i / 26 * 13.6, r = 4.7 - t * .3; S.push([1.6 - cos(t) * r * .62, 6.4 + sin(t) * r * .62 - .6, (i / 26) * 1.6]); } b(rurka(S, [2.9, 2.7, 2.2, 1.6, .9], 24, 7), '#FF7AC8', 0, 0, 0, G0); for (const s of [1, -1]) { pret(b, [-7.4, 6.4, s * .7], [-8.4, 10, s * 1.6], .36, .3, '#FFE1A0', { ...G0, k: 0 }, 4); b(iko(1.9, 2.1, 1.9, 0), I, -8.5, 10.6, s * 1.7, G0); } }
    // rozchodnik
    donica(a, 43, 1.6, 0, 7, 8, '#8A4FD0', { n: 12 }); for (const [n, l, e, y, c] of [[8, 9.6, 62, 9.4, '#46C878'], [6, 7.6, 36, 10, '#7BD07C'], [4, 5.4, 14, 10.6, '#8FE3C8']]) obrot(n, t => grupa(a, 43, y, 0, { ry: t / RAD, rx: e, kol: 'YXZ' })(lisc(l, l * .56, 1.6, { w: 1, c: .5 }), c, 0, 0, 0, G0), n * .3);
  }),
  // druga półka: dwa koty z doniczek, skrzynka z sadzonkami, słój świetlików, konewka
  polka2_o: () => j(a => {
    a(kloc(110, 3.4, 20, 1.1), '#DDA05E', 0, 0, 0, G0); for (const s of [1, -1]) a(plyta([[-9, -1.4], [-9, -14], [-6.4, -14], [6, -4], [7, -1.4]], 3, .7, { gl: .3 }), '#B9773F', s * 42, 0, 0, { ...G0, ry: -90 });
    // doniczka-kot z bujną trawą
    { const b = grupa(a, -43, 1.6, 0); b(tocz([[0, 0], [5.6, 0], [6.4, .6], [7.8, 9], [7.6, 10.4], [6.6, 10.4], [6.4, 9], [0, 8.8]], 15), '#F28A2E', 0, 0, 0, { g: .12 }); for (const s of [1, -1]) { b(plyta([[-2.8, 0], [2.8, 0], [0, 5]], 1.8, .5), '#F28A2E', s * 4.4, 9, 4, { g: 0, rz: -s * 14, ry: s * 30 }); b(zarys([[-1.4, 0], [1.4, 0], [0, 2.6]]), '#F0908A', s * 4.55, 9.7, 5, { g: 0, rz: -s * 14, ry: s * 30 }); } buzia(b, 0, 5.4, 7.3, 1.75, { kat: 18, z: u => -.07 * u * u }); for (let i = 0; i < 9; i++) { const t = i * 2.4, r = 1 + (i % 3) * 1.6; grupa(b, cos(t) * r, 8, sin(t) * r, { ry: -t / RAD, rz: -8 - (i % 3) * 13 })(lisc(12 - (i % 3) * 1.6, 2.2, .5, { w: 1, c: .3 }), i % 2 ? '#6FCB74' : '#4FB35A', 0, 0, 0, F0); } }
    // skrzynka z sadzonkami
    a(kloc(26, 7, 12, .9), '#46C8D8', -18, 5.2, 0, G0); a(kloc(27.4, 2, 13.4, .7), W, -18, 8.4, 0, G0); a(box(24.6, .6, 10.6), '#5B3A2A', -18, 9.3, 0, F0); for (let i = 0; i < 4; i++) { const x = -27 + i * 6, z = i % 2 ? 1.6 : -1.6, h = 4 + (i * 3 % 4); pret(a, [x, 9, z], [x, 9.4 + h, z], .4, .4, '#6FCB74', { g: 0, k: 0 }, 4); for (const s of [1, -1]) a(lisc(4.8, 3.2, .6, { c: .5 }), i % 2 ? '#6FCB74' : '#8FC94A', x, 9 + h, z, { rz: -s * 58, g: 0 }); }
    // słój świetlików
    { const b = grupa(a, 7, 1.6, 0); b(tocz([[0, 0], [6, 0], [6.8, .8], [6.8, 11], [5, 13], [4.6, 14]], 14), '#C9F0FF', 0, 0, 0, L); b(tocz([[4.4, 13.6], [5.6, 14], [5.6, 16.6], [5, 17.2], [0, 17.4]], 14), Y, 0, 0, 0, M0); for (const [x, y, q] of [[-3, 4, 1.5], [2.6, 6.4, 1.7], [-1, 9.4, 1.4], [4.4, 10.4, 1.1], [-4.6, 7.4, 1]]) { const z = Math.sqrt(6.8 ** 2 - x * x); b(kopulka(q * 2.1, q * 2.1, .7, 8), '#FFE36B', x, y, z - .1, { ...L, ry: Math.asin(x / 6.8) / RAD }); b(kopulka(q * .9, q * .9, .3, 6), '#FFFDF6', x, y, z + .55, { ...L, ry: Math.asin(x / 6.8) / RAD }); } }
    // mała konewka z serduszkiem
    { const b = grupa(a, 29, 1.6, 0, { ry: 14 }), C = '#FF4F93'; b(tocz([[0, 0], [5.6, 0], [6, .6], [5.2, 10], [4.6, 10.6], [4, 10], [0, 9.4]], 13), C, 0, 0, 0, { ...G, g: .12 }); b(rurka([[4.6, 3, 0], [8, 5, 0], [11, 10, 0]], [1.7, 1.2, 1], 5, 6), C, 0, 0, 0, G0); b(tocz([[.9, 0], [2.4, 2.4], [2.2, 3], [0, 3.4]], 9), Y, 11, 9.6, 0, { ...M0, rz: -36 }); b(rurka([[-4.4, 9.4, 0], [-8.4, 10, 0], [-9, 5.6, 0], [-5.4, 3, 0]], .85, 8, 5), C, 0, 0, 0, G0); b(serce(2.3, 1.2, 12, [.7, 1, .7], [.7, 0, -.7]), W, 0, 5.2, 5.5, G0); }
    // odwrócona doniczka-kot (kremowa) z kwiatem na głowie
    { const b = grupa(a, 47, 1.6, 0, { ry: -14 }); b(tocz([[5.6, 0], [5.8, .6], [5.4, 7], [4.2, 9.6], [0, 10.6]], 13), '#FFF3DC', 0, 0, 0, G0); for (const s of [1, -1]) b(plyta([[-2, 0], [2, 0], [0, 3.8]], 1.6, .4), '#FFF3DC', s * 3, 8, 0, { ...G0, rz: -s * 20 }); buzia(b, 0, 5.4, 5.35, 1.4, { kat: 16, z: u => -.1 * u * u }); kwiat(b, 0, 11.6, .6, 3.4, '#FF8A3D', Y, { rx: -56, m: 1 }); }
  }),

  /* ---------------------------------------------------------------- wielkie rzeczy między torami */
  konewka_o: () => j(a0 => {
    const a = grupa(a0, 0, 0, 0, { s: .82 }), C = '#46B4FF'; a(tocz([[0, 0], [4.5, 0], [5, .5], [4.7, 4.4], [4.4, 8.6], [4, 9.3], [3.4, 9], [3.2, 7.8]], 18), C, 0, 0, 0, { ...G, g: .12 }); a(tocz([[3.4, 7.7], [0, 7.8]], 18), '#8FE3FF', 0, 0, 0, G0); a(tocz([[5, 1.8], [5.08, 2.1], [4.78, 6.2], [4.62, 6.4]], 18), W, 0, 0, 0, G0); lapa(a, '#FF4F93', 0, 4, 4.92, 1.55, { gr: .3, rx: -4, z: u => -.09 * u * u });
    a(rurka([[3.8, 2, 0], [6.4, 3.4, 0], [8, 6.8, 0], [9.2, 10, 0]], [1.6, 1.25, 1, .85], 8, 7), C, 0, 0, 0, G0); { const b = grupa(a, 9, 9.8, 0, { rz: -46 }); b(tocz([[.9, 0], [2.7, 2.6], [2.9, 3.3], [2.4, 3.8], [0, 4]], 12), Y, 0, 0, 0, M0); obrot(5, t => b(kopulka(.7, .7, .16, 5), '#8C5A33', cos(t) * 1.5, 3.86, sin(t) * 1.5, { rx: -90, g: 0 })); }
    a(rurka([[4.1, 8.8, 0], [3, 12.2, 0], [-2.4, 13.8, 0], [-7.4, 11, 0], [-7.8, 6.4, 0], [-4.4, 3, 0]], [.8, .75, .8, .8, .75, .8], 14, 6), '#2F6FE0', 0, 0, 0, G0); for (const [x, y, r] of [[13, 8.8, .75], [14.4, 6.2, .65], [12.6, 4.8, .6], [14.6, 2.6, .7], [13, 1.2, .55]]) a(kropla(r, 6), '#5CE0E6', x, y, (x * 7 % 3) - 1, { ...G0, rz: 20 });
  }, -2, 0),
  // doniczka z buzią i wielkim różowym kwiatem
  doniczka_o: () => j(a0 => {
    const a = grupa(a0, 0, 0, 0, { s: .84 }), C = '#FF8A5C', C2 = '#FF6B35'; a(tocz([[0, 0], [3.8, 0], [4.3, .5], [5, 5.6]], 18), C, 0, 0, 0, { ...G, g: .14 }); a(tocz([[5, 5.4], [5.5, 5.6], [5.6, 7], [5.2, 7.4], [4.6, 7.2], [4.4, 6.4]], 18), C2, 0, 0, 0, G0); a(tocz([[4.6, 6.6], [0, 7]], 14), '#5B3A2A', 0, 0, 0, F0); buzia(a, 0, 3.2, 4.78, 1.25, { kat: 20, rx: 6, z: u => -.105 * u * u, rum: '#F2384C' });
    a(rurka([[0, 6.6, 0], [-.7, 8.6, 0], [.4, 11.6, .4]], .5, 5, 6), '#3C9A4C', 0, 0, 0, G0); for (const [s, r, l] of [[1, 58, 6.6], [-1, 52, 7.4]]) a(wyg(lisc(l, 4, .7, { c: .7 }), (x, y, z) => [x, y, z], 1), '#6FCB74', 0, 6.8 + (s > 0 ? .6 : 0), .3, { rz: -s * r, rx: 10, g: 0 });
    const f = grupa(a, .5, 13.4, .9, { rx: -16, rz: -8 }); for (const [q, r, d, c] of [[8, 0, -.4, '#FF6FAE'], [8, .39, .2, '#FF7AC8']]) obrot(q, t => f(kul(2.7, 4.2, 1.1, 7, 4), c, sin(t + r) * 2.7, cos(t + r) * 2.7, d, { ...G0, rz: -(t + r) / RAD })); f(kopulka(4, 4, 1.5, 12), Y, 0, 0, .5, G0); f(kopulka(4, 4, 1, 12), '#FF6FAE', 0, 0, -.7, { ...G0, ry: 180 }); f(kopulka(2, 2, .5, 8), '#FF8A3D', 0, 0, 1.75, G0);
  }),
  // słonecznik z kocią miną
  slonecznik_o: () => j(a => {
    a(tocz([[4.7, 0], [4.5, .8], [3.3, 1.7], [1.7, 2.2], [0, 2.3]], 18, { f: t => 1 + .06 * sin(t * 3) }), '#6FCB74', 0, 0, 0, { g: .14 }); a(rurka([[0, 1, 0], [.5, 4, 0], [-.3, 8, 0], [0, 11.4, 0]], [.75, .65, .6, .6], 8, 6), '#4FB35A', 0, 0, 0, G0); for (const [s, y, l, r] of [[1, 3.8, 6.6, 58], [-1, 5.4, 6, 55], [1, 7.4, 4.6, 50]]) a(lisc(l, 4.4 * l / 6, .8, { c: .8 }), s > 0 ? '#6FCB74' : '#8FC94A', 0, y, .3, { rz: -s * r, rx: 14, g: 0 });
    for (const [x, z, h] of [[-3, 1.6, 2.6], [3.2, 1.4, 2.2]]) kepka(a, x, .3, z, h, 4);
    const f = grupa(a, 0, 12.4, .7, { rx: -8 }); f(platki(5.9, 13, 1.2, .62), '#FFB24A', 0, 0, -.5, F0); f(platki(5.3, 13, 1.4, .62), '#FFD23A', 0, 0, .1, { ...G0, rz: 14 }); f(tocz([[0, -1.3], [2.6, -1.1], [3.6, -.2]], 14), '#4FB35A', 0, 0, 0, { ...G0, rx: 90 }); f(tocz([[3.6, .3], [3.7, .9], [2.8, 1.7], [0, 2]], 18), '#8C5A33', 0, 0, 0, { ...G0, rx: 90 }); buzia(f, 0, -.1, 1.86, 1.12, { kat: 14, z: (u, v) => -.035 * (u * u + v * v), rum: '#FF8FA8' });
  }),
  // muchomor-domek z drzwiczkami i małym sąsiadem
  muchomor_o: () => j(a => {
    a(tocz([[0, 0], [3.6, 0], [3.9, .6], [3.3, 3.4], [2.7, 7]], 16), '#FFF3DC', 0, 0, 0, { ...G, g: .1 }); a(tocz([[2.6, 6.2], [5.8, 6.6], [6.5, 7.1]], 20), '#FFE1A0', 0, 0, 0, F0); const cp = [[6.5, 6.9], [6.8, 7.6], [6.4, 9.2], [5, 11.3], [2.7, 12.7], [0, 13.2]]; a(tocz(cp, 20), R, 0, 0, 0, { ...G, g: .06 });
    const na = (t, y) => { let i = 0; while (i < cp.length - 2 && y > cp[i + 1][1]) i++; const [r0, y0] = cp[i], [r1, y1] = cp[i + 1], r = mix(r0, r1, (y - y0) / (y1 - y0)), e = Math.atan2(r0 - r1, y1 - y0) / RAD; return [sin(t * RAD) * r, y, cos(t * RAD) * r, e]; }; for (const [t, y, q] of [[-8, 9.6, 2.5], [-52, 8.8, 1.9], [38, 8.6, 2], [78, 10, 2.3], [-96, 10.2, 2.2], [14, 12, 1.8], [-50, 11.8, 1.5], [150, 9.4, 2.4], [-150, 9, 2]]) { const [x, yy, z, e] = na(t, y); grupa(a, x, yy, z, { ry: t, rx: -e, kol: 'YXZ' })(kopulka(q, q, .34, 9), W, 0, 0, -.12, G0); }
    // drzwiczki i okienko
    { const b = grupa(a, -.7, .3, 3.55, { rx: -5, ry: -10 }); b(plyta([[-1.35, 0], [1.35, 0], [1.35, 2.2], ...luk(0, 2.2, 1.35, 20, 160, 4), [-1.35, 2.2]], .7, .16, { t: 0 }), '#B9773F', 0, 0, .1, G0); b(listwa([[-1.5, 0], [-1.5, 2.2], ...luk(0, 2.2, 1.5, 155, 25, 4), [1.5, 2.2], [1.5, 0]], .5, .8, .15, { t: 0 }), '#8C5A33', 0, 0, .2, G0); b(iko(.5, .5, .5, 0), Y, .8, 1.6, .55, M0); } { const b = grupa(a, 2, 4.6, 2.35, { ry: 40, rx: -6 }); b(kopulka(1.7, 1.7, .2, 10), '#FFE36B', 0, 0, .12, L); b(obw(.95, .2, 12, 4), '#8C5A33', 0, 0, .2, G0); for (const r of [0, 90]) b(box(1.8, .2, .2), '#8C5A33', 0, 0, .32, { rz: r, g: 0 }); }
    { const b = grupa(a, 5.6, 0, 2.2, { rz: -8 }); b(tocz([[0, 0], [1, 0], [.8, 2.6]], 9), '#FFF3DC', 0, 0, 0, G0); b(tocz([[.7, 2.3], [2.3, 2.5], [2.4, 3], [1.6, 4.1], [0, 4.6]], 12), '#FF8A3D', 0, 0, 0, G0); for (const [t, q] of [[-20, 1], [60, .8], [-100, .9]]) { const x = sin(t * RAD) * 1.6, z = cos(t * RAD) * 1.6; b(iko(q, q * .5, q, 0), W, x, 3.7, z, G0); } } kepka(a, -4.6, 0, 2, 2.6, 5); kepka(a, 3.4, 0, 4.2, 2, 4);
  }, -.6, 0),
  // żółte kalosze w kałuży, w jednym stokrotki
  kalosz_o: () => j(a => {
    a(tocz([[6.6, 0], [6.4, .24], [0, .3]], 20, { s: [1.12, .86], f: t => 1 + .08 * sin(t * 3 + 1) + .06 * cos(t * 5) }), '#7CE0FF', 0, 0, .8, G0);
    const but = (x, z, ry, rz, c) => { const b = grupa(a, x, .1, z, { ry, rz }); b(loft([[0, 2.2, 3.9, 0, 1], [.2, 2.45, 4.2, 0, 1], [1, 2.45, 4.2, 0, 1], [1.15, 1.9, 3.5, 0, 1]], 14, { e: 2.4 }), R, 0, 0, 0, G0); b(loft([[.9, 2.25, 3.95, 0, 1], [2.2, 2.3, 3.8, 0, .9], [3.5, 2.05, 3, 0, .25], [4.8, 1.95, 2.2, 0, -.5], [8, 2.1, 2.25, 0, -.6], [9.6, 2.3, 2.45, 0, -.6]], 14), c, 0, 0, 0, { ...G, g: .08 }); b(loft([[9.4, 2.35, 2.5, 0, -.6], [9.6, 2.6, 2.75, 0, -.6], [10.6, 2.6, 2.75, 0, -.6], [10.8, 2.2, 2.35, 0, -.6], [9.8, 2, 2.15, 0, -.6]], 14), R, 0, 0, 0, G0); b(loft([[9.9, 2.1, 2.2, 0, -.6], [9.95, 0, 0, 0, -.6]], 12), I, 0, 0, 0, F0); lapa(b, W, 0, 2.35, 4.45, .9, { rx: -34, gr: .24, n: 10 }); return b; };
    const b1 = but(-3.2, -.4, 14, 3, Y), b2 = but(3.3, .6, -16, -4, Y); b1(krzak(3.6, 2.6, 3.8, 9, 5, .1), '#4FB35A', 0, 10.8, -.6, F0); for (const [x, y, z, r, c] of [[-1.4, 12.6, .6, 1.7, W], [1.5, 13, -.2, 1.9, '#FF7AC8'], [.1, 12, 1.5, 1.6, W]]) { pret(b1, [x * .4, 10.6, -.6], [x, y, z], .16, .16, '#3FA35C', { g: 0, k: 0 }, 4); kwiat(b1, x, y, z, r, c, Y, { rx: -30, rz: x * 12 }); }
    for (const [x, z] of [[-6.6, 4], [6.4, 4.6], [.4, 5.4]]) a(kropla(.5, 6), '#5CE0E6', x, 1.2, z, { ...G0, rz: x * -4 }); void b2;
  }),
  // piłka plażowa i wiaderko z łopatką
  pilka_o: () => j(a => {
    const b = grupa(a, -2, 5.6, 0, { rx: 24, rz: 28, ry: -12 }), C = [R, W, Y, W, '#46B4FF', W], r = 5.6; dziel(b, tocz(Array.from({ length: 11 }, (_, i) => { const t = -PI / 2 + i / 10 * PI; return [i % 10 ? cos(t) * r : 0, sin(t) * r]; }), 18), C, (x, y, z) => Math.floor(((Math.atan2(z, x) + PI * 2) % (PI * 2)) / (PI / 3)) % 6, 0, 0, 0, G0); for (const s of [1, -1]) b(tocz([[1.5, 0], [1.3, .24], [0, .34]], 12), '#46C878', 0, s * (r - .14), 0, { ...G0, rx: s > 0 ? 0 : 180 });
    { const c = grupa(a, 6.4, 0, 3, { ry: 14 }); c(tocz([[0, 0], [1.9, 0], [2.1, .3], [2.6, 4.4], [2.9, 4.6], [2.9, 5.1], [2.5, 5.1], [2.3, 4.5]], 13), '#FF6FAE', 0, 0, 0, { ...G, g: .12 }); c(tocz([[2.4, 4.4], [1.4, 5.3], [0, 5.6]], 11), '#FFE1A0', 0, 0, 0, F0); lapa(c, W, 0, 2.5, 2.42, .85, { rx: 6, gr: .2, n: 9 }); c(rurka(luk(0, 4.6, 2.7, 200, 340, 7).map(([x, y]) => [x, 9.2 - y * 1, -.9 + (y - 2) * .1]), .22, 8, 4), Y, 0, -.2, -.6, G0); const l = grupa(c, .6, 6, -.4, { rz: -18, rx: 6 }); l(pret2(-1.2, 3), Y, 0, 0, 0, G0); l(plyta([[-.9, 0], [.9, 0], [1.1, 1.4], [.7, 2.6], [0, 3], [-.7, 2.6], [-1.1, 1.4]], .5, .14), '#46C8D8', 0, 2.8, 0, G0); }
    kepka(a, 4.6, 0, -2.6, 2.6, 5); kepka(a, -7.4, 0, 2.6, 2.2, 4);
  }),
  // otwarty karmnik: gruby ptaszek siedzi w ziarnach, drugi na dachu
  karmnik_o: () => j(a => {
    const D = '#DDA05E', D2 = '#B9773F', T = '#46C8D8'; a(tocz([[3.4, 0], [3.2, .7], [1.2, 1.3], [.9, 2]], 12), D2, 0, 0, 0, { ...G, g: .1 }); a(wal(.75, .8, 6.6, 8), D2, 0, 4, 0, G0); a(kloc(11.4, 1, 8.6, .35), D, 0, 7.4, 0, G0); for (const s of [1, -1]) { a(kloc(11.6, 1.5, .7, .25), D2, 0, 8.2, s * 4.1, G0); a(kloc(.7, 1.5, 8.8, .25), D2, s * 5.6, 8.2, 0, G0); for (const z of [1, -1]) a(wal(.42, .42, 5.4, 6), W, s * 4.7, 10.6, z * 3.2, G0); }
    a(tocz([[4.4, 7.9], [3.4, 8.5], [0, 8.8]], 12, { s: [1, .74] }), '#FFD23A', 0, 0, 0, G0); for (let i = 0; i < 7; i++) a(iko(.8, .5, .6, 0), i % 2 ? '#FF8A3D' : '#8C5A33', cos(i * 2.4) * (1.6 + i * .25), 8.8 - i * .06, 1.5 + sin(i * 2.4) * .9, G0);
    // dach z dwóch połaci i serduszko na szczycie
    for (const s of [1, -1]) { a(kloc(8.4, .9, 10.6, .35), T, s * 3.1, 14.6, 0, { ...G0, rz: -s * 36 }); a(plyta([[-4.4, 0], [4.4, 0], [0, 3.2]], .6, .15), W, 0, 13.1, s * 3.4, G0); } a(kloc(1.4, 1.1, 11, .4), '#2A8FA6', 0, 16.9, 0, G0); a(serce(1.1, .7, 12, [.7, 1, .7], [.7, 0, -.7]), '#FF4F93', 0, 14.3, 3.8, G0);
    // ptaszki
    const ptak = (x, y, z, s, ry, C, B, k) => { const b = grupa(a, x, y, z, { ry, s }); b(iko(4.2, 4, 4.6, 1), C, 0, 1.9, 0, { ...G, g: .06 }); b(kopulka(2.8, 2.4, .7, 9), B, 0, 1.3, 1.62, { ...G0, rx: 8 }); for (const q of [1, -1]) { oko(b, q * 1, 2.7, 1.78, .8, 1, { ry: q * 28 }); b(lisc(2.8, 2, .5), k, q * 1.95, 2.4, .5, { ...G0, rz: -q * 168, ry: q * 64 }); b(kopulka(.8, .5, .12, 6), '#FF8FA8', q * 1.45, 1.85, 1.6, { ry: q * 40, g: 0 }); } b(tocz([[.62, 0], [.5, .5], [0, 1.1]], 6), '#FF8A3D', 0, 2.1, 1.98, { ...G0, rx: 84 }); b(lisc(3, 1.5, .4, { w: 1 }), k, 0, 1.6, -1.6, { ...G0, rx: -64 }); for (const q of [-1, 0, 1]) b(tocz([[.2, 0], [0, 1.1]], 4), k, q * .3, 3.7, -.1, { ...G0, rz: -q * 26, rx: -14 }); };
    ptak(-1, 8.5, .3, 1, 8, '#FFC636', W, '#FF8A3D'); ptak(3.1, 14.7, 1.4, .74, -28, '#FF6FAE', '#FFF3DC', '#C23F9E');
  }),
  // taczka pełna warzyw
  taczka_o: () => j(a0 => {
    const a = grupa(a0, 0, 0, 0, { s: .9 }), C = '#F2384C', D = '#DDA05E'; a(loft([[3, 0, 0, .4], [3, 3.6, 2.7, .4], [3.4, 4, 3, .3], [6.8, 6.4, 4.3, -.2], [7.3, 6.7, 4.6, -.2], [7.5, 6.4, 4.3, -.2], [7, 5.9, 3.9, -.2], [5.6, 5.2, 3.5, 0]], 18, { e: 3.6 }), C, 0, 0, 0, { ...G, g: .12 }); a(loft([[6.3, 5.7, 3.8, -.1], [6.9, 0, 0, -.1]], 16, { e: 3 }), '#5B3A2A', 0, 0, 0, F0);
    a(tocz([[.6, -.9], [1.9, -.95], [2.5, -.7], [2.5, .7], [1.9, .95], [.6, .9]], 16), '#3B4256', -8, 2.5, 0, { ...G0, rx: 90 }); a(wal(1.7, 1.7, 1.5, 12), Y, -8, 2.5, 0, { ...M0, rx: 90 }); a(wal(.5, .5, 3.6, 7), W, -8, 2.5, 0, { ...G0, rx: 90 });
    for (const s of [1, -1]) { a(rurka([[-8, 2.5, s * 1.6], [-3, 3, s * 2.4], [3, 4.4, s * 3.4], [9.6, 7.4, s * 3.9]], .5, 8, 6), D, 0, 0, 0, G0); a(wal(.75, .75, 3, 8), '#46C878', 9.4, 7.3, s * 3.9, { ...G0, rz: -66 }); pret(a, [4, 4, s * 3], [4.8, .1, s * 3.2], .5, .5, D, G0, 6); }
    // dynia z miną, marchewki, kapusta
    { const b = grupa(a, -2.6, 8.4, .4, { rz: 8 }); b(tocz([[0, -2.3], [2, -2.4], [3.4, -1.2], [3.8, .2], [3.2, 1.7], [1.6, 2.5], [0, 2]], 20, { f: t => 1 - .07 * abs(cos(t * 5)) }), '#FF8A3D', 0, 0, 0, { ...G, g: .12 }); b(rurka([[0, 1.8, 0], [.1, 3, 0], [.8, 3.8, 0]], [.6, .42, .36], 3, 5), '#3C9A4C', 0, 0, 0, G0); b(lisc(3, 2.4, .4), '#4FB35A', .2, 2.3, .4, { rz: 64, rx: 14, g: 0 }); buzia(b, 0, -.1, 3.66, 1.02, { kat: 18, z: u => -.13 * u * u, rum: '#F2384C' }); }
    for (const [x, z, rz, rx, l] of [[2.6, 1.8, -26, 12, 5], [4.2, .2, -44, 0, 4.4], [2.8, -1.6, -20, -16, 4.8]]) { const b = grupa(a, x, 7.2, z, { rz, rx }); b(tocz([[.5, -1], [1.15, l - 1.6], [.9, l - .8], [0, l - .6]], 8), '#FF6B35', 0, 0, 0, G0); for (const q of [-28, 0, 28]) b(lisc(2.6, .9, .3, { w: 1 }), '#6FCB74', 0, l - .9, 0, { rz: q, rx: q ? 14 : -16, g: 0 }); }
    a(krzak(3.8, 3.2, 3.8, 10, 6, .14), '#8FC94A', 1, 7.7, 2.2, { g: .12 });
  }, 0, 0),
  // arbuz z wyciętym kawałkiem i nadgryziony plaster
  arbuz_o: () => j(a => {
    const b = grupa(a, -1.2, 5.3, -.6, { rx: -24, ry: 8, rz: 3 }), n = 22, S = Array.from({ length: 11 }, (_, i) => { const t = -PI / 2 + i / 10 * PI; return [i % 10 ? cos(t) * 5.4 : 0, sin(t) * 6.7]; }); dziel(b, tocz(S, n, { f: (t, y) => 1 + 0 * y }), ['#4FB35A', '#2F8743', null], (x, y, z) => { const i = Math.floor(((Math.atan2(z, x) + PI * 2) % (PI * 2)) / (PI * 2 / n)); return i >= 3 && i < 8 ? 2 : i % 3 ? 0 : 1; }, 0, 0, 0, { ...G0, rz: 90 });
    // miąższ: dwie ściany wycięcia (kąt w płaszczyźnie YZ), skórka, pestki
    for (const [i, s] of [[3, 1], [8, -1]]) { const h = grupa(b, 0, 0, 0, { rx: i / n * 360, ry: s > 0 ? 0 : 180 }), P = (rx, ry) => Array.from({ length: 11 }, (_, q) => { const e = q / 10 * PI; return [cos(e) * rx, sin(e) * ry]; }); h(zarys(P(6.68, 5.4)), '#FFF3DC', 0, 0, 0, F0); h(zarys(P(6, 4.8)), '#FF5A6E', 0, 0, .06, F0); for (const [x, y] of [[-3.8, 2.2], [-1.4, 3.2], [1.4, 3.2], [3.8, 2.2], [-2.4, 1.2], [2.4, 1.2], [0, 1.6]]) h(kopulka(.55, .85, .2, 6), I, x, y, .05, { ...G0, rz: x * -10 }); }
    a(rurka([[-7.6, 5.6, -1.4], [-9, 6.3, -1.4], [-9.6, 7.6, -1]], [.45, .35, .3], 4, 5), '#3C9A4C', 0, 0, 0, G0);
    { const c = grupa(a, 5.8, .1, 4.4, { ry: -20, rx: -16 }), P = (r, y) => [[-r, y], ...luk(0, y, r, 180, 360, 9).slice(1, -1), [r, y]]; c(listwa(luk(0, 4.6, 4.35, 180, 360, 9), .9, 1.7, .3), '#2F8743', 0, 0, 0, G0); c(listwa(luk(0, 4.7, 3.7, 180, 360, 9), .7, 1.9, .2), '#FFF3DC', 0, 0, 0, G0); c(plyta([[-3.5, 4.75], ...luk(0, 4.75, 3.5, 180, 360, 9).slice(1, -1), [3.5, 4.75], [2.2, 4.75], ...luk(1.3, 4.75, .85, 340, 200, 3), ...luk(-.4, 4.75, .85, 340, 200, 3), [-1.4, 4.75]], 2.1, .15, { gl: .2 }), '#FF5A6E', 0, 0, 0, F0); for (const [x, y] of [[-2, 3.6], [0, 2.4], [2, 3.2]]) c(kopulka(.5, .8, .14, 6), I, x, y, 1.02, { ...G0, rz: x * 12 }); }
  }),
  // krzak przycięty w kocią głowę, oczy i nosek z kwiatów
  krzak_o: () => j(a => {
    a(tocz([[0, 0], [3, 0], [3.3, .4], [3.9, 3.6]], 14), '#8A4FD0', 0, 0, 0, { ...G, g: .14 }); a(tocz([[3.9, 3.4], [4.5, 3.6], [4.6, 4.8], [4.2, 5.1], [3.6, 4.9]], 14), '#C06BFF', 0, 0, 0, G0); a(tocz([[3.8, 4.5], [0, 4.8]], 12), '#5B3A2A', 0, 0, 0, F0); a(wal(.8, .95, 2.4, 7), '#8C5A33', 0, 5.4, 0, G0);
    a(krzak(12.6, 10, 10.4, 17, 10, .035), '#4FB35A', 0, 10.8, 0, { g: .24 }); for (const s of [1, -1]) { const b = grupa(a, s * 3.7, 13.6, -.2, { rz: -s * 20 }); b(tocz([[2.5, -.6], [2.5, 1], [1.7, 3], [.7, 4.3], [0, 4.7]], 11, { s: [1, .62] }), '#4FB35A', 0, 0, 0, { g: .06 }); b(tocz([[1.35, .5], [1.1, 1.6], [.4, 2.8], [0, 3]], 8, { s: [1, .4] }), '#6FCB74', 0, .2, 1.05, F0); }
    // buzia z kwiatów
    for (const s of [1, -1]) { kwiat(a, s * 2.5, 11.4, 4.75, 1.75, W, I, { ry: s * 25, rx: -5, kol: 'YXZ' }); for (const e of [0, 1]) a(rurka([[s * 3.4, 9.6 - e * .8, 4.5], [s * 5.2, 9.8 - e * 1.2, 4.2], [s * 7, 10.2 - e * 1.7, 3.2]], .17, 3, 4), '#2F8743', 0, 0, 0, F0); a(rurka(luk(s * .8, 8.3, .8, s > 0 ? 180 : 0, s > 0 ? 350 : -170, 5).map(p => [...p, 5.05]), .2, 5, 4), '#2F8743', 0, 0, 0, F0); } kwiat(a, 0, 9.3, 5.25, .95, '#FF6FAE', Y, { m: 1, rx: 10 });
    for (const [t, y, r, c] of [[72, 12.6, 1.2, '#FF7AC8'], [-70, 9.4, 1.2, Y], [118, 9.6, 1.3, W], [-124, 12.4, 1.3, '#FF7AC8'], [180, 10.4, 1.4, Y]]) { const h = Math.sqrt(1 - ((y - 10.8) / 5) ** 2); kwiat(a, sin(t * RAD) * 6.2 * h, y, cos(t * RAD) * 5.1 * h, r, c, c === Y ? '#FF8A3D' : Y, { ry: t, m: 1 }); }
  }),
  // żółw ogrodowy z kwiatkiem na głowie
  zolw_o: () => j(a => {
    const Z = '#8FC94A', S1 = '#2F8743', S2 = '#7BD07C'; a(tocz([[0, .9], [4.8, 1], [5.9, 1.7]], 18, { s: [1, 1.12] }), '#FFE1A0', 0, 0, -.6, G0); a(tocz([[5.8, 1.5], [6.5, 1.9], [6.5, 2.8], [5.8, 3.2]], 18, { s: [1, 1.12] }), '#F2B91E', 0, 0, -.6, G0); a(tocz([[5.9, 2.9], [5.7, 4.6], [4.6, 6.3], [2.6, 7.4], [0, 7.8]], 18, { s: [1, 1.12] }), S1, 0, 0, -.6, G0);
    const pl = (t, r, y, e, q) => grupa(a, sin(t) * r, y, cos(t) * r * 1.12 - .6, { ry: t / RAD, rx: -e, kol: 'YXZ' })(kopulka(q, q, .5, 6), S2, 0, 0, 0, G0); pl(0, 0, 7.55, 90, 3.3); obrot(6, t => pl(t, 3.7, 6.3, 48, 2.9), .52); obrot(9, t => pl(t, 5.62, 4.2, 14, 2), .1);
    a(rurka([[0, 2.6, 4.6], [0, 3.2, 6.6], [0, 4.6, 8]], [1.8, 1.7, 1.9], 5, 8), Z, 0, 0, 0, G0); a(iko(5.8, 5.2, 5.4, 1), Z, 0, 5.6, 8.8, { ...G, g: .06 }); buzia(a, 0, 5.5, 11.42, 1.3, { kat: 28, z: (u, v) => -.19 * u * u - .1 * v * v, nos: '#7BD07C' });
    for (const s of [1, -1]) for (const z of [4, -5]) a(iko(3.6, 2.8, 4.2, 1), Z, s * 5, 1.4, z, { ...G, g: .1, ry: s * (z > 0 ? 30 : 140) }); a(tocz([[.9, 0], [.6, 1.4], [0, 2.4]], 7), Z, 0, 1.7, -7, { ...G0, rx: -104 }); pret(a, [1.1, 8, 8.4], [1.4, 9.2, 8.6], .16, .16, '#3C9A4C', { ...G0, k: 0 }, 4); kwiat(a, 1.5, 9.4, 8.9, 1.5, '#FF6FAE', Y, { rx: -24, rz: 10 });
  }, 0, -2),
  // krasnal-kot z rybą
  krasnal_o: () => j(a => {
    const F = '#FFB24A'; for (const s of [1, -1]) a(iko(2.8, 1.9, 4, 1), '#5B3320', s * 1.7, .9, 1.4, G0); a(tocz([[3, .8], [3.9, 1.4], [3.7, 3.4], [2.8, 6.2], [2.2, 7.4]], 15), '#8A4FD0', 0, 0, 0, { ...G, g: .14 }); a(tocz([[3.72, 2.9], [3.8, 3.1], [3.56, 4.1], [3.44, 4.2]], 15), '#5B3320', 0, 0, 0, G0); a(kloc(1.5, 1.5, .5, .2), Y, 0, 3.5, 3.6, M0);
    a(kul(6.8, 6, 5.8, 13, 9), F, 0, 8.8, .1, F0); a(serce(3, 2.2, 14), W, 0, 5.9, 2.5, { ...G0, rx: 8 }); for (const s of [1, -1]) a(iko(2.6, 1.7, 1.8, 1), W, s * 1.1, 7.5, 2.9, G0); a(iko(1.3, 1.1, 1.1, 1), '#F2728C', 0, 8.3, 3.7, G0); for (const s of [1, -1]) { oko(a, s * 1.35, 9.2, 2.72, .85, 1.1, { ry: s * 22 }); a(kopulka(1, .6, .16, 7), '#FF8FA8', s * 2.3, 8.3, 2.3, { ry: s * 42, g: 0 }); }
    // czapka z uszami
    a(tocz([[3.4, 9.9], [3.8, 10.3], [3.6, 11.2], [3, 11.5]], 15), '#FFC636', 0, 0, -.1, G0); a(loft([[11, 3.3, 3.1, 0, -.1], [13, 2.5, 2.4, -.1, -.2], [15, 1.5, 1.5, -.5, -.3], [16.8, .75, .75, -1.3, -.4], [17.6, 0, 0, -1.8, -.4]], 13), '#46C8D8', 0, 0, 0, { ...G, g: .06 }); a(iko(1.7, 1.7, 1.7, 1), W, -1.9, 17.5, -.4, G0); for (const s of [1, -1]) { a(plyta([[-1.3, 0], [1.3, 0], [0, 2.7]], 1, .3), F, s * 3, 10.5, .2, { g: 0, rz: -s * 38 }); a(zarys([[-.7, 0], [.7, 0], [0, 1.5]]), '#F0908A', s * 3.15, 10.9, .74, { g: 0, rz: -s * 38 }); }
    // łapki i ryba
    for (const s of [1, -1]) { a(rurka([[s * 2.4, 6.4, .2], [s * 3.9, 5, 1.2], [s * 2.9, 4.4, 3.2]], [1.1, 1, .9], 5, 7), '#8A4FD0', 0, 0, 0, G0); a(iko(1.7, 1.6, 1.7, 1), F, s * 2.6, 4.5, 3.7, F0); }
    { const b = grupa(a, 0, 4.7, 4.5, { rz: 9 }); b(loft([[-3.2, .5, .4], [-2.2, 1.1, .8], [.4, 1.5, 1], [2.4, 1, .8], [3.3, 0, 0]], 10), '#FF8A3D', 0, 0, 0, { ...G0, rz: 90 }); for (const s of [1, -1]) b(lisc(2.2, 1.5, .4), '#FF6B35', 3, 0, 0, { ...G0, rz: -90 + s * 36 }); b(kopulka(.8, .8, .16, 7), W, -2.1, .4, .82, G0); b(kopulka(.42, .42, .1, 6), I, -2.15, .4, .95, G0); }
  }),

  /* ---------------------------------------------------------------- drobne graty do potrącania (8–10 wysokości, do 600 trójkątów) */
  mala_doniczka_o: () => j(a => {
    donica(a, 0, 0, 0, 3.9, 6.2, '#FF8A5C', { n: 12, c2: '#FF6B35' }); pret(a, [0, 5.4, 0], [.2, 8.2, 0], .46, .36, '#3C9A4C', { ...G0, k: 0 }, 5); for (const s of [1, -1]) a(lisc(4.6, 3.6, .7, { c: .5 }), s > 0 ? '#8FC94A' : '#4FB35A', .2, 7.7, 0, { rz: -s * 52, rx: 8, g: 0 }); buzka(a, 0, 2.5, 3.2, 1.05, { rx: 9, kat: 18, z: u => -.15 * u * u, rum: '#F2384C' });
  }),
  zoladz_o: () => j(a => {
    a(tocz([[0, 0], [1, .5], [2.7, 1.8], [3.5, 3.8], [3.5, 5.6]], 12), '#E8A33C', 0, 0, 0, { ...F0, g: .12 }); a(tocz([[3.4, 5], [4.3, 5.2], [4.4, 6.2], [3.6, 7.8], [1.6, 8.9], [0, 9.2]], 12, { f: (t, y) => 1 + .05 * cos(t * 6 + (y > 6 ? PI : 0)) }), '#8C5A33', 0, 0, 0, { ...G, g: .1 }); a(rurka([[0, 8.8, 0], [.3, 10, 0], [1.1, 10.9, 0]], [.6, .5, .62], 3, 6), '#5B3320', 0, 0, 0, G0); buzka(a, 0, 3.2, 3.42, 1.1, { kat: 20, z: u => -.15 * u * u, rum: '#F2384C' });
  }),
  // trójkątny plaster arbuza z ugryzionym rogiem
  plasterek_o: () => j(a => {
    const P = (r, y) => [[-r, y], ...luk(0, y, r, 180, 360, 8).slice(1, -1), [r, y]]; const b = grupa(a, 0, 0, 0, { rz: -8 }); b(listwa(luk(0, 6.3, 5.3, 180, 360, 9), 1.1, 2.4, .35), '#2F8743', 0, 0, 0, G0); b(listwa(luk(0, 6.4, 4.45, 180, 360, 9), .9, 2.7, .25), '#FFF3DC', 0, 0, 0, F0); b(plyta([[-4.2, 6.5], ...luk(0, 6.5, 4.2, 180, 360, 8).slice(1, -1), [4.2, 6.5], [3.4, 6.5], ...luk(2.5, 6.5, .9, 350, 190, 3), ...luk(.8, 6.5, .9, 350, 190, 3), [-.3, 6.5]], 3, .3, { gl: .2 }), '#FF5A6E', 0, 0, 0, F0);
    for (const s of [1, -1]) for (const [x, y] of [[-2.2, 5], [0, 3.4], [2.2, 4.4]]) b(kopulka(.66, 1.05, .2, 5), I, x, y, s * 1.46, { ...G0, ry: s > 0 ? 0 : 180, rz: s * x * 10 });
  }),
  // torebka nasion słonecznika
  nasiona_o: () => j(a => {
    const b = grupa(a, 0, 0, 0, { rx: -6 }); b(loft([[0, 3.2, .5], [.4, 3.5, 1.1], [2.6, 3.7, 1.7], [5.4, 3.6, 1.5], [7.8, 3.5, .7], [8.4, 3.5, .34]], 12, { e: 3.4 }), '#46C8D8', 0, 0, 0, { ...F0, g: .08 }); b(loft([[8.3, 3.6, .4], [9.8, 3.6, .4], [9.8, 0, 0]], 12, { e: 4 }), W, 0, 0, 0, F0); b(kopulka(5, 5, .4, 14), W, 0, 4.4, 1.5, F0); kwiat(b, 0, 4.6, 1.95, 1.9, '#FFC636', '#8C5A33', { m: 1, n: 7 }); for (const s of [1, -1]) b(lisc(1.8, 1, .24, { t: 0 }), '#4FB35A', s * .3, 2.9, 1.95, { rz: -s * 64, g: 0 }); b(kloc(5.2, .9, .3, .1), R, 0, 7.4, 1, { ...F0, rx: -20 });
    for (const [x, z, t] of [[-4.4, 1.6, 30], [4.2, 2.2, -50], [3.4, 3.4, 20]]) a(iko(1.1, .7, 1.8, 0), x < 0 ? '#FFF3DC' : I, x, .4, z, { ...G0, ry: t });
  }),
  szyszka_o: () => j(a => {
    // pięć spódniczek z zaokrąglonych łusek, jedna na drugiej
    [[2.2, 3.9, 3, .5], [2.5, 4.3, 5, 2], [2, 3.8, 6.8, 3.9], [1.2, 3.1, 8.2, 5.7], [0, 2.5, 9.9, 7.3]].forEach(([r0, r1, y0, y1], q) => { const m = q > 3 ? 5 : 7, n = m * 4, K = (r, y, z) => Array.from({ length: n }, (_, i) => { const t = (i + (q % 2) * 2) / n * PI * 2, u = z ? [[.78, .9], [.97, .12], [1.08, -.16], [.97, .12]][i % 4] : [1, 0]; return [cos(t) * r * u[0], y + u[1], sin(t) * r * u[0]]; }); a(skora([K(r1 * .5, y1 + .7), K(r1, y1, 1), r0 ? K(r0, y0) : [[0, y0, 0]]]), q % 2 ? '#C77B3B' : '#8C5A33', 0, 0, 0, { ...F0, g: .05 }); });
  }),
  // łopatka wbita w kopczyk ziemi
  lopatka_o: () => j(a => {
    a(tocz([[4, 0], [3.8, .5], [2.2, 1.4], [0, 1.7]], 12, { f: t => 1 + .07 * sin(t * 4) }), '#5B3A2A', 0, 0, 0, F0); for (const [x, z, s] of [[-3, 2.2, 1.2], [2.6, 2.6, 1], [3.4, -1.4, 1.2]]) a(iko(s * 1.4, s, s * 1.2, 0), '#7A4A2A', x, .4, z, F0); const b = grupa(a, -.4, .8, 0, { rz: -11, rx: -6, s: 1.06 });
    b(pole((u, v) => { const y = v * 5, w = [.7, 1.5, 2, 2.1, 1][Math.round(v * 4)], x = (u - .5) * 2 * w; return [x, y, x * x * .2 - .4]; }, 4, 4, { gr: .4 }), '#D7E3EE', 0, 0, 0, M0); b(rurka([[0, 4.6, -.3], [0, 5.6, -.7], [0, 6.8, 0]], .4, 3, 6), '#9FB0C2', 0, 0, 0, M0); b(tocz([[.6, 0], [.85, .3], [.8, 2.4], [1.02, 3.6], [.7, 4.3], [0, 4.5]], 9), R, 0, 6.4, 0, G0); b(tocz([[.94, 1], [.96, 1.7]], 9), W, 0, 6.4, 0, G0);
  }),
  marchewka_o: () => j(a => {
    a(tocz([[0, 0], [.8, .3], [2, 2.6], [2.9, 5.6], [2.6, 7], [1.2, 7.7], [0, 7.8]], 12, { f: (t, y) => y > 1 && y < 7 ? 1 + .03 * sin(y * 5 + t) : 1 }), '#FF8A3D', 0, 0, 0, { ...G, g: .16 }); for (const [y, t, r] of [[2.2, 40, 1.8], [3.9, -52, 2.4], [6.3, 58, 2.76]]) a(rurka([-26, -9, 9, 26].map(e => [sin((t + e) * RAD) * r, y, cos((t + e) * RAD) * r]), [.06, .2, .06], 4, 3), '#FF6B35', 0, 0, 0, G0); for (const [z, x, l, c] of [[0, -14, 4.4, '#4FB35A'], [38, 10, 3.8, '#6FCB74'], [-40, 8, 3.8, '#6FCB74'], [16, 40, 3.4, '#8FC94A']]) a(lisc(l, 1.5, .4, { w: 1 }), c, 0, 7.3, 0, { rz: z, rx: x, g: 0 }); buzka(a, 0, 4.9, 2.76, .98, { rx: -10, kat: 20, z: u => -.17 * u * u, rum: '#F2384C' });
  }),
  biedronka_o: () => j(a => {
    a(tocz([[3.9, .5], [4.3, 1], [4.1, 3], [3, 4.9], [1.4, 6], [0, 6.3]], 14, { s: [1, 1.12] }), R, 0, 0, -.6, G0); a(tocz([[0, .3], [3.9, .5]], 14, { s: [1, 1.12] }), I, 0, 0, -.6, F0); for (const [t, e, r] of [[34, 40, 1.9], [-34, 40, 1.9], [92, 24, 1.8], [-92, 24, 1.8], [146, 42, 1.8], [-146, 42, 1.8]]) { const q = t * RAD, h = e * RAD; grupa(a, sin(q) * cos(h) * 4.2, .8 + sin(h) * 5.4, cos(q) * cos(h) * 4.6 - .6, { ry: t, rx: -e, kol: 'YXZ' })(kopulka(r, r, .34, 7), I, 0, 0, 0, G0); }
    a(rurka([[0, 6.36, .4], [0, 5.7, -2.6], [0, 3.6, -5]], .2, 4, 3), I, 0, 0, 0, F0); a(iko(5, 4.6, 4, 1), I, 0, 2.9, 3.9, G0); for (const s of [1, -1]) { const g = grupa(a, s * 1.1, 3.5, 5.28, { ry: s * 26, rx: -10 }); g(kopulka(1.8, 2.1, .4, 10), '#FFFFFF', 0, 0, 0, G0); g(kopulka(1, 1.3, .2, 7), I, -s * .16, 0, .3, G0); a(rurka([[s * 1, 4.8, 3.8], [s * 1.7, 6.6, 4.4], [s * 2.8, 7.4, 5]], [.2, .2, .2], 3, 3), I, 0, 0, 0, F0); a(iko(1.1, 1.1, 1.1, 0), Y, s * 2.8, 7.6, 5, G0); }
  }, 0, -.4),

  /* ================================================================ GABINET WETERYNARZA: szafki, meble */
  // moduł na jeden tor: biała szafka zabiegowa, drzwiczki z szybkami i sercami, w środku różowe światło, rybie prześwietlenie i miarka wzrostu; otwór jak w łazience
  sciana_w: () => j(a => {
    const lk = x => 45.9 + Math.sqrt(28.1 ** 2 - x * x), T = '#46C8D8', K = '#FF6FAE', S = '#C9F0FF';
    a(box(46, 76, 1), '#FF9AD6', 0, 38, -43.2, L); for (const s of [1, -1]) { a(box(1, 76, 42), '#FF7AC8', s * 22.9, 38, -23, L); a(box(9.2, 81, 41), W, s * 27.3, 40.5, -23, { ...G, g: .1 }); } a(box(46, 1, 42), '#FF7AC8', 0, 75.7, -23, L);
    a(kloc(44.8, 4.6, 40.4, .6), W, 0, 2.3, -23.2, G0); for (let i = 0; i < 5; i++) for (let k = 0; k < 4; k++) if ((i + k) % 2) a(zarys(ramka(0, 0, 8.2, 9.2, 1.2, 1)), '#8FE3C8', -17.6 + i * 8.8, 4.66, -38 + k * 10, { ...G0, rx: -90 });
    // półka: tabletki, rolka bandaża, słój z wacikami
    a(kloc(44.4, 2, 9, .5), W, 0, 55, -37.6, G0); { const b = grupa(a, -14, 56, -37.6); b(tocz([[0, 0], [3.7, 0], [4, .4], [4, 7.4], [3.4, 8]], 11), '#FF8A3D', 0, 0, 0, G0); b(tocz([[4.4, 7.6], [4.4, 10.6], [3.8, 11.2], [0, 11.2]], 11), W, 0, 0, 0, G0); b(tocz([[4.1, 2], [4.1, 5.8]], 11), W, 0, 0, 0, G0); b(serce(1.5, .8, 10, [.7, 1, .7], [.7, 0, -.7]), R, 0, 3.9, 4.1, G0); }
    { const b = grupa(a, 0, 59.4, -37, { rx: 90 }); b(tocz([[0, -2.6], [4.2, -2.6], [4.4, -2.3], [4.4, 2.3], [4.2, 2.6], [0, 2.6]], 13), W, 0, 0, 0, F0); b(obw(2.4, .3, 12, 3), '#FF9CC6', 0, 2.6, 0, { g: 0, rx: 90 }); b(tocz([[4.5, -.7], [4.5, .7]], 13), '#FF9CC6', 0, 0, 0, F0); }
    { const b = grupa(a, 14, 56, -37.6); b(tocz([[0, 0], [4.4, 0], [4.8, .6], [4.8, 7], [4, 8]], 11), '#BFE8FF', 0, 0, 0, L); b(tocz([[4.5, 7.8], [4.5, 9.4], [3.8, 10], [0, 10.2]], 11), T, 0, 0, 0, G0); b(iko(2, 2, 2, 0), Y, 0, 10.8, 0, M0); for (const [x, y] of [[-2, 2.4], [1.4, 2], [-.4, 4.6], [2.4, 4.8]]) b(kopulka(2.6, 2.6, .6, 7), W, x, y, Math.sqrt(4.8 ** 2 - x * x) - .1, { g: 0, ry: Math.asin(x / 4.8) / RAD }); }
    // prześwietlenie rybki i miarka wzrostu z uszami
    a(plyta(ramka(0, 0, 20, 25, 2, 2), 1.6, .4, { t: 0 }), W, -9.4, 32, -41.6, G0); a(plyta(ramka(0, 0, 16.6, 21.6, 1.4, 2), .6, .15, { t: 0 }), '#2F6FE0', -9.4, 32, -40.6, G0);
    { const b = grupa(a, -9.4, 32, -40.1, { rz: 90 }), Z = '#C9F0FF'; b(plyta([[-9, 0], [-6.6, -2.6], [-3.6, -2.4], [-3, 0], [-3.6, 2.4], [-6.6, 2.6]], .8, .2, { t: 0, gl: .2 }), Z, 0, 0, 0, L); b(kopulka(1.3, 1.3, .3, 6), '#2F6FE0', -6.2, .6, .4, G0); b(box(10.4, .8, .6), Z, 2, 0, .1, L); for (const [x, h] of [[-1, 5.4], [1.2, 5], [3.4, 4]]) b(box(.8, h, .6), Z, x, 0, .1, { ...L, rz: -14 }); b(zarys([[6, 0], [9.4, -3.2], [8.4, 0], [9.4, 3.2]]), Z, 0, 0, .3, L); }
    a(plyta([[-4, 0], [4, 0], [4, 39], [3.6, 43], [1.4, 40], [-1.4, 40], [-3.6, 43], [-4, 39]], 1.2, .3, { t: 0 }), Y, 13, 9, -41.4, G0); for (let i = 0; i < 8; i++) a(box(i % 2 ? 2.4 : 4, .8, .3), '#8C5A33', 13 + 4 - (i % 2 ? 1.2 : 2), 13 + i * 4.2, -40.7, F0); for (const s of [1, -1]) a(kopulka(1.1, 1.5, .3, 6), I, 13 + s * 1.7, 46, -40.8, G0);
    a(tocz([[0, 0], [6, 1], [7.4, 3.2]], 16), '#FFF6D8', 0, 71.8, -20, L); a(tocz([[7.2, 3], [8.6, 3.4], [8.6, 4.4], [7, 4.8]], 16), W, 0, 71.8, -20, G0);
    // front: słupki, łuk, listwa wokół otworu, cokół
    for (const s of [1, -1]) { a(kloc(9.7, 82, 3.8, .8), W, s * 27.1, 41, -.6, { ...G, g: .08 }); a(kloc(9.9, 7.4, 5.4, 1), T, s * 27, 3.7, 0, G0); a(kloc(3, 46, 1.2, .5), '#8FE3C8', s * 28.6, 36, 1.4, G0); }
    a(plyta([[-22.4, lk(22.4)], ...luk(0, 45.9, 28.1, 142.9, 37.1, 8).slice(1, -1), [22.4, lk(22.4)], [22.4, 82], [-22.4, 82]], 3.8, .3, { t: 0, gl: .5 }), W, 0, 0, -.6, G0);
    a(listwa([[-23.6, 0], [-23.6, 63.6], ...luk(0, 45.9, 29.6, 142.6, 37.4, 8).slice(1, -1), [23.6, 63.6], [23.6, 0]], 3.4, 5, .9, { t: 0 }), T, 0, 0, .3, G0);
    // drzwiczki: biała rama, szybka z błyskiem, serce z łapką, różowa klamka
    for (const s of [1, -1]) { const b = grupa(a, s * 22.7, 0, 2.6, { ry: -s * 72 }), g = x => lk(22.3 - x) - 1.2, lu = P => s > 0 ? P : P.map(([x, y]) => [-x, y]).reverse(), P = d => lu([[.3 + d, 2 + d * 1.6], [21.4 - d, 2 + d * 1.6], ...[21.9, 18, 13.4, 8.8, 4.2, .3].map((x, i, A) => [i === 0 ? x - d : i === A.length - 1 ? x + d : x, g(clamp(x, .3 + d, 21.9 - d)) - d])]);
      b(plyta(P(0), 2.4, .7, { gl: .6 }), W, 0, 0, 0, { ...G, g: .06 }); b(plyta(P(3.6), .7, .2, { t: 0, gl: .6 }), S, 0, 0, 1.3, L); b(poly4(s * 11 - 5, 38, 3, 21, 5), '#FFFFFF', 0, 0, 1.75, L); b(poly4(s * 11 + .4, 38, 1.4, 21, 5), '#FFFFFF', 0, 0, 1.75, L); b(serce(5.4, 2.6, 16), K, s * 11, 25, 2.2, G0); lapa(b, W, s * 11, 24.4, 3.4, 1.7, { gr: .5, n: 9 }); b(rurka([[s * 19.8, 28, 1.2], [s * 19.8, 28.6, 3.2], [s * 19.8, 38.4, 3.2], [s * 19.8, 39, 1.2]], .8, 6, 5), Y, 0, 0, 0, M0); b(plyta(P(3.6), .7, .2, { t: 0, gl: .6 }), S, 0, 0, -1.3, { ...L, ry: 180, s: [-1, 1, 1] }); }
    // nagłówek z linią tętna i sercem, blat
    a(kloc(64.2, 11.4, 6.6, 2), T, 0, 78, 1.6, G0); a(kloc(64.2, 4.8, 47, 1), W, 0, 84.6, -20.8, { ...G, g: .04 }); for (const s of [1, -1]) a(listwa([[31.4, 0], [24.6, 0], [22.2, 3], [18.6, -3.4], [16, 1.6], [14.4, 0], [9, 0]].map(([x, y]) => [s * x, y]), 1.3, 1, .3, { t: 0 }), W, 0, 78, 5, G0); a(serce(10, 4.6, 20), R, 0, 80.4, 6.2, G0); lapa(a, W, 0, 79.6, 8.3, 3.2, { gr: .8, n: 11 });
  }),
  // wiszące szafki: oświetlone wnętrze z buteleczkami za szybą
  gorna_w: () => j(a => {
    const T = '#46C8D8', b0 = [['#FF8A3D', W, 0], ['#FF6FAE', Y, 1], ['#8A4FD0', W, 2], ['#46C878', W, 0], ['#46B4FF', Y, 1], ['#FFC636', R, 2]];
    a(kloc(62.4, 42, 19, 1.4), W, 0, 21, -16.8, { ...G, g: .08 }); a(kloc(64, 4, 28, 1.2), T, 0, 43.6, -12.4, G0); a(kloc(63, 2.4, 26.6, .8), T, 0, .4, -13, G0); a(box(50, .8, 6), '#FFF3B0', 0, -1, -8, L);
    for (const s of [1, -1]) { const x = s * 15.6; a(zarys(ramka(x, 22, 28, 37, 4, 2)), '#FFF6D8', 0, 0, -7.2, L); a(listwa(ramka(x, 22, 27, 36, 5, 3), 4, 9.6, 1.1, { z: 1, t: 0 }), W, 0, 0, -3, G0); a(box(24, 1.4, 6), '#FFFFFF', x, 20, -4.6, L); a(poly4(x + 4.6, 30.4, 2, 6.4, 1.7), '#FFFFFF', 0, 0, .6, L); a(poly4(x + 8, 30.4, 1, 6.4, 1.7), '#FFFFFF', 0, 0, .6, L); a(serce(2.6, 1.8, 12, [.7, 1, .7], [.7, 0, -.7]), '#FF4F93', s * 3.8, 21, 2.6, G0);
      b0.slice(s > 0 ? 0 : 3, s > 0 ? 3 : 6).forEach(([c, c2, t], i) => { for (const [y, k] of [[4.6, 1], [20.8, .82]]) { const q = k < 1 ? (i + 1) % 3 : i, b = grupa(a, x - 7.6 + q * 7.6, y, -3.4, { s: k }), f = { s: [1, .62] }; if (t === 0) { b(tocz([[0, 0], [2.9, 0], [3.1, .5], [3.1, 6.6], [2.6, 7.2]], 9, f), c, 0, 0, 0, G0); b(tocz([[3.4, 6.8], [3.4, 9.6], [2.8, 10], [0, 10]], 9, f), c2, 0, 0, 0, G0); b(box(4.6, 3.2, .6), W, 0, 3.4, 1.75, F0); } else if (t === 1) { b(tocz([[0, 0], [2.8, 0], [3.2, .8], [3, 5], [1.2, 8], [1.2, 10]], 9, f), c, 0, 0, 0, G0); b(tocz([[1.7, 9.6], [1.7, 11.8], [0, 12]], 8, f), c2, 0, 0, 0, G0); b(kopulka(3.2, 3.2, .5, 7), W, 0, 3.4, 1.8, F0); } else { b(tocz([[0, 0], [3, 0], [3.4, .6], [3.4, 5], [2.8, 5.8]], 9, f), c, 0, 0, 0, G0); b(tocz([[3.3, 5.4], [3.3, 7], [0, 7.4]], 9, f), c2, 0, 0, 0, G0); } } }); }
    // na górze: apteczka z sercem, rolki ręczników i roślinka
    a(kloc(20, 12, 13, 1.8), '#FF7A8C', -15, 51.6, -12, { ...F0 }); a(kloc(20.6, 2, 13.6, .7), W, -15, 53.4, -12, G0); a(serce(3.2, 1.4, 14), W, -15, 49, -5.2, G0); a(rurka([[-19, 57.4, -12], [-18.6, 60, -12], [-11.4, 60, -12], [-11, 57.4, -12]], .8, 6, 5), W, 0, 0, 0, G0);
    for (const [x, y] of [[4, 45.4], [11.6, 45.4], [7.8, 51.6]]) { a(tocz([[0, -5.6], [3.2, -5.6], [3.6, -5], [3.6, 5], [3.2, 5.6], [0, 5.6]], 11), y > 50 ? '#8FE3C8' : W, x, y + 3.5, -12, { ...G0, rx: 90 }); a(tocz([[1.3, 5.62], [0, 5.64]], 7), '#8C5A33', x, y + 3.5, -12, { ...F0, rx: 90 }); }
    donica(a, 24, 45.4, -12, 4.6, 6.4, Y, { n: 10 }); for (const [t, e, l] of [[0, 20, 9], [72, 34, 8], [144, 30, 8.4], [216, 30, 8.4], [288, 34, 8]]) grupa(a, 24, 51, -12, { ry: t, rx: e, kol: 'YXZ' })(lisc(l, 3.6, .7, { c: -.6 }), t % 144 ? '#6FCB74' : '#4FB35A', 0, 0, 0, F0);
  }),
  // okrągły dywan z łapką i wianuszkiem serc
  dywan_w: () => j(a => {
    const f = t => ({ rx: -90, g: 0 }); a(obwodka(22, 15.4, 17, 1.3, .44), '#8FE3C8', 0, 0, 0, G0); a(tocz([[17, 0], [16.6, .5], [15, .51]], 36), W, 0, 0, 0, F0); a(tocz([[15.6, .47], [15.5, .52], [0, .53]], 36), W, 0, 0, 0, F0);
    a(tocz([[14.9, .5], [14.8, .57], [0, .58]], 36), '#FFE1E8', 0, 0, 0, F0); obrot(12, (t, i) => grupa(a, sin(t) * 11.8, .6, cos(t) * 11.8, { ry: t / RAD + 180, rx: -90, kol: 'YXZ' })(zarys(serceP(2, 14)), i % 2 ? '#FF6FAE' : '#46C8D8', 0, 0, 0, G0)); a(tocz([[8.6, .5], [8.5, .64], [0, .66]], 30), '#FF9CC6', 0, 0, 0, F0); lapa(a, W, 0, .66, -.3, 4, { rx: -90, rz: 180, gr: .1, mat: 'fur', n: 14 });
  }),

  /* ---------------------------------------------------------------- granice torów (długość 39) */
  // termometr
  termometr_w: () => j(a => {
    a(tocz([[0, -14.4], [1, -14.2], [1.3, -13.6], [1.3, 17.4], [.9, 18.6], [0, 19]], 9, { s: [1.05, .85] }), W, 0, 1.15, 0, { ...G0, rx: 90 }); a(iko(3.9, 3, 4.6, 1), R, 0, 1.4, -16.8, G0); a(tocz([[1.38, 13.4], [1.5, 13.8], [1.5, 15.2], [1.38, 15.6]], 9, { s: [1.05, .85] }), '#46C8D8', 0, 1.15, 0, { ...G0, rx: 90 });
    a(box(.95, .5, 21), '#FFD3BA', 0, 2.1, 1.2, G0); a(box(.7, .62, 17), R, 0, 2.1, -6, G0); for (let i = 0; i < 9; i++) for (const s of [1, -1]) a(box(.3, i % 2 ? .4 : .8, .34), I, s * 1.17, 1.4, -9.6 + i * 2.5, F0);
  }),
  // rozwinięty bandaż: wstążka w fale i rolka na końcu
  bandaz_w: () => j(a => {
    const x = z => sin(z * .42) * .85 * clamp((15 - z) / 6), w = (y0, y1, gr) => pole((u, v) => { const z = -19.2 + u * 35; return [x(z), mix(y0, y1, v), z]; }, 26, 1, { gr }); a(w(0, 2.5, .4), W, 0, 0, 0, F0); a(w(.95, 1.55, .56), '#FF9CC6', 0, 0, 0, F0);
    a(tocz([[0, 0], [2, 0], [2.15, .2], [2.15, 2.5], [1.9, 2.7], [0, 2.74]], 12), W, 0, 0, 16.6, F0); a(tocz([[2.22, .95], [2.22, 1.55]], 12), '#FF9CC6', 0, 0, 16.6, F0); a(obw(1.25, .14, 10, 3), '#FF9CC6', 0, 2.72, 16.6, { g: 0, rx: 90 }); a(obw(.5, .14, 7, 3), '#FF9CC6', 0, 2.72, 16.6, { g: 0, rx: 90 });
  }),
  // szczotka do futra z długą rączką
  szczoteczka_w: () => j(a => {
    a(rurka([[0, 1, 19], [0, 1.1, 14], [0, 1, 6], [0, .9, 0], [0, .9, -3]], [1.05, 1.25, .85, .8, .9], 12, 8, { pl: [.82, 1.2] }), '#46C8D8', 0, 0, 0, G0); a(tocz([[.9, 0], [1.24, .4], [1.24, 1.2], [.9, 1.6]], 8, { s: [1.2, .86] }), W, 0, 1.05, 9, { ...G0, rx: 90 }); lapa(a, W, 0, 2.02, 14.6, .8, { rx: -90, rz: 180, gr: .2, n: 8 });
    a(owal([[0, 0], [1.5, .1], [1.75, .5], [1.6, 1], [0, 1.1]], 16, 6.6), W, 0, 0, -10.8, { ...G0, ry: 90 }); for (let i = 0; i < 8; i++) for (const s of [1, 0, -1]) if (abs(i - 3.5) < 3 || !s) a(tocz([[.62, 0], [.5, 1.5], [0, 1.9]], 6, { s: [.8, 1.2] }), i % 2 ? '#FF6FAE' : '#FF9CC6', s * 1.02, 1, -17.4 + i * 1.88, i % 2 ? G0 : F0);
  }),
  // patyczki z wacikami
  patyczki_w: () => j(a => {
    const p = (x, y, l, z, c, ry) => { const b = grupa(a, x, y, z, { ry }); pret(b, [0, 0, -l / 2 + 2], [0, 0, l / 2 - 2], .46, .46, c, { ...G0, k: 0 }, 6); for (const s of [1, -1]) b(tocz([[.5, 0], [1.05, .5], [1.2, 1.7], [1.05, 3], [.5, 3.9], [0, 4.1]], 8), W, 0, 0, s * (l / 2 - 4), { g: 0, rx: s * 90 }); };
    p(-.8, 1.1, 38.8, 0, '#FF6FAE', 0); p(1.3, 1.1, 33, -1.2, '#46C8D8', 1.2); p(.3, 2.5, 29, 3, Y, -1.6);
  }),

  /* ---------------------------------------------------------------- meble w tle */
  // podświetlone prześwietlenie kota: w głowie rybka, w brzuchu wszystko, co połknął
  plakat_w: () => j(a => {
    const N = '#33307A', S = '#69D2F2', B = '#FFFDF6'; a(plyta(ramka(0, 51.5, 174, 145, 16, 4), 6, 1.8, { t: 0 }), W, 0, 0, 1, G0); a(plyta(ramka(0, 51.5, 159, 130, 9, 4), 1, .3, { t: 0 }), '#4A46A8', 0, 0, 4.2, G0); a(zarys(elipsa(0, 50, 74, 60, 30)), '#3E7CC2', 0, 0, 4.8, G0); a(zarys(elipsa(0, 48, 58, 50, 28)), '#2F8FD0', 0, 0, 4.9, G0);
    for (const s of [1, -1]) { a(kloc(15, 9, 6, 2), '#46C8D8', s * 52, 122, 5, G0); a(kopulka(4, 4, 1.4, 8), W, s * 52, 122, 8, G0); a(kopulka(3.4, 3.4, 1, 7), ['#FF4F93', '#FFC636'][s > 0 ? 0 : 1], s * 82, -14, 4, G0); }
    // sylwetka: ogon, tułów, łapy, głowa z uszami
    a(wyg(rurka([[28, -1, 0], [47, -4, 0], [60, 7, 0], [58, 24, 0], [66, 36, 0]], [7, 7.2, 6.4, 6, 5], 12, 6), (x, y, z) => [x, y, z * .2]), S, 0, 0, 5.4, G0); for (const s of [1, -1]) a(plyta([[-12, -4], [12, -4], [4.4, 22], [0, 25], [-4.4, 22]], 2, .6, { t: 0, gl: .5 }), S, s * 22, 88, 5.6, { ...G0, rz: -s * 24 });
    a(zarys(wZarysie(elipsa(0, 17, 41, 40, 26), [[-60, -12], [60, -12], [60, 90], [-60, 90]])), S, 0, 0, 6.2, G0); a(zarys(elipsa(0, 77, 35, 27.5, 26)), S, 0, 0, 6.9, G0); for (const s of [1, -1]) { a(zarys(elipsa(s * 25, -6, 11, 6.6, 14)), '#8FE3FF', 0, 0, 7, G0); for (const e of [-3, 3]) a(box(1.2, 5, .3), '#2F8FD0', s * 25 + e, -8.4, 7.1, G0); }
    // rybka w głowie, buzia
    { const [k, o] = rybaP(9, 0, 96); a(zarys(elipsa(0, 95.4, 15, 8.6, 18)), '#8FE3FF', 0, 0, 7.1, G0); a(zarys(k), '#FF8A3D', 0, 0, 7.4, G0); a(zarys(o), '#FF8A3D', 0, 0, 7.4, G0); a(kopulka(2, 2, .4, 6), I, -6, 97, 7.4, G0); } buzia(a, 0, 73, 7, 9, { rum: '#FF6FAE', nos: '#FF4F93' }); for (const s of [1, -1]) for (const e of [1, -1]) a(box(13, 1.2, .5), N, s * 31, 71 + e * 2.6, 7.2, { ...G0, rz: s * e * 8 });
    // kręgosłup, żebra i serce
    a(box(4, 22, .6), B, 0, 38, 6.8, L); for (const [y, w] of [[45, 21], [38, 24], [31, 22]]) for (const s of [1, -1]) a(rurka([[s * 1, y, 7], [s * w * .62, y + 1.4, 7], [s * w, y - 5.4, 7]], [1.7, 1.6, 1.2], 6, 4), B, 0, 0, 0, L); a(serce(7.4, 3, 16), '#FF3B30', 12, 37, 8.6, L);
    // żołądek: ość, kaczuszka, kłębek
    a(zarys(elipsa(0, 9, 28, 17.6, 26)), '#EAF7FF', 0, 0, 7.2, G0); a(zarys(elipsa(0, 9, 25.6, 15.2, 26)), '#46B4FF', 0, 0, 7.3, G0);
    { const b = grupa(a, -9, 14.4, 7.6, { rz: -16 }); b(box(15, 1.5, .5), B, 1, 0, 0, L); b(zarys([[-12.6, 0], [-10, -3.6], [-5.8, -3], [-5.8, 3], [-10, 3.6]]), B, 0, 0, .3, L); for (const [x, h] of [[-2, 7], [1.6, 6], [5, 4.6]]) b(box(1.3, h, .5), B, x, 0, 0, { ...L, rz: -10 }); b(zarys([[8, 0], [12.6, -4], [11, 0], [12.6, 4]]), B, 0, 0, .2, L); b(kopulka(1.5, 1.5, .3, 6), N, -9.6, .7, .4, G0); }
    { const b = grupa(a, 11, 4.4, 7.4, { s: 1.1 }); b(kopulka(14, 9, 2.4, 11), '#FFD23A', 0, 0, 0, G0); b(kopulka(8, 7.6, 2.6, 10), '#FFD23A', -4, 6.4, .3, G0); b(kopulka(4.4, 2.4, 1.6, 7), '#FF7A2A', -8.4, 5.6, .9, G0); b(kopulka(1.5, 1.8, .4, 6), I, -5.2, 7.4, 2.6, G0); b(kopulka(5, 3.2, 1, 7), '#F2B91E', 2, .4, 2, { ...G0, rz: 12 }); } a(iko(9.6, 9.6, 4, 1), '#FF6FAE', -10, 3, 7.8, G0); for (const r of [0, 60, -60]) a(obw(3.6, .34, 10, 3, 180), '#FF9CC6', -10, 2.4, 9.2, { g: 0, rz: r, rx: 20 });
    // błysk na szybie
    a(poly4(-76, 58, 8, 40, 12), '#7CC4E4', 0, 0, 4.95, G0); a(poly4(-64, 58, 3, 40, 12), '#7CC4E4', 0, 0, 4.95, G0); a(kloc(60, 11, 5, 2.4), '#46C8D8', 0, -20, 5, G0); lapa(a, W, 0, -20.6, 7.4, 3.4, { gr: .8, n: 9 }); for (const s of [1, -1]) a(serce(3, 1.4, 12, [.7, 1, .7], [.7, 0, -.7]), '#FF7A8C', s * 16, -20, 7.6, F0);
  }),
  // akwarium na szafce: na pokrywie leży kot i patrzy, na szybie odciski łapek
  akwarium_w: () => j(a0 => {
    const a = grupa(a0, 0, 0, -27), T = '#46C8D8'; a(kloc(92, 34, 58, 3), W, 0, 21, 0, { ...G, g: .1 }); a(kloc(96, 7, 62, 2), '#8FE3C8', 0, 3.5, 0, G0); for (const s of [1, -1]) { a(plyta(ramka(s * 21.6, 22, 39, 27, 4, 2), 1.6, .5, { t: 0 }), '#FFF6EA', 0, 0, 29.2, G0); a(serce(4, 2, 14), '#FF6FAE', s * 6.6, 22, 30.8, G0); }
    a(kloc(98, 6, 66, 2), T, 0, 41, 0, G0); a(kloc(98, 5, 66, 2), T, 0, 101.4, 0, G0); for (const x of [1, -1]) for (const z of [1, -1]) a(kloc(5, 58, 5, 1.6), T, x * 45.6, 71, z * 29.6, G0); a(kloc(90, 6, 56, 2.4), W, 0, 106.4, 0, G0);
    a(zarys([[-45, 44], [45, 44], [45, 99], [-45, 99]]), '#4FB4FF', 0, 0, -30, L); for (const s of [1, -1]) { a(zarys([[-30, 44], [30, 44], [30, 99], [-30, 99]]), '#7CE0FF', s * 45.6, 0, 0, { ...L, ry: -s * 90 }); a(zarys([[-30, 44], [30, 44], [30, 99], [-30, 99]]), '#8FDCFF', s * 45.7, 0, 0, { ...L, ry: s * 90 }); a(poly4(-18, 58, 6, 30, 10), '#FFFDF6', s * 45.9, 0, 0, { ...L, ry: s * 90 }); a(poly4(-8, 58, 2.6, 30, 10), '#FFFDF6', s * 45.9, 0, 0, { ...L, ry: s * 90 }); }
    a(zarys([[-45, -30], [45, -30], [45, 30], [-45, 30]]), '#C9F0FF', 0, 98.4, 0, { ...L, rx: 90 });
    a(pole((u, v) => [-45 + u * 90, 48.4 + 2.2 * sin(u * 7 + v * 3) + 1.4 * cos(v * 5) + (1 - v) * 3, -30 + v * 61], 9, 3, { odw: 1 }), '#FFE1A0', 0, 0, 0, { g: 0 });
    // zamek, skrzynia ze skarbem, wodorosty, muszla
    { const b = grupa(a, 25, 46, -12, { ry: -14 }); for (const [x, h] of [[-9, 27], [9, 22]]) { b(tocz([[6, 0], [5.4, h], [6.6, h + .6], [6.6, h + 3.4], [0, h + 3.4]], 9), '#FF9CC6', x, 0, 0, { g: .1 }); b(tocz([[7.4, 0], [0, 11]], 9), '#8A4FD0', x, h + 3.2, 0, G0); b(kopulka(3, 4.4, .8, 7), '#4A3856', x, h - 7, 5.3, G0); } b(kloc(14, 17, 8, 1), '#FF8FB4', 0, 8.5, 0, F0); b(plyta([[-4.4, 0], [4.4, 0], ...luk(0, 7, 4.4, 0, 180, 5)], .8, .2, { t: 0 }), '#4A3856', 0, 0, 4.4, G0); }
    { const b = grupa(a, -30, 48.6, 8, { ry: 24 }); b(kloc(18, 8, 11, 1.4), '#8C5A33', 0, 4, 0, G0); b(kloc(18.6, 5, 11.6, 2), '#B9773F', 0, 13, -4.6, { ...G0, rx: -48 }); b(iko(15, 6, 8.4, 0), Y, 0, 8.4, .6, M0); b(kloc(3, 4, 1.4, .5), Y, 0, 6.6, 5.8, M0); }
    for (const [x, z, h, c] of [[-41, -18, 38, '#46C878'], [-35, -22, 28, '#8FC94A'], [-14, -24, 34, '#46C878'], [-8, -20, 22, '#8FC94A'], [41, 6, 26, '#46C878']]) a(wyg(lisc(h, 6, 1.4, { w: 1, t: 0 }), (u, y, w) => [u + sin(y * .22 + x) * 2.6, y, w], 1), c, x, 47, z, G0); a(tocz([[3.4, 0], [3, 1.4], [0, 2.2]], 10, { f: t => 1 + .3 * cos(t * 5) }), '#FF8A3D', 6, 48.8, 18, { ...G0, rx: 14 });
    // rybki
    const ryba = (x, y, z, s, ry, C, C2, pas) => { const b = grupa(a, x, y, z, { s, ry }); b(iko(16, 11, 7, 1), C, 0, 0, 0, G0); if (pas) for (const q of [-1.5, 3]) b(tocz([[3.7, -1.1], [3.7, 1.1]].map(([r, h]) => [r * (q < 0 ? 1 : .86), h]), 9, { s: [1.5, 1] }), W, q, 0, 0, { ...G0, rz: 90 }); for (const e of [38, -38]) b(lisc(9, 5.6, 1.2), C2, 6, 0, 0, { ...G0, rz: -90 + e }); b(lisc(7, 7, 1), C2, -1, 4, 0, { ...G0, rz: -34 }); b(lisc(5.4, 4, 1), C2, 0, -1.4, 3, { ...G0, rz: -120, ry: 0, rx: 20 }); oko(b, -4.8, 1.4, 2.5, 3, 3.6, { ry: -28 }); b(kopulka(1.8, 1.8, .5, 7), '#FF6FAE', -7.8, -1, .8, { ...G0, ry: -70 }); };
    ryba(-20, 84, 10, 1.15, 14, '#FF8A3D', '#FFB81F', 1); ryba(16, 78, 14, 1, -8, '#C06BFF', '#FF6FAE', 0); ryba(-3, 63, 6, .82, 6, '#FFD23A', '#46C8D8', 0); for (const [x, y, z, r] of [[-33, 78, 12, 1.5], [-34, 86, 12, 1.1], [3, 86, 16, 1.5], [1, 92, 16, 1], [25, 88, 0, 1.4], [27, 95, 0, 1]]) a(iko(r * 2, r * 2, r * 2, 0), '#FFFFFF', x, y, z, L);
    // odciski łapek i błysk na szybie
    for (const [x, y, r] of [[34, 62, 14], [22, 55, -18]]) lapa(a, '#FF9CC6', x, y, 31, 2.6, { gr: .3, n: 9, rz: r, mat: 'fur' }); a(poly4(30, 80, 4, 14, 4), '#FFFFFF', 0, 0, 31, L); a(poly4(37, 80, 1.8, 14, 4), '#FFFFFF', 0, 0, 31, L);
    // kot na pokrywie
    { const F = '#9C93A6', b = grupa(a, -14, 109, 4, { ry: 6 }); b(loft([[0, 22, 17], [3, 25, 20], [12, 23.6, 18], [18, 15, 11], [20, 0, 0]], 16, { e: 2.4 }), F, 10, 0, -6, F0); b(rurka([[32, 5, -4], [41, 3.6, 6], [43, 2.6, 22], [40, -2, 33], [38, -13, 35], [43, -21, 35]], [3.4, 3.2, 3, 2.9, 2.8, 2.6], 11, 7), F, 0, 0, 0, F0); b(iko(29, 24, 23, 1), F, -14, 11, 14, F0); for (const s of [1, -1]) { b(plyta([[-5, 0], [5, 0], [0, 9.6]], 3.6, .9), F, -14 + s * 9, 19.4, 13, { g: 0, rz: -s * 18 }); b(zarys([[-2.6, 0], [2.6, 0], [0, 5.4]]), '#F0908A', -14 + s * 9.3, 20.4, 14.9, { g: 0, rz: -s * 18 }); b(iko(8, 6, 12, 1), W, -14 + s * 11, 1, 24, F0); } b(kopulka(13, 8.6, 2.4, 11), W, -14, 6.6, 24, F0); buzia(b, -14, 10.4, 26, 4, { kat: 22, z: u => -.042 * u * u }); }
  }),
  // regał z karmą
  regal_w: () => j(a => {
    const K = '#8FE3C8', z0 = -45; a(box(86, 150, 2), '#FFF3DC', 0, 78, -68, { g: .08 }); for (const s of [1, -1]) a(kloc(6, 158, 50, 2), W, s * 45.8, 79, z0, { ...G, g: .08 }); for (const y of [4, 45, 82, 117, 153]) a(kloc(88, y === 4 ? 8 : 4, 48, 1.4), y === 4 || y === 153 ? K : W, 0, y, z0, G0);
    // szyld z rybą
    a(plyta([[-38, 155], [38, 155], [38, 166], ...luk(0, 122, 58, 49, 131, 8).slice(1, -1), [-38, 166]], 5, 1.4, { t: 0, gl: .5 }), '#FF7A8C', 0, 0, -27, F0); { const [k, o] = rybaP(17, 0, 167); a(plyta(k, 2.4, .8, { t: 0 }), W, 0, 0, -23.6, G0); a(plyta(o, 2.4, .6, { t: 0, gl: .2 }), W, 0, 0, -23.8, G0); a(kopulka(3, 3, .6, 7), I, -11, 169.4, -22.4, G0); }
    // worki karmy z kotami
    for (const [x, C, C2, F, ry] of [[-29, '#FF8A3D', '#FF6B35', '#FFFDF6', 6], [0, '#8A4FD0', '#6B57B4', '#FFC636', -4], [29, '#46B4FF', '#2F6FE0', '#FF9CC6', 5]]) { const b = grupa(a, x, 8, z0 + 9, { ry }); b(loft([[0, 11, 6], [1.4, 12.6, 8], [12, 13.2, 9.4], [22, 12.6, 7], [27.6, 12, 2]], 14, { e: 3 }), C, 0, 0, 0, { ...G, g: .1 }); b(loft([[27, 12.2, 2.2], [32, 12.6, 1.8], [32, 0, 0]], 14, { e: 4 }), W, 0, 0, 0, G0); b(kopulka(18, 17, 2, 12), W, 0, 13, 8.4, G0); b(kopulka(12, 10, 1.6, 10), F === W ? '#FFB24A' : F, 0, 12, 9.8, F0); for (const s of [1, -1]) b(zarys([[-2, -1], [2.2, -1], [0, 4]]), F === W ? '#FFB24A' : F, s * 3.7, 15.6, 10.4, { g: 0, rz: -s * 18 }); mini(b, 0, 11.6, 11.2, 2.3, { z: (u, v) => -.05 * (u * u + v * v) }); }
    // puszki z rybą i sercem w piramidzie
    const pusz = (x, y, z, c, t) => { const b = grupa(a, x, y, z); b(tocz([[7.3, 0], [7.3, 1.3]], 11), '#D7E3EE', 0, 0, 0, M0); b(tocz([[7, 1.2], [7, 9.8]], 11), c, 0, 0, 0, G0); b(tocz([[7.3, 9.7], [7.3, 10.9], [6.4, 11], [6, 10.4], [0, 10.4]], 11), '#D7E3EE', 0, 0, 0, M0); b(kopulka(8, 7, 1, 8), W, 0, 5.5, 6.5, G0); t ? b(zarys(serceP(2.3, 14, 0, 5.7)), R, 0, 0, 7.6, G0) : rybaP(3.2, 0, 5.5).forEach(p => b(zarys(p), '#2F8FD0', 0, 0, 7.6, G0)); };
    pusz(-32, 47, z0 + 10, '#FF4F93', 0); pusz(-16.6, 47, z0 + 10, '#46C878', 1); pusz(-24.3, 58, z0 + 10, '#FFC636', 0); pusz(2, 47, z0 + 6, '#46B4FF', 1); pusz(2, 58, z0 + 6, '#FF8A3D', 0);
    { const b = grupa(a, 27, 47, z0 + 8); b(tocz([[0, 0], [9, 0], [12, 1], [11, 9], [9.8, 10], [9, 8]], 16), '#FF4F93', 0, 0, 0, { ...G, g: .1 }); b(tocz([[9.4, 8], [6, 12], [0, 14]], 14, { f: t => 1 + .06 * sin(t * 5) }), '#8C5A33', 0, 0, 0, F0); lapa(b, W, 0, 4.6, 11.4, 2.3, { gr: .7, n: 9 }); for (const [x, z, t] of [[-4, 4, 20], [3, 5, -30], [0, 0, 60]]) b(iko(5, 2.4, 3.4, 0), '#C98A4B', x, 12.4 - abs(x) * .3, z, { ...G0, ry: t }); }
    // słoje z przysmakami
    for (const [x, C, c1, c2] of [[-30, '#C9F0FF', '#FF8A3D', '#C98A4B'], [-10, '#C9F0FF', '#FF6FAE', R]]) { const b = grupa(a, x, 84, z0 + 9); b(tocz([[0, 0], [7.4, 0], [8.4, 1], [8.4, 15], [6.6, 18]], 14), C, 0, 0, 0, L); b(tocz([[7.4, 17], [7.6, 20], [6.6, 21], [0, 21.6]], 14), x < -20 ? '#46C8D8' : Y, 0, 0, 0, G0); b(iko(4, 4, 4, 0), W, 0, 23, 0, G0); for (let i = 0; i < 7; i++) { const t = -62 + (i % 4) * 41 + (i > 3 ? 20 : 0), y = i > 3 ? 9.6 : 4.4; grupa(b, sin(t * RAD) * 8.3, y, cos(t * RAD) * 8.3, { ry: t })(i % 2 ? kopulka(5, 4.4, 1, 5) : zarys(serceP(2.7, 14)), i % 2 ? c1 : c2, 0, 0, i % 2 ? 0 : .3, G0); } }
    // pudełko z myszką
    { const b = grupa(a, 22, 84, z0 + 7, { ry: -10 }); b(kloc(30, 22, 20, 1.6), '#FFD23A', 0, 11, 0, G0); b(plyta(ramka(0, 11, 23, 15, 3, 2), .8, .2, { t: 0 }), '#FFF6EA', 0, 0, 10.2, G0); b(kopulka(13, 8, 3, 11), '#A9A6B3', 1, 10, 10.6, F0); b(kopulka(5.4, 5.4, 1, 8), '#FF9CC6', -2.6, 14, 11.6, F0); b(kopulka(1.8, 1.8, .6, 6), I, -4.4, 10.6, 13, G0); b(kopulka(1.8, 1.6, .8, 6), '#FF6FAE', -7, 9, 11.4, G0); b(rurka([[7, 9.4, 11], [10, 7.6, 11], [8.6, 5.4, 11]], .5, 5, 4), '#FF6FAE', 0, 0, 0, G0); }
    // koce i legowisko
    for (const [y, c] of [[121.6, '#FF9CC6'], [127, W], [132.4, '#7BE3EE']]) a(kloc(28, 5, 26, 2.2), c, -26, y, z0 + 6, F0); a(tocz([[0, 0], [17, 0], [19, 3], [18.4, 8], [15.6, 10.6], [12.6, 9], [12, 5], [0, 5]], 18, { s: [1.1, .9] }), '#FF6FAE', 20, 119, z0 + 4, { ...G, g: .1 }); a(tocz([[12.6, 5.2], [11, 8], [0, 9]], 14, { s: [1.1, .9] }), '#FFF6EA', 20, 119, z0 + 4, F0); lapa(a, W, 20, 123, z0 + 21.4, 2.6, { gr: .9, n: 9, rx: -14 });
  }),
  // stół zabiegowy: pacjent pod kocem, kroplówka z mlekiem, tętno w kształcie ryby
  stol_w: () => j(a0 => {
    const a = grupa(a0, 0, 0, -3), T = '#46C8D8', F = '#FFB24A'; for (const s of [1, -1]) { a(kloc(40, 44, 46, 3), W, s * 68, 25, 0, { ...G, g: .12 }); a(kloc(44, 6, 50, 2), '#8FE3C8', s * 68, 3, 0, G0); } for (let i = 0; i < 3; i++) { a(plyta(ramka(68, 14.6 + i * 12.6, 33, 10.6, 2.4, 2), 1.4, .4, { t: 0 }), i % 2 ? '#FFF6EA' : '#FFE1E8', 0, 0, 23.2, F0); a(kopulka(5, 3.4, 1.8, 8), i % 2 ? '#FF6FAE' : T, 68, 14.6 + i * 12.6, 23.8, G0); } a(serce(9, 4, 16), '#FF7A8C', -68, 26, 23.6, F0); lapa(a, W, -68, 25, 25.4, 3, { gr: .7, n: 9 });
    a(kloc(98, 6, 12, 2), '#D7E3EE', 0, 20, 0, M0); a(kloc(220, 7, 70, 2.6), '#D7E3EE', 0, 50, 0, { ...M0 }); a(kloc(214, 9, 66, 4), T, 0, 57, 0, G0);
    // prześcieradło zwisa z przodu
    a(pole((u, v) => { const x = -84 + u * 146; return v < .67 ? [x, 61.9, -33.4 + v / .67 * 67.2] : [x, 61.9 - (v - .67) / .33 * (15 + 2.6 * abs(sin(u * PI * 7))), 34 + sin(u * PI * 14) * .5]; }, 21, 3, { odw: 1 }), W, 0, 0, 0, F0);
    // poduszka, głowa z opatrunkiem i woreczkiem lodu
    a(loft([[61.6, 25, 25], [64, 28, 28], [69, 28, 28], [73, 22, 23], [74, 0, 0]], 16, { e: 2.8 }), '#FFE1E8', -62, 0, 0, F0);
    { const h = grupa(a, -57, 84, 5, { rx: -24, rz: 9 }); h(kul(46, 39, 40, 15, 10), F, 0, 0, 0, F0); for (const s of [1, -1]) { h(plyta([[-7.6, 0], [7.6, 0], [0, 15]], 5, 1.4), F, s * 14.4, 13, -1, { g: 0, rz: -s * 22 }); h(zarys([[-4, 0], [4, 0], [0, 8.4]]), '#F0908A', s * 14.9, 14.6, 1.7, { g: 0, rz: -s * 22 }); } h(kopulka(21, 13, 4.4, 14), W, 0, -6.6, 16.6, F0);
      h(kopulka(5.2, 6.6, 1.6, 10), I, 8.4, 1.6, 17.4, { ...G0, ry: 24 }); h(kopulka(2, 2.4, .5, 6), '#FFFFFF', 7.4, 3, 18.9, { ...L, ry: 24 }); for (const e of [1, -1]) h(kloc(6, 1.5, 1.2, .4), I, -8.4, 1.6 + e * 1.3, 17.7, { ...G0, rz: -e * 24, ry: -24 }); h(kopulka(3.6, 2.4, 1.2, 7), '#FF4F93', 0, -3, 20, G0); for (const s of [1, -1]) h(kopulka(6, 3.6, .9, 8), '#FF8FA8', s * 13.6, -5, 15.4, { ry: s * 40, g: 0 }); h(rurka([[-5, -8, 20.6], [-2.4, -9.6, 21], [0, -8.4, 21.2], [2.4, -9.6, 21], [5, -8, 20.6]], .55, 7, 4), I, 0, 0, 0, F0);
      pret(h, [1, -10, 19], [13, -15, 38], 1.4, 1.2, W, G0, 7); h(iko(4.4, 4.4, 4.4, 1), R, 13.4, -15.2, 38.6, G0); pret(h, [4, -10.4, 24], [12, -13.7, 36.6], .55, .55, R, { ...G0, k: 0 }, 4);
      h(tocz([[22.9, -3], [22.6, 3.4], [21.4, 3.6]], 16, { s: [1.03, .91] }), W, 0, 10.2, 0, { g: 0, rx: 14, rz: 8 }); h(serce(3.2, 1.4, 12, [.7, 1, .7], [.7, 0, -.7]), '#FF4F93', 9, 9, 17.6, { ...G0, ry: 26 }); h(tocz([[10, 0], [13.4, 3], [9, 8.4], [4, 10]], 12, { f: t => 1 + .05 * sin(t * 5) }), '#46B4FF', -3, 17.6, 2, { ...G0, rz: 8 }); h(tocz([[5, 9.6], [5, 12.8], [0, 13.6]], 9), W, -3, 17.6, 2, { ...G0, rz: 8 }); }
    // brzuch pod kocem w serca, stopy z poduszeczkami
    a(loft([[61.8, 48, 27], [64, 50, 29], [76, 47, 27], [90, 36, 21], [97, 20, 12], [99, 0, 0]], 18, { e: 2.3 }), '#FF9CC6', 15, 0, 1, F0); for (const [x, y, z, q, rx, ry] of [[-13, 77, 28.6, 5.6, -14, -12], [6, 71, 30.2, 5.2, -8, 0], [25, 79, 28, 5.6, -16, 4], [44, 71, 27.6, 5.2, -8, 18], [-4, 89.6, 21.6, 4.6, -38, -8]]) a(zarys(serceP(q, 16)), W, x, y, z, { ...F0, rx, ry }); a(loft([[96, 17, 11], [98.4, 13, 9], [99.8, 0, 0]], 12), W, 15, 0, 1, F0); a(plyta(ramka(0, 0, 21, 7, 3.4, 2), 1.4, .4), '#FFD3BA', 14, 99.6, 1.6, { ...G0, rx: -86, rz: 24 }); a(kloc(6, 5, 1.2, .3), '#FFF6EA', 14, 100.2, 1.6, { ...F0, rx: -86, rz: 24 });
    for (const s of [1, -1]) { const b = grupa(a, 72, 71, s * 12 + 2, { ry: 40, rx: -14, rz: -s * 5, kol: 'YXZ' }); b(iko(17, 20, 11, 1), F, 0, 0, 0, F0); lapa(b, '#FF9CC6', 0, -.4, 4.4, 4.3, { gr: 1.5, n: 9, mat: 'fur' }); }
    a(rurka([[58, 66, -18], [80, 64.6, -14], [93, 64.6, 4], [92, 64.6, 24], [89, 60, 36.4], [90, 46, 38.6], [96, 38, 38.6]], [5, 4.4, 4, 3.6, 3.4, 3.2, 2.8], 13, 7), F, 0, 0, 0, F0);
    // kroplówka z mlekiem
    pret(a, [-103, 1, -26], [-103, 132, -26], 1.6, 1.6, '#D7E3EE', M0, 8); a(tocz([[0, 0], [15, 0], [15.6, 1.4], [13, 4], [3, 6]], 14), T, -103, 0, -26, G0); a(rurka([[-103, 131, -26], [-98, 135, -24], [-90, 133, -22], [-88, 128, -21]], 1.3, 7, 6), '#D7E3EE', 0, 0, 0, M0);
    { const b = grupa(a, -88, 104, -21); b(tocz([[2.6, -1], [3, 3], [9, 7], [9.8, 9], [9.8, 21], [8.4, 23.4], [0, 24]], 12), W, 0, 0, 0, G0); b(tocz([[9.95, 11], [9.95, 19]], 12), '#46B4FF', 0, 0, 0, G0); rybaP(5.4, 0, 15).forEach(p => b(zarys(p), W, 0, 0, 10.3, G0)); b(tocz([[0, -3.4], [3, -3.4], [3.4, -.4], [2.6, 0]], 9), '#FF4F93', 0, 0, 0, G0); }
    a(rurka([[-88, 101, -21], [-90, 90, -16], [-92, 80, 4], [-84, 72, 22], [-68, 72, 28], [-62.6, 76.4, 26.4]], 1, 12, 4), '#FFFDF6', 0, 0, 0, G0);
    // monitor
    { const b = grupa(a, 95, 61.4, -12, { ry: -24 }); b(tocz([[0, 0], [10, 0], [10, 1.6], [3, 3], [2.6, 7]], 12), W, 0, 0, 0, G0); b(kloc(36, 28, 9, 3), W, 0, 20, 0, G0); b(plyta(ramka(0, 20.6, 30, 21.6, 2.6, 2), .8, .2, { t: 0 }), '#1E2A3A', 0, 0, 4.4, G0); b(listwa([[-14, 0], [-9.6, 0], [-7.8, 5], [-5, -6], [-3, 0], [-1, 0]], 1.2, .5, .1, { t: 0 }), '#46E07A', 0, 20.6, 5, L); b(listwa([[-1, 0], [3, 3.4], [7, 3], [12.6, -3.4], [12.6, 3.4], [7, -3], [3, -3.4]], 1.2, .5, .1, { t: 0, z: 1 }), '#46E07A', 0, 20.6, 5, L); b(kopulka(1.8, 1.8, .4, 6), '#46E07A', 3.6, 21.4, 4.9, L); for (const s of [1, -1]) b(plyta([[-4, 0], [4, 0], [0, 7]], 4, 1), W, s * 12, 33, 0, { ...G0, rz: -s * 14 }); }
  }),
  // waga: gruby kot, wskazówka na końcu skali
  waga_w: () => j(a => {
    const F = '#D79A5C', F2 = '#8C5A33', T = '#46C8D8'; a(kloc(60, 8, 54, 3), T, 0, 5, 0, G0); a(kloc(50, 4, 42, 1.8), W, 0, 10, 3, G0); for (const x of [1, -1]) for (const z of [1, -1]) a(wal(4, 4, 3, 9), I, x * 24, 1.4, z * 21, G0); a(kloc(13, 66, 9, 3), W, 0, 40, -21, { ...G, g: .08 });
    // tarcza
    { const b = grupa(a, 0, 88, -18); b(tocz([[0, -5], [20, -5], [21, -4], [21, 3], [19.6, 4.4], [17.6, 3.4]], 24), '#FF6FAE', 0, 0, 0, { ...G0, rx: 90 }); b(tocz([[17.8, 3.2], [0, 3.3]], 24), W, 0, 0, 0, { ...G0, rx: 90 }); for (let i = 0; i < 9; i++) { const t = (-120 + i * 30) * RAD; b(box(1.6, 3.6, .5), i > 6 ? R : I, sin(t) * 14.4, cos(t) * 14.4, 3.6, { g: 0, rz: -t / RAD }); } b(plyta([[-1.6, -4], [1.6, -4], [.6, 13], [-.6, 13]], 1, .3, { t: 0 }), R, 0, 0, 4.4, { ...G0, rz: -122 }); b(serce(3.4, 2, 12, [.7, 1, .7], [.7, 0, -.7]), R, 0, 0, 5, G0); for (const s of [1, -1]) b(plyta([[-6, 0], [6, 0], [0, 10]], 5, 1.2), '#FF6FAE', s * 12.6, 14.4, 0, { ...G0, rz: -s * 30 }); }
    // kot
    a(loft([[11.6, 21, 17], [14, 25, 20.6], [24, 27, 22.4], [36, 22, 18.6], [44, 14, 12], [46, 0, 0]], 18), F, 0, 0, 3, { g: .1 }); a(kopulka(33, 26, 5, 14), W, 0, 26, 21.4, { g: 0, rx: -6 }); a(kul(34, 28, 28, 15, 10), F, 0, 55, 6, F0); a(kopulka(17, 11, 3.4, 12), W, 0, 50, 18, F0); for (const x of [-5.4, 0, 5.4]) a(kloc(2.6, 7, 1.4, .5), F2, x, 65 - abs(x) * .2, 15.4 - abs(x) * .12, { ...F0, rx: -38, rz: -x * 2 }); for (const s of [1, -1]) { a(plyta([[-5.6, 0], [5.6, 0], [0, 11]], 4, 1.1), F2, s * 10.4, 64.4, 5, { g: 0, rz: -s * 20 }); a(zarys([[-3, 0], [3, 0], [0, 6.4]]), '#F0908A', s * 10.7, 65.6, 7.2, { g: 0, rz: -s * 20 }); a(iko(11, 7, 14, 1), F, s * 14, 14.6, 22, F0); a(rurka([[s * 19, 38, 6], [s * 25, 32, 14], [s * 19, 27, 22]], [5.4, 5.2, 4.8], 5, 7), F, 0, 0, 0, F0); } buzia(a, 0, 53.4, 20.6, 5, { kat: 24, z: (u, v) => v > 0 || abs(u) > 4 ? -.028 * u * u : .5 });
    a(rurka([[22, 16, -8], [32, 14, 2], [34, 13.4, 16], [28, 14, 28]], [4.6, 4.4, 4.2, 3.6], 9, 7), F2, 0, 0, 0, F0); a(tocz([[27.5, 24.4], [26, 29]], 24, { s: [1, .84], f: t => 1 + .085 * Math.max(0, sin(t)) ** 2 }), Y, 0, 0, 3, { ...G0 }); for (let i = 0; i < 9; i++) { const t = (-60 + i * 15) * RAD, q = 26.9 * (1 + .085 * cos(t) ** 2); a(box(.7, i % 2 ? 1.8 : 3, .4), I, sin(t) * q, 26.9, cos(t) * q * .84 + 3, { g: 0, ry: t / RAD, rx: -16 }); }
  }),
  // krzesła w poczekalni: miś z plastrem i gazeta z rybą
  krzesla_w: () => j(a => {
    pret(a, [-44, 14, -3], [44, 14, -3], 1.9, 1.9, '#D7E3EE', M0, 8); for (const s of [1, -1]) { pret(a, [s * 30, 13, -3], [s * 30, 3, -3], 1.7, 1.7, '#D7E3EE', M0, 7); pret(a, [s * 30, 2.4, -16], [s * 30, 2.4, 13], 1.8, 1.8, '#D7E3EE', M0, 7); for (const z of [-16, 13]) a(tocz([[1.6, 0], [2.3, .7], [2.2, 2.4], [0, 3.4]], 8), I, s * 30, 0, z, G0); }
    for (const [x, c] of [[-31, '#46C8D8'], [0, Y], [31, '#FF6FAE']]) { const b = grupa(a, x, 18, 0), S = (v, y0) => { const K = [[-1.6, 13.6], [.6, 14.4], [1.6, 12], [.4, 4], [.6, -5], [4, -10.4], [14, -13.4], [25, -15.6], [28.6, -16.4]]; const f = v * 8, i = Math.min(7, Math.floor(f)); return [mix(K[i][0], K[i + 1][0], f - i), mix(K[i][1], K[i + 1][1], f - i)]; }; b(pole((u, v) => { const [y, z] = S(v), w = 14 * (1 - .16 * abs(v * 2 - 1) ** 5), e = (u - .5) * 2; return [e * w, y + e * e * 2.6 * (v < .55 ? 1 : 0), z + (v > .5 ? e * e * 3.4 : 0)]; }, 5, 7, { gr: 2.4, odw: 1 }), c, 0, 0, 0, G0); }
    // miś
    { const b = grupa(a, 31, 20, 0, { ry: -14 }), F = '#C98A4B'; b(iko(19, 19, 15, 1), F, 0, 8.4, -1, F0); b(kopulka(12, 12, 2, 11), '#FFE1A0', 0, 8, 5.2, F0); b(iko(20, 17, 16.4, 1), F, 0, 23, 0, F0); for (const s of [1, -1]) { b(iko(7.4, 7.4, 4.4, 1), F, s * 8, 30.6, -.6, F0); b(kopulka(4, 4, .9, 7), '#FFE1A0', s * 8, 30.6, 1.5, F0); b(iko(7, 7.4, 13, 1), F, s * 7, 3.6, 8, F0); b(kopulka(4.6, 4.8, .9, 8), '#FFE1A0', s * 7, 3.6, 14.1, F0); b(iko(6.4, 12, 6.4, 1), F, s * 10.6, 12, 2, { g: 0, rz: s * 34 }); b(kopulka(2.4, 2.8, .8, 7), I, s * 3.6, 25, 7.6, { ...G0, ry: s * 18 }); } b(kopulka(9, 6.4, 3, 10), '#FFE1A0', 0, 21, 6.6, F0); b(kopulka(3, 2.2, 1, 7), I, 0, 22.6, 9.2, G0); b(kloc(9, 3, 1, .3), '#FFD3BA', -4.6, 29.2, 5.8, { ...G0, rz: 24, rx: -34 }); b(kloc(2.6, 2.4, 1.2, .3), '#FFF6EA', -4.6, 29.2, 6, { ...F0, rz: 24, rx: -34 }); }
    // gazeta
    { const b = grupa(a, -31, 20.6, 3, { ry: 16, rx: -6 }); for (const s of [1, -1]) { b(kloc(9, 1, 13, .3), W, s * 4.4, .7, 0, { ...F0, rz: s * 6 }); b(zarys(ramka(s * 4.4, 0, 6.6, 9.6, .8, 1)), s > 0 ? '#46B4FF' : '#FF9CC6', 0, 1.6, 0, { ...F0, rx: -90 }); } rybaP(2.8, 4.4, 0).forEach(p => b(zarys(p), '#FF8A3D', 0, 1.7, 0, { ...G0, rx: -90 })); b(zarys(serceP(2.2, 14, -4.4, 0)), R, 0, 1.7, 0, { ...G0, rx: -90 }); }
  }),
  // lampa zabiegowa z kocimi uszami
  lampa_w: () => j(a => {
    const T = '#FF6FAE'; a(tocz([[0, 1], [17, 1], [18, 2.4], [17, 5.4], [6, 7.6], [4, 10]], 18), W, 0, 0, -8, G0); obrot(5, t => a(iko(4.6, 4.6, 4.6, 1), I, sin(t) * 15.4, 2, cos(t) * 15.4 - 8, G0)); a(tocz([[3, 8], [2.6, 12], [2.6, 58], [3.8, 59], [3.8, 63], [2.4, 64]], 10), '#D7E3EE', 0, 0, -8, M0);
    a(rurka([[0, 62, -8], [0, 92, -10], [0, 110, -4], [0, 112, 10], [0, 104, 18]], [2.4, 2.4, 2.4, 2.4, 2.8], 14, 8), T, 0, 0, 0, G0); a(iko(8, 8, 8, 1), Y, 0, 103, 18.6, M0);
    const b = grupa(a, 0, 92, 24, { rx: 58 }); b(tocz([[0, -9], [9, -8.4], [20, -4], [25, 1], [25.4, 3.4], [23.6, 4.6], [22, 3.4]], 24), T, 0, 0, 0, { ...G0, rx: 90 }); b(tocz([[22.4, 3.2], [0, 3.4]], 24), W, 0, 0, 0, { ...G0, rx: 90 }); obrot(5, t => { b(kopulka(12.4, 12.4, 2, 12), '#FFF6D8', sin(t) * 13.4, cos(t) * 13.4, 3.4, L); }, .628); b(kopulka(10, 10, 2, 11), '#FFE9A8', 0, 0, 3.4, L); for (const s of [1, -1]) { b(plyta([[-8, 0], [8, 0], [0, 14]], 5, 1.4), T, s * 15.6, 17.6, 0, { ...G0, rz: -s * 34 }); b(zarys([[-4.4, 0], [4.4, 0], [0, 8]]), '#FFE1E8', s * 16.2, 19, 2.6, { g: 0, rz: -s * 34 }); }
  }),
  // półka: puchar za odwagę, książki, kot ze stetoskopem, słój lizaków, roślinka
  polka_w: () => j(a => {
    a(kloc(110, 3.4, 20, 1.1), W, 0, 0, 0, G0); for (const s of [1, -1]) a(plyta([[-9, -1.4], [-9, -14], [-6.4, -14], [6, -4], [7, -1.4]], 3, .7, { gl: .3 }), '#8FE3C8', s * 42, 0, 0, { ...G0, ry: -90 });
    { const b = grupa(a, -45, 1.6, 0); b(tocz([[0, 0], [5.4, 0], [5.6, 3.4], [4.6, 4]], 12), '#8A4FD0', 0, 0, 0, G0); b(tocz([[3.4, 4], [1.5, 6], [1.5, 8], [5, 11], [6.6, 17], [6.9, 20.4], [6.2, 21], [5.8, 20], [0, 16]], 13), Y, 0, 0, 0, M0); for (const s of [1, -1]) b(rurka([[s * 6.2, 18.6, 0], [s * 10, 17.6, 0], [s * 9, 12.6, 0], [s * 5.2, 11.6, 0]], .85, 7, 5), Y, 0, 0, 0, M0); rybaP(3.6, .4, 15.4).forEach(p => b(zarys(p), W, 0, 0, 6.6, { ...G0 })); }
    for (const [x, h, c, rz] of [[-31, 18, '#FF6FAE', 0], [-26, 21, '#46C8D8', 0], [-21, 17, Y, 0], [-14.6, 19, '#8A4FD0', 13]]) { const b = grupa(a, x, 1.7, 0, { rz }); b(kloc(4.6, h, 13.4, .7), c, 0, h / 2, 0, G0); b(box(3.6, h + .24, 12), W, 0, h / 2, -.4, F0); b(zarys(serceP(1.5, 12)), W, 0, h * .66, 6.8, F0); b(box(4.7, .9, .4), W, 0, h * .3, 6.7, F0); }
    { const b = grupa(a, 5, 1.6, 0), F = '#FFF6EA'; b(tocz([[0, 0], [7.4, 0], [7.8, 1], [6.8, 5], [4.4, 9]], 13), F, 0, 0, 0, { ...G, g: .1 }); b(kul(15, 13, 13, 14, 9), F, 0, 14.6, 0, G0); for (const s of [1, -1]) { b(plyta([[-2.6, 0], [2.6, 0], [0, 5.2]], 2, .5), F, s * 4.6, 18.8, 0, { ...G0, rz: -s * 18 }); b(zarys([[-1.3, 0], [1.3, 0], [0, 2.8]]), '#FF9CC6', s * 4.75, 19.5, 1.1, { g: 0, rz: -s * 18 }); } buzka(b, 0, 14, 6.4, 2, { kat: 22, z: u => -.09 * u * u }); b(kopulka(.9, .6, .3, 6), '#FF6FAE', 0, 13.7, 6.5, G0);
      b(rurka([[-7.4, 14.6, 1.4], [-6.8, 9.6, 4], [-3.6, 5.6, 7.2], [0, 3.8, 8.2], [3.6, 5.6, 7.2], [6.8, 9.6, 4], [7.4, 14.6, 1.4]], .62, 14, 5), '#46C8D8', 0, 0, 0, G0); b(tocz([[1.9, -.7], [2.2, -.3], [2.2, .5], [1.7, .9], [0, .9]], 10), '#D7E3EE', 0, 3.4, 8.8, { ...M0, rx: 78 }); b(zarys(serceP(1.2, 12)), R, 0, 3.4, 9.8, G0); }
    { const b = grupa(a, 26, 1.6, 0); b(tocz([[0, 0], [6, 0], [6.6, .8], [6.2, 11], [5.4, 11.4], [5, 10]], 13), '#C9F0FF', 0, 0, 0, L); b(tocz([[6.7, 2.6], [6.5, 7.4]], 13), '#FF9CC6', 0, 0, 0, F0); b(serce(2, 1, 12, [.7, 1, .7], [.7, 0, -.7]), W, 0, 5, 6.8, G0); [[-3.4, 1, 17, '#FF4F93', 13], [0, -1.6, 20.6, Y, 0], [3.4, .8, 17.4, '#46C878', -13]].forEach(([x, z, h, c, rz]) => { pret(b, [x * .5, 6, z], [x * 1.3, h, z], .36, .36, W, { ...G0, k: 0 }, 5); b(tocz([[0, -1], [3.3, -.9], [3.7, 0], [3.3, .9], [0, 1]], 12), c, x * 1.36, h + 2.4, z, { ...G0, rx: 90, kol: 'YXZ' }); b(obw(1.9, .3, 9, 3), W, x * 1.36, h + 2.4, z + 1, F0); }); }
    { const b = grupa(a, 46, 1.6, 0); b(tocz([[0, 0], [5.4, 0], [6, .6], [7, 7.6], [6.4, 8.4], [5.8, 7.6], [0, 7.4]], 13), '#8FE3C8', 0, 0, 0, G0); for (const s of [1, -1]) b(plyta([[-2.2, 0], [2.2, 0], [0, 4.2]], 1.7, .4), '#8FE3C8', s * 4, 7.2, 3.6, { ...G0, rz: -s * 14, ry: s * 30 }); mini(b, 0, 4.4, 6.5, 1.5, { kat: 18, z: u => -.08 * u * u }); for (const [t, e, l] of [[0, 14, 12], [60, 40, 10], [120, 34, 11], [180, 30, 10], [240, 34, 11], [300, 40, 10]]) grupa(b, 0, 7, 0, { ry: t, rx: e, kol: 'YXZ' })(lisc(l, 4.6, .8, { c: -.5 }), t % 120 ? '#6FCB74' : '#4FB35A', 0, 0, 0, F0); }
  }),
  // półka: rolki bandaża, rybka w kuli, szkielet ryby na podstawce, kosz kłębków
  polka2_w: () => j(a => {
    a(kloc(110, 3.4, 20, 1.1), W, 0, 0, 0, G0); for (const s of [1, -1]) a(plyta([[-9, -1.4], [-9, -14], [-6.4, -14], [6, -4], [7, -1.4]], 3, .7, { gl: .3 }), '#FF9CC6', s * 42, 0, 0, { ...F0, ry: -90 });
    for (const [x, y, c] of [[-50, 0, '#FF9CC6'], [-39, 0, '#7BE3EE'], [-44.5, 9, '#FFC636']]) { const b = grupa(a, x, 7.2 + y, 0, { rx: 90 }); b(tocz([[0, -5.6], [5, -5.6], [5.4, -5.2], [5.4, 5.2], [5, 5.6], [0, 5.6]], 13), W, 0, 0, 0, F0); b(tocz([[5.5, -1.6], [5.5, 1.6]], 13), c, 0, 0, 0, F0); b(tocz([[3.8, 5.62], [3.2, 5.9], [2.6, 5.62]], 12), c, 0, 0, 0, F0); b(tocz([[1.6, 5.62], [0, 5.9]], 8), c, 0, 0, 0, F0); }
    { const b = grupa(a, -14, 1.6, 0); b(tocz([[0, 0], [6, 0], [8.6, 3], [9.6, 8], [8.4, 13], [6, 15.4]], 16), '#8FDCFF', 0, 0, 0, L); b(tocz([[5.8, 15], [6.8, 15.4], [6.8, 16.6], [5.6, 17], [5, 15.8], [0, 15.4]], 16), '#FFFDF6', 0, 0, 0, G0); b(kopulka(10.6, 7, 1.6, 12), '#FF8A3D', -.4, 8.6, 8.6, G0); for (const e of [36, -36]) b(lisc(5, 3.4, .8, { t: 0 }), '#FFB81F', 4, 8.6, 8.8, { ...G0, rz: -90 + e, ry: 20 }); oko(b, -3, 9.4, 9.8, 1.9, 2.3); b(kopulka(1.4, .9, .3, 6), '#FF4F93', -4.8, 7.4, 9.4, G0); for (const [x, y, r] of [[4.6, 12.4, .8], [2.6, 13.6, .6], [-5.4, 13, .7]]) b(kopulka(r * 2, r * 2, .4, 6), '#FFFFFF', x, y, 7.4, L); a(tocz([[8.1, .6], [9, 2.6]], 16), '#FFE1A0', -14, 1.6, 0, F0); }
    { const b = grupa(a, 14, 1.6, 0); b(kloc(20, 3, 10, 1), '#8C5A33', 0, 1.5, 0, G0); pret(b, [0, 3, 0], [0, 10, 0], .6, .6, Y, M0, 6); const Z = '#FFFDF6'; b(rurka([[-6, 11.6, 0], [0, 12.4, 0], [8, 11, 0]], [.8, .7, .5], 6, 5), Z, 0, 0, 0, G0); for (const [x, h] of [[-3, 4.6], [-.4, 4.4], [2.2, 3.8], [4.6, 2.8]]) for (const s of [1, -1]) b(rurka([[x, 12, 0], [x + 1.2, 12 + s * h * .6, 0], [x + .8, 12 + s * h, 0]], [.55, .5, .3], 3, 4), Z, 0, 0, 0, G0); b(iko(7, 6.4, 4.6, 1), Z, -8.6, 11.4, 0, G0); b(kopulka(1.9, 1.9, .5, 7), I, -9, 12.2, 2.1, G0); b(plyta([[8, 11], [12.6, 6.6], [11.4, 11], [12.6, 15.4]], 1, .3, { gl: .2 }), Z, 0, 0, 0, G0); }
    { const b = grupa(a, 41, 1.6, 0); b(tocz([[0, 0], [8, 0], [8.6, .8], [10, 7], [9.4, 8], [8.6, 7], [0, 6]], 15, { f: (t, y) => 1 + .03 * sin(t * 15 + y * 3) }), '#DDA05E', 0, 0, 0, { ...G, g: .16 }); for (const [x, y, z, r, c, d] of [[-4, 9.4, 1.6, 5, '#FF6FAE', '#FF4F93'], [4.6, 9, 2, 4.6, '#46C8D8', '#8FE3C8'], [.6, 13, -2, 4.6, Y, '#FF8A3D']]) { b(iko(r * 2, r * 2, r * 2, 1), c, x, y, z, G0); for (const q of [20, 100]) b(obw(r * .98, .34, 13, 3), d, x, y, z, { ...G0, ry: q, rx: q * .7 }); } pret(b, [-9, 17, 1], [8, 7, 3], .4, .4, '#FFFDF6', G0, 5); b(iko(2, 2, 2, 0), R, -9.4, 17.3, 1, G0); }
  }),

  /* ---------------------------------------------------------------- wielkie rzeczy między torami */
  // słój ciasteczek z uszami na pokrywce
  sloik_w: () => j(a => {
    a(tocz([[0, 0], [5.2, 0], [6.2, .8], [6.4, 2], [6.4, 9.6], [5, 11.6]], 16), '#C9F0FF', 0, 0, 0, L); a(tocz([[4.9, 11.2], [6, 11.6], [6, 13.2], [4.6, 14.4], [0, 14.9]], 16), '#FF6FAE', 0, 0, 0, G0); for (const s of [1, -1]) { a(plyta([[-1.9, 0], [1.9, 0], [0, 3.8]], 1.5, .4), '#FF6FAE', s * 3.3, 13.4, 0, { ...G0, rz: -s * 16 }); a(zarys([[-1, 0], [1, 0], [0, 2]]), '#FFE1E8', s * 3.4, 14, .8, { g: 0, rz: -s * 16 }); } a(serce(1.5, 1.2, 12, [.7, 1, .7], [.7, 0, -.7]), R, 0, 15.9, 0, G0);
    // ciastka wygięte po szkle, żeby nie odstawały na bokach
    const na = (g, t, y, k = 0) => wyg(g.rotateZ(k * 14 * RAD), (u, v, w) => { const f = t * RAD + u / 6.34; return [sin(f) * (6.34 + w), y + v, cos(f) * (6.34 + w)]; }), ci = (t, y, k, C) => { const b = (g, c) => a(na(g, t, y, k), c, 0, 0, 0, G0); if (k) { b(kopulka(3.2, 2.3, .4, 11).translate(-.5, 0, 0), C); b(plyta([[.7, 0], [2.3, -1.15], [1.95, 0], [2.3, 1.15]], .5, .15, { t: 0, gl: .2 }).translate(0, 0, .02), C); b(iko(.46, .46, .3, 0).translate(-1.35, .3, .3), I); } else { b(kopulka(3.3, 3.3, .4, 11), C); for (const [u, v] of [[-.6, .5], [.65, .25], [-.1, -.75]]) b(iko(.62, .62, .4, 0).translate(u, v, .33), '#5B3320'); } };
    ci(-74, 2.6, 1, '#C98A4B'); ci(-100, 6, 0, '#DDA05E'); ci(78, 2.8, 0, '#DDA05E'); ci(98, 6.2, -1, '#C98A4B'); ci(-60, 8.3, 0, '#DDA05E'); ci(60, 7.8, 1, '#C98A4B'); ci(172, 6, 1, '#C98A4B'); ci(12, 9.6, 1, '#C98A4B');
    a(plyta(elipsa(0, 0, 4.5, 3.4, 18), 1, .4, { t: 0 }), W, 0, 5, 5.9, G0); buzia(a, 0, 5, 6.5, 1.35, { z: u => -.02 * u * u }); { const b = grupa(a, 6.7, 1.05, 4.7, { ry: 30, rx: -62 }); rybaP(2.6).forEach((p, i) => b(plyta(p, 1, .35, { gl: i ? .2 : .7 }), '#C98A4B', 0, 1.6, 0, G0)); b(kopulka(.6, .6, .2, 5), I, -1.5, 2, .5, G0); }
  }, -.9, -.6),
  // listek tabletek: srebrna płytka i kolorowe pastylki z minami
  tabletki_w: () => j(a => {
    const b = grupa(a, 0, 0, -1.4, { rx: -13 }); b(plyta(ramka(0, 7.4, 11.4, 14.8, 1.3, 2), .8, .25), '#D7E3EE', 0, 0, 0, M0); b(plyta(ramka(0, 7.4, 10, 13.4, .9, 2), .3, .1, { t: 0 }), '#F3F6F9', 0, 0, .5, M0);
    [['#FF4F93', '#FFFDF6'], ['#46C878', '#FFFDF6'], [Y, '#FF8A3D'], ['#46B4FF', '#FFFDF6'], ['#C06BFF', '#FFFDF6'], null].forEach((c, i) => { const x = i % 2 ? 2.5 : -2.5, y = 11.9 - (i >> 1) * 4.5, q = grupa(b, x, y, .6); q(tocz([[2.15, 0], [2.15, .3], [1.9, .5]], 12), '#C4D0DE', 0, 0, 0, { ...M0, rx: 90 }); if (!c) { q(tocz([[1.8, .3], [0, .1]], 9), '#3B4256', 0, 0, 0, { ...G0, rx: 90 }); for (let k = 0; k < 5; k++) q(zarys([[-.5, 0], [.5, 0], [0, 1.1]]), '#D7E3EE', cos(k * 1.257) * 1.8, sin(k * 1.257) * 1.8, .4, { ...M0, rz: k * 72 - 90, rx: 0 }); return; } q(kopulka(3.6, 3.6, 1.5, 12), c[0], 0, 0, .3, G0); mini(q, 0, 0, 1.76, .62, { z: (u, v) => -.32 * (u * u + v * v), nos: c[1] }); });
    // wypadła szósta, wesoła kapsułka i serduszko obok
    { const c = grupa(a, 6.6, 1.6, 4.4, { ry: -24, rz: 90 }); c(tocz([[1.62, 0], [1.62, 1.7], [1.1, 2.9], [0, 3.4]], 10), R, 0, 0, 0, G0); c(tocz([[0, -3.4], [1.1, -2.9], [1.62, -1.7], [1.62, 0]], 10), W, 0, 0, 0, G0); } a(serce(1.9, 1.5, 12, [.7, 1, .7], [.7, 0, -.7]), '#FF6FAE', -5.8, .9, 4.4, { ...G0, rx: -76, rz: 20 }); a(iko(3, 1.8, 3, 1), '#8FE3C8', -1.4, .8, 5.4, G0);
  }, -.6, -.6),
  // kość-przytulanka z kokardą
  kosc_w: () => j(a => {
    // oparta jednym końcem o piłeczkę
    a(iko(3.5, 3.4, 3.5, 1), '#8FC94A', 7.5, 1.65, 1, F0); const b = grupa(a, 0, 6.8, 0, { rz: 13, ry: -8 }), C = '#FFF6EA'; b(loft([[-6.6, 2.7, 2.4], [-3, 2.3, 2.1], [0, 2.25, 2], [3, 2.3, 2.1], [6.6, 2.7, 2.4]], 12), C, 0, 0, 0, { ...F0, rz: 90 }); for (const s of [1, -1]) for (const e of [1, -1]) b(iko(6, 5.8, 5.4, 1), C, s * 7.3, e * 2.35, 0, F0);
    buzia(b, 0, .3, 2.05, 1.1, { kat: 6, z: (u, v) => -.12 * v * v }); for (const s of [1, -1]) { b(tocz([[2.76, -.6], [2.9, 0], [2.76, .6]], 12, { s: [1, .9] }), s > 0 ? '#FF4F93' : '#46C8D8', s * 3.7, 0, 0, { ...G0, rz: 90 }); } const k = grupa(b, 0, 3, .5, { rx: -12 }); for (const s of [1, -1]) k(tocz([[.35, 0], [1.05, 1.1], [1.35, 2.3], [1.05, 3], [0, 3.1]], 8, { s: [1, .7] }), '#FF4F93', 0, 0, 0, { ...G0, rz: -s * 84 }); k(iko(1.4, 1.6, 1.5, 1), '#FF6FAE', 0, 0, .2, G0);
    for (const [x, y, r] of [[7.6, 3, 20], [-7.4, -2.4, -20]]) for (const e of [-.5, .5]) b(rurka([[x - 1 + e, y - .9, 2.5], [x + e, y, 2.9], [x + 1 + e, y + .9, 2.5]], .16, 3, 3), '#F0908A', 0, 0, 0, F0);
  }),
  // smutny kociak w kołnierzu na różowej poduszce; rybka tuż obok, a nie da się sięgnąć
  kolnierz_w: () => j(a => {
    const F = '#9C93A6', J = '#FFFDF6'; a(tocz([[0, 0], [5.6, 0], [6.5, .8], [6.5, 1.6], [5.6, 2.4], [0, 2.7]], 18, { e: 2.6 }), '#FF9CC6', 0, 0, 0, F0); a(tocz([[6.52, .95], [6.75, 1.2], [6.52, 1.45]], 18, { e: 2.6 }), J, 0, 0, 0, F0);
    a(loft([[2.2, 3.4, 3], [3, 3.9, 3.5], [5.4, 3.3, 3, 0, -.2], [8.4, 2, 1.9, 0, -.2]], 14), F, 0, 0, -.6, { g: .1 }); a(kopulka(4, 4.4, 1, 10), J, 0, 4.6, 2, { ...F0, rx: -8 }); for (const s of [1, -1]) { a(iko(2.5, 1.7, 3.2, 1), J, s * 1.9, 3, 3.2, F0); a(iko(2.8, 2.4, 4, 1), F, s * 3.4, 3.2, .8, F0); } a(rurka([[2.6, 3.2, -3], [5.4, 3.2, -2], [5.8, 3.1, 1.4], [4, 3.2, 4]], [.9, .95, .9, .7], 8, 6), F, 0, 0, 0, F0);
    const k = grupa(a, 0, 8, .2, { rx: 62 }); k(tocz([[2.3, -.4], [2.5, .2], [6.3, 5], [6.75, 5.3], [6.45, 5.6], [2.6, .8], [0, .7]], 22), '#EAF7FF', 0, 0, 0, G0); k(obw(6.5, .42, 22, 4), '#8FE3C8', 0, 5.3, 0, { ...G0, rx: 90 }); k(tocz([[0, -2], [2, -1.9], [2.75, -1.2], [2.85, -.2], [2.5, .4]], 14), '#FF4F93', 0, 0, 0, G0); for (const t of [-60, 0, 60]) { const q = grupa(k, sin((t + 180) * RAD) * 4.65, 2.7, cos((t + 180) * RAD) * 4.65, { ry: t + 180, rx: 38, kol: 'YXZ' }); lapa(q, '#FF6FAE', 0, 0, .12, 1, { n: 8, gr: .16 }); }
    const h = grupa(a, 0, 9.6, 2.9, { rx: -8, rz: 7 }); h(kul(6.6, 5.7, 5.4, 16, 10), F, 0, 0, 0, F0); h(kopulka(3.2, 2.5, 1.1, 10), J, 0, -1.1, 2.1, F0); for (const s of [1, -1]) { h(tocz([[1.35, 0], [1.05, 1], [0, 2.6]], 7, { s: [1, .6] }), F, s * 2, 1.7, -.2, { ...F0, rz: -s * 24 }); h(zarys([[-.7, 0], [.7, 0], [0, 1.5]]), '#FF8FA8', s * 2.15, 2.15, .68, { g: 0, rz: -s * 24, rx: -8 }); const e = grupa(h, s * 1.4, .3, 2.5, { ry: s * 22 }); oko(e, 0, 0, 0, 1.3, 1.6); e(rurka([[-s * .5, 1.25, .1], [0, 1.05, .22], [s * .6, .75, .1]], .13, 3, 4), I, 0, 0, 0, F0); }
    h(kopulka(.7, .46, .24, 7), '#FF6FAE', 0, -.5, 3.12, G0); h(rurka(luk(0, -1.75, .5, 25, 155, 5).map(p => [...p, 3.02]), .11, 5, 4), I, 0, 0, 0, F0); h(kropla(.42, 7), '#46B4FF', 2.35, -1, 2.3, G0);
    { const b = grupa(a, -4, .5, 7.2, { rx: -74, rz: 12 }); rybaP(2.6).forEach((p, i) => b(plyta(p, .9, .3, { t: 0, gl: i ? .2 : .7 }), '#FF8A3D', 0, 0, 0, G0)); b(kopulka(.6, .6, .2, 6), I, -1.5, .3, .4, G0); }
  }, .1, -1),
  // zamknięty transporter: oczy w ciemności i łapa przez kratkę
  transporter_w: () => j(a0 => {
    const a = grupa(a0, 0, 0, 0, { s: .96 }), D = Y, U = '#FFFDF6', P = '#FF4F93'; a(loft([[.2, 0, 0], [.2, 5.2, 6.2], [.9, 5.9, 6.9], [5, 6.1, 7.1]], 24, { e: 4 }), D, 0, 0, 0, { ...G, g: .1 }); a(loft([[4.9, 6.1, 7.1], [4.9, 6.6, 7.6], [6, 6.6, 7.6], [6.1, 6.1, 7.1]], 24, { e: 4 }), '#46C8D8', 0, 0, 0, G0); a(loft([[6, 6.1, 7.1], [9.4, 5.6, 6.5], [10.8, 4.5, 5.4], [11.2, 0, 0]], 24, { e: 3.6 }), U, 0, 0, 0, G0);
    a(plyta(ramka(0, 5.5, 9.4, 8.4, 2.6, 3), 3, .5, { t: 0 }), P, 0, 0, 6.6, G0); a(zarys(ramka(0, 5.5, 7.6, 6.6, 1.9, 3)), '#1D1E2E', 0, 0, 8.14, G0); for (const s of [1, -1]) { a(kopulka(1.7, 2, .24, 9), '#FFD23A', s * 1.42, 6.3, 8.16, L); a(kopulka(.8, 1.6, .1, 7), I, s * 1.36, 6.3, 8.36, G0); } a(kopulka(.7, .46, .16, 6), '#FF8FA8', 0, 5, 8.16, F0);
    for (const x of [-2.6, 0, 2.6]) pret(a, [x, 2.4, 8.62], [x, 8.6, 8.62], .26, .26, '#EAF1F8', { ...M0, k: 0 }, 6); for (const y of [4.2, 7.6]) pret(a, [-3.7, y, 8.62], [3.7, y, 8.62], .26, .26, '#EAF1F8', { ...M0, k: 0 }, 6); a(kloc(.9, 2, 1, .3), Y, 4.2, 5.5, 8.2, M0);
    a(rurka([[1.3, 3.3, 8.2], [1.35, 3.1, 9.4], [1.5, 2, 10.6], [1.6, 1.2, 11]], [.95, 1, 1.15, 1.2], 6, 7), '#F28A2E', 0, 0, 0, F0); { const b = grupa(a, 1.65, 1.1, 11.6, { rx: 18 }); b(iko(2.9, 2.3, 2.4, 1), W, 0, 0, 0, F0); lapa(b, '#FF8FA8', 0, -.05, 1.02, .72, { n: 8, gr: .24, mat: 'fur', z: (u, v) => -.18 * (u * u + v * v) }); }
    a(rurka([[0, 10.6, -3.2], [0, 12.9, -2.6], [0, 13.2, 0], [0, 12.9, 2.6], [0, 10.6, 3.2]], .72, 10, 7), P, 0, 0, 0, G0);
    for (const s of [1, -1]) { for (const z of [-3, .6]) a(kloc(.5, 2.3, 2, .2), '#8FE3FF', s * 5.8, 8, z, { ...G0, rz: s * 8 }); a(kloc(.8, 1.8, 1.6, .3), Y, s * 6.6, 5.5, 4, M0); lapa(a, W, s * 6.05, 2.9, 0, 1.3, { ry: s * 90, gr: .22, n: 9 }); }
  }, 0, -2.6),
  // szczotka oparta o kłąb wyczesanej sierści
  szczotka_w: () => j(a => {
    const F = '#B98AF0'; { const b = grupa(a, -2.9, 4.5, 0); b(kul(10.2, 9, 9.2, 18, 11), F, 0, 0, 0, { g: .1 }); const kos = (x, y, z, rz, rx, s, k = .1) => b(wyg(tocz([[1.5, -1], [1.75, .1], [1.35, 1.3], [.65, 2.3], [0, 3]], 8), (u, v, w) => [u + v * abs(v) * k, v, w], 1), F, x, y, z, { ...F0, rz, rx, s });
      kos(-.9, 4, .5, 12, 6, 1.1); kos(.9, 3.9, .3, -20, 4, .95); kos(.1, 3.8, -1.2, 0, -26, 1.1); for (const s of [1, -1]) { kos(s * 4.1, -.2, .9, -s * 78, 0, .85, -s * .1); kos(s * 3.9, -2, .7, -s * 102, 0, .8, -s * .1); } for (const [x, y, rx] of [[-1.2, .8, -72], [1.2, -.4, -84]]) kos(x, y, -3.6, 0, rx, 1, 0); buzia(b, 0, .1, 4.62, 1.45, { kat: 20, z: (u, v) => -.1 * u * u - .08 * v * v }); }
    const b = grupa(a, 6.1, 1, .6, { rz: 17, rx: -10, ry: -12 }), C = '#46C8D8'; b(loft([[0, 0, 0, 0, 0], [.1, 1, .8], [1, 1.35, 1.05], [3.6, 1, .85], [5.6, .95, .85], [6.6, 2, .95], [7.6, 2.75, 1], [11.4, 2.95, 1], [13.4, 2.4, .95], [14.4, 1.2, .7], [14.6, 0, 0]], 14), C, 0, 0, 0, G0); b(tocz([[1.2, 2.2], [1.36, 2.7], [1.2, 3.2]], 12, { s: [1, .82] }), Y, 0, 0, 0, G0);
    b(plyta(elipsa(0, 10.3, 2.3, 3.4, 16), .5, .2, { t: 0 }), '#FFE1E8', 0, 0, 1.1, F0); for (const [x, y] of [[-1.3, 8.6], [0, 8.2], [1.3, 8.6], [-1.6, 10.3], [-.55, 10], [.55, 10.4], [1.6, 10.1], [-1.2, 12], [0, 12.2], [1.2, 12]]) { pret(b, [x, y, 1.2], [x * 1.08, y, 2.5], .13, .11, '#D7E3EE', { ...M0, k: 0 }, 4); b(iko(.5, .5, .5, 0), '#FF4F93', x * 1.08, y, 2.6, G0); } b(krzak(3.4, 2.3, 1.3, 9, 5, .2), F, .1, 9.4, 1.7, F0); b(serce(1, .5, 12, [.7, 1, .7], [.7, 0, -.7]), W, 0, 4.7, .9, G0);
  }, -.4, -.4),
  // klepsydra z różowym piaskiem i uszami
  klepsydra_w: () => j(a => {
    const D = '#8A4FD0', S = '#FF7AC8', Z = '#C9F0FF', cz = (y, o = 0) => tocz([[0, y], [4.9, y], [5.4, y + .5], [5.4, y + 1.3], [4.9, y + 1.8], [0, y + 1.8]], 18); a(cz(0), D, 0, 0, 0, G0); a(cz(14.2), D, 0, 0, 0, G0); for (const y of [.9, 15.1]) a(tocz([[5.42, y - .22], [5.56, y], [5.42, y + .22]], 18), Y, 0, 0, 0, M0);
    a(tocz([[3.4, 1.7], [4.2, 2.8], [4.3, 4.4], [3.95, 5.6]], 18), S, 0, 0, 0, F0); a(tocz([[3.95, 5.6], [3, 6.8], [1.3, 7.6], [.8, 8], [1.3, 8.4]], 18), Z, 0, 0, 0, L); a(tocz([[1.3, 8.4], [3, 9.2], [3.95, 10.4], [4.25, 11.3]], 18), S, 0, 0, 0, F0); a(tocz([[4.25, 11.3], [4.2, 13.2], [3.4, 14.3]], 18), Z, 0, 0, 0, L); a(tocz([[.86, 7.8], [.94, 8], [.86, 8.2]], 12), Y, 0, 0, 0, M0);
    buzia(a, 0, 3.9, 4.3, 1.25, { kat: 22, z: u => -.13 * u * u }); for (const [y, h] of [[12.5, 1.5], [6.3, .8]]) a(kopulka(.8, h, .14, 7), '#FFFFFF', -2.3, y, y > 9 ? 3.45 : 2.45, { ...L, ry: -34, rz: y > 9 ? -8 : -40, rx: y > 9 ? -8 : -44 });
    for (const [x, z] of [[4.75, 0], [-4.75, 0], [0, -4.75]]) { a(tocz([[.5, 1.6], [.75, 2.6], [.42, 5], [.42, 11], [.75, 13.4], [.5, 14.4]], 7), Y, x, 0, z, M0); a(iko(1.5, 1.5, 1.5, 0), '#FF4F93', x, 8, z, G0); }
    for (const s of [1, -1]) { a(plyta([[-2, 0], [2, 0], [0, 3.6]], 1.6, .4), D, s * 2.9, 15.7, 0, { ...G0, rz: -s * 14 }); a(zarys([[-1.1, 0], [1.1, 0], [0, 2]]), '#FF9CC6', s * 3, 16.2, .82, { g: 0, rz: -s * 14 }); } lapa(a, W, 0, 15.1, 5.4, .62, { n: 8, gr: .22 });
  }),
  // miska-kot z chrupkami i ogonem ryby
  miska_w: () => j(a => {
    const C = '#46B4FF'; a(tocz([[0, 0], [6.5, 0], [7.1, .7], [6.9, 2.2], [6, 5], [5.6, 5.4], [5, 5], [4.8, 4.4]], 24), C, 0, 0, 0, { ...G, g: .1 }); a(tocz([[7.12, .5], [7.3, .95], [7.05, 1.4]], 24), W, 0, 0, 0, G0); for (const s of [1, -1]) { a(plyta([[-1.9, 0], [1.9, 0], [0, 3.7]], 1.3, .4), C, s * 3.5, 4.5, 4, { ...G0, rz: -s * 16, ry: s * 34 }); a(zarys([[-1, 0], [1, 0], [0, 2]]), '#FF9CC6', s * 3.95, 5.1, 4.62, { g: 0, rz: -s * 16, ry: s * 34 }); }
    { const b = grupa(a, 0, 2.7, 6.62, { rx: -17 }); buzia(b, 0, 0, 0, 1.4, { kat: 20, z: u => -.08 * u * u }); for (const s of [1, -1]) for (const e of [0, 1]) b(kloc(1.9, .2, .2, .08), W, s * 4, -.5 - e * .75, -1.42, { ...F0, rz: s * (e ? -14 : 8), ry: s * 34 }); }
    a(tocz([[5, 4.4], [4, 5.7], [2.4, 6.7], [0, 7.1]], 14, { f: (t, y) => 1 + .05 * sin(t * 5 + y * 2) }), '#A9692F', 0, 0, 0, F0); [[-3.4, 5.9, 1.2], [-2.2, 6.4, 3], [0, 6.5, 3.6], [2.4, 6.3, 2.8], [3.6, 5.9, .8], [-1, 7.2, 1], [1.4, 7.1, .8], [-3, 6.2, -1.6], [-.8, 6.9, -2], [3, 6, -1.8]].forEach(([x, y, z], i) => { const r = i * 47; i % 3 === 1 ? a(serce(1.05, .8, 10, [.7, 1, .7], [.7, 0, -.7]), '#C98A4B', x, y, z, { ...F0, rx: -58, rz: r % 50 - 20 }) : a(iko(1.9, 1.3, 1.9, i > 6 ? 0 : 1), i % 3 ? '#8C5A33' : '#C98A4B', x, y, z, { ...F0, ry: r }); });
    { const b = grupa(a, .9, 6.2, -1.2, { rz: -14, ry: -16 }); b(loft([[-1, 1.9, 1], [1, 1.7, .9], [3, .95, .6], [4.2, .6, .42]], 12), '#FF8A3D', 0, 0, 0, G0); for (const s of [1, -1]) b(tocz([[.5, -.6], [1.05, .9], [1.3, 2.4], [1, 3.6], [0, 4.2]], 9, { s: [1, .42] }), '#FF8A3D', s * .35, 4.2, 0, { ...G0, rz: -s * 33 }); for (const [x, y] of [[-.7, .6], [.6, .4], [0, 1.9]]) b(kopulka(.8, .6, .16, 6), Y, x, y, y > 1 ? .8 : .88, G0); }
  }),
  // plastikowa piłka-klatka ze złotym dzwonkiem i piórkami
  pilka_w: () => j(a => {
    const b = grupa(a, 0, 6.4, 0, { rz: -16, rx: 14 }), C = '#FF4F93'; for (const t of [0, 60, 120]) b(rurka(luk(0, 0, 5.6, 0, 360, 12).slice(0, 12).map(([x, y]) => [x, y, 0]), .72, 20, 6, { z: 1, pl: [.8, 1.25] }), C, 0, 0, 0, { ...G0, ry: t }); b(obw(5.75, .62, 24, 6), '#46C8D8', 0, 0, 0, { ...G0, rx: 90 }); for (const s of [1, -1]) b(tocz([[1.6, -.6], [2.15, .05], [2.05, .65], [1.35, 1.05], [0, 1.15]], 13), Y, 0, s * 5.55, 0, { ...G0, rx: s > 0 ? 0 : 180 });
    b(tocz([[0, -2.6], [1.7, -2.4], [2.7, -1.2], [2.9, 0], [2.7, 1.2], [1.7, 2.4], [0, 2.7]], 15), '#FFC42E', 0, -.4, 0, M0); b(tocz([[2.92, -.3], [3.1, 0], [2.92, .3]], 15), '#FFFDF6', 0, .5, 0, G0); pret(b, [0, 2, 0], [0, 5.4, 0], .22, .22, W, { ...G0, k: 0 }, 5); buzka(b, 0, -1, 2.78, .82, { kat: 20, z: u => -.17 * u * u });
    for (const [rz, rx, c, l] of [[30, 0, '#46B4FF', 5.4], [-4, 0, '#FFC636', 6.2], [-38, 8, '#FF7AC8', 5.2]]) { const q = grupa(b, 0, 5.9, 0, { rz, rx }); q(lisc(l, 2.1, .5, { w: 1, c: -.3 }), c, 0, .2, 0, G0); pret(q, [0, 0, 0], [0, l * .5, .3], .16, .12, W, { ...G0, k: 0 }, 4); }
  }, .3, 0),
  // otwarta apteczka: wewnątrz bandaż, plastry, buteleczka i myszka
  apteczka_w: () => j(a => {
    const C = '#8FE3C8', J = W; a(loft([[0, 0, 0], [0, 6.4, 4], [.8, 7, 4.5], [5.6, 7, 4.5], [6.2, 6.8, 4.3], [6.2, 6, 3.6], [4.8, 5.9, 3.5]], 20, { e: 5 }), C, 0, 0, 0, { ...G, g: .08 }); a(loft([[4.9, 6.1, 3.7], [5, 0, 0]], 24, { e: 5 }), '#FFE1E8', 0, 0, 0, F0); a(loft([[1.2, 7.06, 4.56], [2, 7.12, 4.62], [2.6, 7.06, 4.56]], 24, { e: 5 }), J, 0, 0, 0, G0);
    a(plyta(elipsa(0, 0, 2.7, 2.7, 18), .7, .25, { t: 0 }), J, 0, 3.3, 4.7, G0); a(serce(1.9, 1, 14, [.7, 1, .7], [.7, 0, -.7]), R, 0, 3.4, 5.1, G0); lapa(a, W, 0, 3.4, 5.52, .5, { n: 7, gr: .14 }); for (const s of [1, -1]) a(kloc(1.6, 2.2, .8, .3), Y, s * 4.6, 5.6, 4.5, M0);
    { const b = grupa(a, 0, 6, -4.2, { rx: -16 }); b(plyta(ramka(0, 4.4, 14, 8.8, 1.6, 3), 1.7, .5), C, 0, 0, -.6, G0); b(plyta(ramka(0, 4.4, 12, 6.8, 1, 3), .5, .2, { t: 0 }), '#FF9CC6', 0, 0, .3, F0); b(serce(1.7, .8, 14, [.7, 1, .7], [.7, 0, -.7]), W, -3.5, 4.6, .8, G0); lapa(b, W, 2.8, 4.2, .52, 1.5, { gr: .26, n: 9 }); b(rurka([[-2.4, 8.4, -.6], [-2.2, 10.2, -.6], [2.2, 10.2, -.6], [2.4, 8.4, -.6]], .6, 10, 6), '#FF4F93', 0, 0, 0, G0); }
    { const b = grupa(a, -3.9, 6.3, .5, { rx: 78, rz: -12 }); b(tocz([[0, -1.8], [1.9, -1.8], [2.1, -1.6], [2.1, 1.6], [1.9, 1.8], [0, 1.8]], 14), W, 0, 0, 0, F0); b(tocz([[2.12, -.5], [2.12, .5]], 14), '#FF9CC6', 0, 0, 0, F0); b(tocz([[1, 1.82], [.7, 1.98], [0, 1.98]], 10), '#FF9CC6', 0, 0, 0, F0); }
    { const b = grupa(a, -.4, 4.8, -.6, { rz: 6 }); b(tocz([[0, 0], [1.4, 0], [1.6, .3], [1.6, 3.4], [.9, 4.3], [.9, 4.8]], 12), '#46B4FF', 0, 0, 0, G0); b(tocz([[1.15, 4.7], [1.2, 5.9], [.9, 6.1], [0, 6.1]], 10), W, 0, 0, 0, G0); b(tocz([[1.64, .9], [1.64, 2.8]], 12), W, 0, 0, 0, F0); b(zarys(serceP(.75, 12)), R, 0, 1.9, 1.7, F0); }
    { const b = grupa(a, 3.6, 5.6, .2, { rx: -30, rz: -16 }); b(plyta(ramka(0, 0, 2.6, 6.4, 1.25, 4), .5, .2), '#F1D2A2', 0, 1.4, 0, F0); b(plyta(ramka(0, 0, 1.9, 2, .4, 2), .3, .1, { t: 0 }), '#FFFAF1', 0, 1.4, .3, F0); mini(b, 0, 1.4, .46, .5); for (const y of [3.6, -.6]) for (const x of [-.5, .5]) b(kopulka(.3, .3, .1, 5), '#D79A4F', x, y, .24, F0); }
    { const b = grupa(a, 3.9, 6, 2, { ry: -20 }); b(tocz([[1, -.8], [1.25, 0], [.9, 1.2], [.3, 2.2], [0, 2.4]], 9), '#A9A6B3', 0, 0, 0, { ...F0, rx: 90 }); for (const s of [1, -1]) { b(kopulka(1.1, 1.1, .3, 7), '#FF9CC6', s * .8, .95, .6, F0); b(kopulka(.3, .4, .14, 5), I, s * .4, .5, 1.72, { ...G0, rx: -40 }); } b(iko(.5, .5, .5, 0), '#FF4F93', 0, 0, 2.4, G0); }
  }, 0, .3),
  // drapak: słupek z liny, półka ze śpiącym kotem i pompon na sznurku
  drapak_w: () => j(a => {
    const P = '#FF7AB0', D = '#8A4FD0'; a(tocz([[0, 0], [6.4, 0], [6.8, .5], [6.6, 1.4], [6, 1.8], [0, 1.9]], 20, { e: 3 }), D, 0, 0, 0, F0); lapa(a, '#B98AF0', 3.2, 1.9, 3.4, 1.3, { rx: -90, n: 8, gr: .14, mat: 'fur' });
    a(tocz([[1.9, 1.6], ...Array.from({ length: 13 }, (_, i) => [i % 2 ? 1.74 : 2, 2 + i * .7]), [1.8, 10.8]], 10), '#E0B179', 0, 0, 0, { mat: 'matt', g: 0 }); for (const y of [2.1, 10.2]) a(tocz([[2.1, y - .4], [2.3, y], [2.1, y + .4]], 12), Y, 0, 0, 0, G0); for (const [x, y, rz] of [[-.4, 5.6, 14], [.3, 5.4, 14], [1, 5.2, 14]]) a(rurka([[x - .25, y + 1.1, 2.02], [x, y, 2.16], [x + .25, y - 1.1, 2.02]], .13, 4, 3), '#8C5A33', 0, 0, 0, F0);
    a(tocz([[0, 10.6], [5.2, 10.6], [5.9, 11.2], [5.9, 11.9], [5.2, 12.5], [0, 12.6]], 20, { f: t => 1 + .025 * sin(t * 10) }), P, 0, 0, 0, F0);
    { const b = grupa(a, 0, 12.4, 0), F = '#FFB24A', B = '#FFF6EA'; b(kul(8.4, 5.2, 6.8, 13, 8), F, .7, 2, -.5, F0); b(kul(5.2, 4.4, 4.6, 14, 9), F, -2.9, 2.2, 2.2, F0); b(kopulka(2.4, 1.6, .7, 9), B, -3.1, 1.6, 4.1, F0); for (const s of [1, -1]) { b(tocz([[1, 0], [.8, .8], [0, 2]], 6, { s: [1, .6] }), F, -2.9 + s * 1.5, 3.8, 2.1, { ...F0, rz: -s * 20 }); b(zarys([[-.5, 0], [.5, 0], [0, 1.1]]), '#FF8FA8', -2.9 + s * 1.6, 4.2, 2.76, { g: 0, rz: -s * 20 }); b(rurka(luk(-2.95 + s * 1.05, 2.75, .52, 200, 340, 5).map(p => [...p, 4.42]), .12, 4, 4), I, 0, 0, 0, F0); } b(kopulka(.5, .34, .2, 6), '#FF6FAE', -3.05, 2.05, 4.8, G0);
      for (const x of [.4, 2.1, 3.6]) b(rurka([[x, 3.72 - (x > 3 ? .7 : 0), 1.4], [x + .1, 4.42 - (x > 3 ? .84 : 0), -.4], [x, 3.8 - (x > 3 ? .8 : 0), -2]], [.2, .4, .2], 5, 4), '#E8743B', 0, 0, 0, { mat: 'matt', g: 0 }); b(rurka([[4.2, 1.2, .4], [5.9, 1, 1.6], [6.6, -.6, 2.4], [6.4, -3.2, 2.7], [7.2, -4.7, 2.8]], [.9, .85, .8, .72, .6], 10, 7), F, 0, 0, 0, F0); b(iko(1.4, 1.5, 1.4, 1), B, 7.3, 7.6 - 12.4, 2.8, F0); b(iko(2, 1.4, 2.4, 1), B, -.6, .6, 3.2, F0); }
    pret(a, [-5, 11, 2.2], [-5.2, 6.6, 2.4], .12, .12, W, { ...G0, k: 0 }, 5); a(krzak(3, 3, 3, 9, 6, .16), '#46C8D8', -5.2, 5.4, 2.4, F0); a(iko(1, 1, 1, 0), Y, -5.2, 7, 2.4, G0);
  }, -.3, 0),
  // termofor w sweterku z kocimi uszami
  termofor_w: () => j(a0 => {
    const a = grupa(a0, 0, 0, -.6, { rx: -9 }), C = ['#FF6FAE', '#FFF6EA', '#46C8D8']; dziel(a, loft([[0, 0, 0], [.1, 3.6, 1.1], [.7, 4.9, 1.8], [1.9, 5.4, 2.2], [3, 5.55, 2.35], [4.1, 5.6, 2.45], [5.2, 5.6, 2.5], [6.3, 5.5, 2.45], [7.4, 5.3, 2.3], [8.5, 5, 2.1], [9.4, 4.4, 1.8], [10.2, 3.1, 1.4], [10.7, 2, 1.1]], 22, { e: 2.5 }), C, (x, y) => y > 1.9 && y < 3 ? 1 : y > 3 && y < 4.1 ? 2 : y > 4.1 && y < 5.2 ? 1 : 0, 0, 0, 0, F0);
    a(tocz([[1.9, 10.4], [2.35, 10.8], [2.35, 11.7], [1.8, 12], [1.5, 11.8]], 14, { s: [1, .62] }), W, 0, 0, 0, F0); a(tocz([[1.3, 11.6], [1.3, 12.6], [2.1, 13.2], [2.2, 13.8], [1.7, 14], [0, 13.9]], 14, { s: [1, .62] }), R, 0, 0, 0, G0); a(tocz([[.8, 13.8], [.9, 14.9], [.6, 15.2], [0, 15.2]], 9), Y, 0, 0, 0, M0);
    for (const s of [1, -1]) { a(tocz([[2, 0], [1.55, 1.6], [.5, 3.3], [0, 3.5]], 8, { s: [1, .5] }), C[0], s * 3.5, 8.9, 0, { ...F0, rz: -s * 22 }); a(zarys([[-1, 0], [1, 0], [0, 2]]), '#FFE1E8', s * 3.75, 9.5, 1, { g: 0, rz: -s * 22, rx: -8 }); a(iko(2.6, 1.9, 3, 1), W, s * 2.9, .8, 1.9, F0); }
    buzia(a, 0, 7, 2.36, 1.4, { kat: 14, z: u => -.05 * u * u }); for (const [x, y] of [[-3.4, 2.45], [-1.7, 2.45], [0, 2.45], [1.7, 2.45], [3.4, 2.45]]) a(zarys(serceP(.55, 10)), R, x, y, 2.42 - x * x * .035, { ...F0, ry: x * 5 }); a(rurka([[-1.2, 11.2, .4], [-1.4, 11, 1.7], [0, 10.6, 2.1], [1.4, 11, 1.7], [1.2, 11.2, .4]], .32, 8, 5), Y, 0, 0, 0, G0); a(iko(1.3, 1.3, 1.3, 1), Y, 0, 10.2, 2.5, M0);
  }),

  /* ---------------------------------------------------------------- małe graty na tor */
  // dwukolorowa kapsułka z miną
  kapsulka_w: () => j(a0 => {
    const a = grupa(a0, 0, 5.4, 0, { rz: 12, rx: -6 }); a(tocz([[0, -5], [2, -4.6], [3.2, -3.3], [3.5, -1.8], [3.5, .1]], 14), '#FFFDF6', 0, 0, 0, G0); a(tocz([[3.62, .1], [3.62, 1.9], [3.25, 3.4], [2, 4.7], [0, 5.1]], 14), '#FF4F93', 0, 0, 0, G0); buzka(a, 0, -1.3, 3.5, 1.12, { kat: 20, z: u => -.15 * u * u }); a(kopulka(.7, 2, .12, 7), '#FFFFFF', -1.55, 2.3, 3.2, { ...L, ry: -25, rx: -8, rz: 5 });
  }),
  // ciastko-rybka z lukrem
  rybka_w: () => j(a0 => {
    const a = grupa(a0, 0, 4.4, 0, { rx: -10, rz: -8 }), C = '#DDA05E'; a(plyta(elipsa(-1.2, 0, 4.1, 3.3, 16), 2.2, .7), C, 0, 0, 0, G0); a(plyta([[2, 0], [2.4, -.9], [4.6, -3], [5.6, -2.4], [4.9, 0], [5.6, 2.4], [4.6, 3], [2.4, .9]], 1.9, .55, { gl: .2 }), C, 0, 0, 0, G0);
    a(plyta(elipsa(-1.4, .1, 3, 2.3, 16), .6, .25, { t: 0 }), '#FF9CC6', 0, 0, 1.1, F0); for (const [x, y, c] of [[.6, 1, '#46C8D8'], [.9, -.6, Y], [-.4, -1.4, '#FFFDF6'], [-.2, 1.7, '#FFFDF6'], [4.2, 1.2, '#FFFDF6'], [4.2, -1.2, '#46C8D8']]) a(iko(.8, .45, .45, 0), c, x, y, x > 3 ? 1 : 1.45, { ...G0, rz: x * 70 }); buzka(a, -2, .1, 1.36, .82);
  }, .3, 0),
  // plaster z uśmiechem
  plaster_w: () => j(a0 => {
    const a = grupa(a0, 0, 5, 0, { rz: -34, rx: -8 }), z = x => -.028 * x * x, wz = g => wyg(g, (x, y, q) => [x, y, q + z(x)], 1); a(wz(plyta(ramka(0, 0, 13.4, 4.6, 2.2, 4).flatMap((p, i, P) => { const q = P[(i + 1) % P.length]; return abs(p[0] - q[0]) > 5 ? [p, [mix(p[0], q[0], .25), p[1]], [mix(p[0], q[0], .5), p[1]], [mix(p[0], q[0], .75), p[1]]] : [p]; }), 1.1, .35)), '#F1D2A2', 0, 0, 0, F0);
    a(wz(plyta(ramka(0, 0, 4.8, 3.9, .7, 2), .5, .18, { t: 0 })), '#FFFAF1', 0, 0, .66, F0); buzka(a, 0, 0, .92, .84, { z }); for (const s of [1, -1]) for (const [x, y] of [[3.6, 1], [3.6, -1], [5, 0]]) a(kopulka(.62, .62, .16, 6), '#D79A4F', s * x, y, .54 + z(x), { ...F0, ry: s * 14 });
  }),
  // rolka bandaża toczy się i rozwija
  rolka_w: () => j(a => {
    { const b = grupa(a, 0, 4.1, 0, { rx: 90 }); b(tocz([[3.7, -2.7], [4.05, -2.4], [4.05, 2.4], [3.7, 2.7], [2.3, 2.7]], 16), W, 0, 0, 0, F0); b(tocz([[2.3, 2.6], [2, 2.9], [1.5, 2.6], [0, 2.4]], 11), '#FF9CC6', 0, 0, 0, F0); b(tocz([[0, -2.7], [3.7, -2.7]], 16), W, 0, 0, 0, F0); for (const y of [-1.7, 1.7]) b(tocz([[4.09, y - .3], [4.09, y + .3]], 16), '#FF6E9C', 0, 0, 0, F0); }
    a(rurka(Array.from({ length: 6 }, (_, i) => { const t = (110 - i * 66) * RAD, r = 2.7 + i * .15; return [cos(t) * r, 4.1 + sin(t) * r, 2.76]; }), .15, 11, 3), '#E3D7C8', 0, 0, 0, F0);
    a(pole((u, v) => [-u * 5.6, .55 + .5 * sin(u * 5) * u + .1, -2.4 + v * 4.8], 5, 1, { gr: .5, odw: 1 }), W, 0, 0, 0, F0); for (const z of [-1.7, 1.7]) a(pole((u, v) => [-u * 5.4, .93 + .5 * sin(u * 5) * u, z - .3 + v * .6], 5, 1, { odw: 1 }), '#FF6E9C', 0, 0, 0, F0); mini(a, 0, 4.1, 2.84, .74); a(serce(1.1, .7, 10, [.7, 1, .7], [.7, 0, -.7]), R, 2.6, 7, 1.2, { ...G0, rz: -38, rx: -40 });
  }, 1, 0),
  // nakręcana myszka na kółkach
  myszka_w: () => j(a0 => {
    const a = grupa(a0, 0, 0, 0, { ry: -34 }), F = '#8FE3C8'; a(loft([[.3, 2.8, 3.8, 0, -.4], [1.6, 3.4, 4.9], [3.6, 3.05, 4.1, 0, -.4], [5.4, 1.8, 2.4, 0, -.8], [6.3, 0, 0, 0, -1]], 12), F, 0, 0, 0, G0); a(tocz([[2.5, 0], [1.7, 1.5], [.75, 2.7], [0, 2.9]], 9, { s: [1, .82] }), F, 0, 2.2, 3, { ...G0, rx: 90 }); a(iko(1.3, 1.2, 1.2, 0), '#FF4F93', 0, 2.3, 6, G0);
    for (const s of [1, -1]) { a(tocz([[0, -.4], [1.95, -.2], [1.95, .2], [0, .15]], 10), F, s * 2.3, 5.6, .8, { ...G0, rx: 74, rz: -s * 18 }); a(zarys(elipsa(0, 0, 1.25, 1.25, 9)), '#FF9CC6', s * 2.36, 5.7, 1.12, { ...F0, rx: -16, ry: s * 16 }); a(kopulka(1, 1.36, .3, 6), I, s * 1.15, 3.7, 4.05, { ...G0, rx: -34, ry: s * 24 }); a(kopulka(.42, .48, .14, 4), '#FFFFFF', s * 1.05, 4, 4.3, { ...L, rx: -34, ry: s * 24 }); for (const z of [2.1, -2]) a(tocz([[1.2, -.4], [1.2, .3], [0, .4]], 9), Y, s * 3.15, 1.2, z, { ...G0, rz: -s * 90 }); }
    a(rurka([[0, 1.6, -4.6], [.8, 1.8, -6.4], [-.6, 3, -7.4], [.6, 4.6, -7.6]], [.42, .36, .3, .22], 6, 4), '#FF9CC6', 0, 0, 0, F0); { const b = grupa(a, 0, 6.1, -1.2); b(tocz([[.36, -.3], [.36, 1.8]], 5), Y, 0, 0, 0, M0); for (const s of [1, -1]) b(obw(.85, .32, 7, 3), Y, s * 1, 2.3, 0, M0); }
  }, 0, .4),
  // lizak ze spiralą
  lizak_w: () => j(a => {
    const b = grupa(a, -.8, 4.6, 0, { rz: -26, rx: -6 }); b(tocz([[0, -1.1], [3.9, -1], [4.5, -.4], [4.5, .4], [3.9, 1], [0, 1.1]], 18), '#FF4F93', 0, 0, 0, { ...G0, rx: 90 }); for (const q of [0, 120, 240]) b(rurka(Array.from({ length: 5 }, (_, i) => { const t = (q + i * 44) * RAD, r = .95 + i * .76; return [cos(t) * r, sin(t) * r, 1.06 - (i > 3 ? .05 : 0)]; }), [.24, .5, .62, .72], 8, 4, { pl: [1, .45] }), W, 0, 0, 0, G0);
    pret(b, [0, 4.2, 0], [0, 10.4, 0], .52, .52, W, G0, 7); b(iko(1.6, 1.4, 1.4, 0), '#46C8D8', 0, 4.9, 0, G0); for (const s of [1, -1]) b(tocz([[.3, 0], [.95, 1.1], [1.05, 1.9], [.5, 2.6], [0, 2.7]], 7, { s: [1, .55] }), '#46C8D8', 0, 4.9, 0, { ...G0, rz: -s * 72 });
  }, -.6, 0),
  // puszka karmy z odgiętym wieczkiem i ogonem rybki
  puszeczka_w: () => j(a => {
    const S = '#D7E3EE'; a(tocz([[4.2, 0], [4.35, .4], [4.1, .8]], 16), S, 0, 0, 0, M0); a(tocz([[4.1, .7], [4.1, 5]], 16), '#46B4FF', 0, 0, 0, G0); a(tocz([[4.1, 5], [4.35, 5.4], [3.9, 5.8], [3.6, 5]], 16), S, 0, 0, 0, M0); a(tocz([[3.75, 5.1], [0, 5.9]], 14), '#C98A4B', 0, 0, 0, F0);
    { const b = grupa(a, 0, 9.2, -5.2, { rx: 66 }); b(tocz([[0, -.25], [3.6, -.25], [3.8, 0], [3.6, .25], [0, .25]], 16), '#EAF1F8', 0, 0, 0, M0); b(obw(1, .28, 8, 3), S, 0, .5, -1.8, { ...M0, rx: 90 }); }
    a(pole((u, v) => { const t = u * PI * 2, x = cos(t) * 3 * v, y = sin(t) * 1.9 * v; return [sin(x / 4.2) * 4.2, 2.85 + y, cos(x / 4.2) * 4.2]; }, 12, 2, { odw: 1 }), W, 0, 0, 0, F0); mini(a, 0, 2.95, 4.24, .92, { kat: 14, z: u => -.12 * u * u });
    { const b = grupa(a, 1, 5.4, .4, { rz: -16, ry: -12 }); b(tocz([[1.4, -.4], [.95, 1.2], [.5, 2]], 8, { s: [1, .55] }), '#FF8A3D', 0, 0, 0, G0); for (const s of [1, -1]) b(tocz([[.3, -.3], [.8, .9], [.6, 2.1], [0, 2.6]], 7, { s: [1, .45] }), '#FF8A3D', s * .2, 2, 0, { ...G0, rz: -s * 34 }); }
  }),
  // syropek z łyżeczką
  syropek_w: () => j(a => {
    a(tocz([[3.2, 0], [3.6, .4], [3.6, 5.6], [2.7, 7.2], [1.5, 7.9], [1.5, 8.6]], 15), '#8A4FD0', 0, 0, 0, G0); a(tocz([[1.95, 8.3], [2.1, 8.8], [2, 10.5], [1.5, 10.9], [0, 11]], 11), W, 0, 0, 0, G0); a(tocz([[3.67, 1], [3.67, 5]], 15), '#FFF6EA', 0, 0, 0, F0); buzka(a, 0, 2.9, 3.66, .9, { kat: 16, z: u => -.13 * u * u }); a(zarys(serceP(.95, 14)), '#FFFDF6', 0, 6.35, 3.18, { ...G0, rx: -28 });
    { const b = grupa(a, 4.6, .2, 1.6, { rz: -12, rx: -10 }); b(rurka([[0, 9, 0], [0, 5, 0], [0, 2.6, .2]], [.42, .3, .34], 4, 5), '#EAF1F8', 0, 0, 0, M0); b(kopulka(2.6, 3.2, .6, 9), '#EAF1F8', 0, 1.6, .2, { ...M0, ry: 180 }); b(tocz([[1.3, -.05], [1.36, .1], [1.05, .1]], 9, { s: [1, 1.24] }), '#EAF1F8', 0, 1.6, .2, { ...M0, rx: 90 }); b(kopulka(2.1, 2.6, .5, 8), '#FF4F93', 0, 1.6, .28, G0); }
  }, -.6, 0),
};
