// node maluj.js <dane.txt> <folder> [szer wys] : rasteryzuje klatki do PPM
const fs = require('fs'), rl = require('readline');
const [, , plik, out, SW, SH] = process.argv; const W = +(SW || 960), H = +(SH || 444);
const M = {};
(function () { // jednostkowe bryły
  const f = (w, t) => ({ roz: [1, 1, 1], w: Float64Array.from(w.flat()), t: Int32Array.from(t.map(x => [...x, 0, 0, 0]).flat()), k: Float64Array.from([1, 1, 1, 1]), dwie: true });
  let w = [], t = [];
  const q = (a, b, c, d) => { t.push([a, b, c], [a, c, d]) };
  for (const x of [-.5, .5]) for (const y of [-.5, .5]) for (const z of [-.5, .5]) w.push([x, y, z]);
  q(0, 1, 3, 2); q(4, 6, 7, 5); q(0, 4, 5, 1); q(2, 3, 7, 6); q(0, 2, 6, 4); q(1, 5, 7, 3); M.blok = f(w, t);
  w = []; t = []; const n = 20;
  for (let i = 0; i < n; i++) { const a = i / n * 2 * Math.PI; w.push([-.5, Math.cos(a) / 2, Math.sin(a) / 2], [.5, Math.cos(a) / 2, Math.sin(a) / 2]) }
  w.push([-.5, 0, 0], [.5, 0, 0]);
  for (let i = 0; i < n; i++) { const j = (i + 1) % n; q(2 * i, 2 * i + 1, 2 * j + 1, 2 * j); t.push([2 * n, 2 * j, 2 * i], [2 * n + 1, 2 * i + 1, 2 * j + 1]) }
  M.walec = f(w, t);
  w = []; t = []; const a = 16, b = 10;
  for (let j = 0; j <= b; j++) for (let i = 0; i < a; i++) { const g = Math.PI * (j / b - .5), h = i / a * 2 * Math.PI; w.push([Math.cos(g) * Math.cos(h) / 2, Math.sin(g) / 2, Math.cos(g) * Math.sin(h) / 2]) }
  for (let j = 0; j < b; j++) for (let i = 0; i < a; i++) { const c = (i + 1) % a; q(j * a + i, (j + 1) * a + i, (j + 1) * a + c, j * a + c) }
  M.kula = f(w, t);
})();
const num = s => s.split(' ').map(Number);
let F = null;
const SL = (() => { const v = [0.25, 0.80, 0.55]; const m = Math.hypot(...v); return v.map(x => x / m) })();
const AMB = [132 / 255 * 1.12, 112 / 255 * 1.12, 146 / 255 * 1.12], DIF = 0.62;
function rysuj(F) {
  const img = new Float32Array(W * H * 3), zb = new Float32Array(W * H).fill(Infinity);
  const [kx, ky, kz, ...R] = F.kam; const foc = H / 2 / Math.tan(F.fov * Math.PI / 360);
  const wid = (x, y, z) => { x -= kx; y -= ky; z -= kz; return [R[0] * x + R[3] * y + R[6] * z, R[1] * x + R[4] * y + R[7] * z, -(R[2] * x + R[5] * y + R[8] * z)] };
  const NEAR = 0.3;
  function tr2(a, b, c, alfa, add, piszZ, dz) {
    const s = p => [W / 2 + p[0][0] / p[0][2] * foc, H / 2 - p[0][1] / p[0][2] * foc, 1 / p[0][2]];
    const p = s(a), q = s(b), r = s(c); const ar = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); if (Math.abs(ar) < 1e-9) return;
    const x0 = Math.max(0, Math.ceil(Math.min(p[0], q[0], r[0]) - .5)), x1 = Math.min(W - 1, Math.floor(Math.max(p[0], q[0], r[0]) - .5));
    const y0 = Math.max(0, Math.ceil(Math.min(p[1], q[1], r[1]) - .5)), y1 = Math.min(H - 1, Math.floor(Math.max(p[1], q[1], r[1]) - .5));
    const ka = a[1], kb = b[1], kc = c[1];
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
      const X = x + .5, Y = y + .5; const u = ((q[0] - X) * (r[1] - Y) - (q[1] - Y) * (r[0] - X)) / ar, v = ((r[0] - X) * (p[1] - Y) - (r[1] - Y) * (p[0] - X)) / ar, w = 1 - u - v;
      if (u < -1e-7 || v < -1e-7 || w < -1e-7) continue;
      const iz = u * p[2] + v * q[2] + w * r[2], z0 = 1 / iz, z = z0 - (dz || 0), i = y * W + x; if (z >= zb[i]) continue;
      const m0 = u * p[2] * z0, m1 = v * q[2] * z0, m2 = w * r[2] * z0;
      const al = Math.min(1, (ka[3] * m0 + kb[3] * m1 + kc[3] * m2) * alfa); if (al < .003) continue;
      const j = i * 3; for (let o = 0; o < 3; o++) { const c = ka[o] * m0 + kb[o] * m1 + kc[o] * m2; img[j + o] = add ? img[j + o] * (1 - al * (1 - add)) + c * al : img[j + o] * (1 - al) + c * al }
      if (piszZ) zb[i] = z;
    }
  }
  function troj(A, B, C, kA, kB, kC, alfa, add, piszZ, dz) {
    const P = [[A, kA], [B, kB], [C, kC]];
    if (A[2] < NEAR || B[2] < NEAR || C[2] < NEAR) {
      const w = [];
      for (let i = 0; i < 3; i++) { const p = P[i], q = P[(i + 1) % 3]; const a = p[0][2] >= NEAR, b = q[0][2] >= NEAR; if (a) w.push(p); if (a !== b) { const s = (NEAR - p[0][2]) / (q[0][2] - p[0][2]); w.push([p[0].map((v, j) => v + (q[0][j] - v) * s), p[1].map((v, j) => v + (q[1][j] - v) * s)]) } }
      if (w.length < 3) return; for (let i = 1; i < w.length - 1; i++) tr2(w[0], w[i], w[i + 1], alfa, add, piszZ, dz); return
    }
    tr2(P[0], P[1], P[2], alfa, add, piszZ, dz);
  }
  const zas = p => {
    const m = M[p.id]; if (!m) return; const n = m.w.length / 3, sx = p.s[0] / m.roz[0], sy = p.s[1] / m.roz[1], sz = p.s[2] / m.roz[2], c = p.c;
    const w = new Array(n), k = new Array(n);
    for (let i = 0; i < n; i++) { const x = m.w[i * 3] * sx, y = m.w[i * 3 + 1] * sy, z = m.w[i * 3 + 2] * sz; w[i] = [c[0] + c[3] * x + c[4] * y + c[5] * z, c[1] + c[6] * x + c[7] * y + c[8] * z, c[2] + c[9] * x + c[10] * y + c[11] * z]; k[i] = wid(...w[i]) }
    const alfa = 1 - p.k[3];
    for (let i = 0; i < m.t.length; i += 6) {
      const a = m.t[i], b = m.t[i + 1], d = m.t[i + 2], A = w[a], B = w[b], D = w[d];
      let nx = (B[1] - A[1]) * (D[2] - A[2]) - (B[2] - A[2]) * (D[1] - A[1]), ny = (B[2] - A[2]) * (D[0] - A[0]) - (B[0] - A[0]) * (D[2] - A[2]), nz = (B[0] - A[0]) * (D[1] - A[1]) - (B[1] - A[1]) * (D[0] - A[0]);
      const l = Math.hypot(nx, ny, nz); if (l < 1e-12) continue; nx /= l; ny /= l; nz /= l;
      if ((kx - A[0]) * nx + (ky - A[1]) * ny + (kz - A[2]) * nz <= 0) { if (!p.dw && !m.dwie) continue; nx = -nx; ny = -ny; nz = -nz }
      let L = [1, 1, 1]; if (!p.neon) { const e = Math.max(0, nx * SL[0] + ny * SL[1] + nz * SL[2]) * DIF; L = [AMB[0] + e, AMB[1] + e, AMB[2] + e] }
      const kk = q => { const o = m.t[i + 3 + q] * 4; return [m.k[o] * p.k[0] * L[0], m.k[o + 1] * p.k[1] * L[1], m.k[o + 2] * p.k[2] * L[2], m.k[o + 3]] };
      troj(k[a], k[b], k[d], kk(0), kk(1), kk(2), alfa, 0, alfa > .97);
    }
  };
  F.p.filter(p => p.k[3] < .015).forEach(zas);
  const od = q => Math.hypot(q[0] - kx, q[1] - ky, q[2] - kz);
  const wsz = F.p.filter(p => p.k[3] >= .015).map(p => [od(p.c), () => zas(p)]);
  for (const b of F.b) {
    const s = [0, 1, 2].map(o => (b.p[o] + b.p[9 + o]) / 2);
    wsz.push([od(s) - b.j[2], () => {
      const N = 10, m = 6, wie = [];
      for (let i = 0; i <= N; i++) {
        const t = i / N, u = 1 - t, P = [0, 1, 2].map(o => u * u * u * b.p[o] + 3 * u * u * t * b.p[3 + o] + 3 * u * t * t * b.p[6 + o] + t * t * t * b.p[9 + o]);
        const T = [0, 1, 2].map(o => 3 * u * u * (b.p[3 + o] - b.p[o]) + 6 * u * t * (b.p[6 + o] - b.p[3 + o]) + 3 * t * t * (b.p[9 + o] - b.p[6 + o]));
        if (Math.hypot(...T) < 1e-6) for (let o = 0; o < 3; o++) T[o] = b.p[9 + o] - b.p[o];
        const V = [kx - P[0], ky - P[1], kz - P[2]]; let Y = [V[1] * T[2] - V[2] * T[1], V[2] * T[0] - V[0] * T[2], V[0] * T[1] - V[1] * T[0]]; const l = Math.hypot(...Y) || 1; Y = Y.map(v => v / l);
        const sz = b.w[0] * u + b.w[1] * t, al = (1 - b.a[0]) * u + (1 - b.a[1]) * t; const rz = [];
        for (let q = 0; q <= m; q++) {
          const e = q / m * 2 - 1; let pr = Math.exp(-4.5 * e * e) * (1 - e * e); if (b.dysk) { const r = Math.hypot(e, 2 * t - 1); pr = r < 1 ? Math.exp(-4.5 * r * r) * (1 - r * r) : 0 }
          rz.push([wid(P[0] + Y[0] * sz * e / 2, P[1] + Y[1] * sz * e / 2, P[2] + Y[2] * sz * e / 2), [0, 1, 2].map(o => (b.k[o] * u + b.k[3 + o] * t) * b.j[0]).concat(al * pr)])
        }
        wie.push(rz)
      }
      for (let i = 0; i < N; i++) for (let q = 0; q < m; q++) { const a = wie[i][q], c = wie[i + 1][q], d = wie[i + 1][q + 1], e = wie[i][q + 1]; const ad = b.j[1] || .01; troj(a[0], c[0], d[0], a[1], c[1], d[1], 1, ad, false, b.j[2]); troj(a[0], d[0], e[0], a[1], d[1], e[1], 1, ad, false, b.j[2]) }
    }])
  }
  wsz.sort((a, b) => b[0] - a[0]).forEach(x => x[1]());
  const buf = Buffer.alloc(W * H * 3); for (let i = 0; i < buf.length; i++) buf[i] = Math.max(0, Math.min(255, img[i] * 255));
  fs.writeFileSync(`${out}/k${String(Math.round(F.t * 100)).padStart(4, '0')}.ppm`, Buffer.concat([Buffer.from(`P6\n${W} ${H}\n255\n`), buf]));
}
const r = rl.createInterface({ input: fs.createReadStream(plik) });
r.on('line', l => {
  const s = l.split('|');
  if (s[0] === 'M' && s.length > 5) M[s[1]] = { roz: num(s[2]), w: Float64Array.from(num(s[3])), t: Int32Array.from(s[4] ? num(s[4]) : []), k: Float64Array.from(num(s[5])) };
  else if (s[0] === 'F' && s.length > 3) F = { t: +s[1], kam: num(s[2]), fov: +s[3], p: [], b: [] };
  else if (s[0] === 'P' && F) F.p.push({ id: s[1], s: num(s[2]), c: num(s[3]), k: num(s[4]), neon: s[5] === '1', dw: s[6] === '1' });
  else if (s[0] === 'B' && F) F.b.push({ p: num(s[1]), w: num(s[2]), k: num(s[4]), a: num(s[5]), j: num(s[6]), dysk: s[7] === '1' });
  else if (s[0] === 'E' && F) { console.log('t', F.t, 'czesci', F.p.length, 'smugi', F.b.length); rysuj(F); F = null }
  else if (l.trim()) console.log(l)
});
